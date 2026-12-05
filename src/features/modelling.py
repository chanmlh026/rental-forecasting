"""Shared candidate construction; no fitting, imputation or feature selection."""
from __future__ import annotations

import math
from datetime import date, timedelta

from processing.contracts import (DERIVED, MIGRATION_RATES, FEATURE_UNITS, UNITS, digest, shift_month,
                                  effective_cutoff_date)


class FeatureBuilder:
    def __init__(self, selector):
        self.selector = selector
        self.selections = {}
        self.inputs = []
        self.cache = {}

    def _save(self, run, measure, code, bedroom, value, reason, method,
              observations=(), statuses=(), dependencies=()):
        exact = (run["schedule_verified"] and observations and
                 all(o.original_certified and o.published_on and
                     o.published_on < effective_cutoff_date(run) and
                     (o.measure != "bank_rate" or o.period_end <= effective_cutoff_date(run))
                     for o in observations) and
                 all(s == "eligible" for s in statuses))
        if dependencies:
            exact = all(self.selections[d]["pit_status"] == "exact" for d in dependencies)
        proxy = "retrospective_proxy" in statuses or any(
            self.selections[d]["vintage_tier"] == "retrospective_proxy" for d in dependencies)
        tier = ("retrospective_proxy" if proxy else "first_release" if observations and
                all(o.first_release for o in observations) else "earliest_retained")
        if dependencies and not proxy:
            tier = ("first_release" if all(self.selections[d]["vintage_tier"] == "first_release"
                                          for d in dependencies) else "earliest_retained")
        edition_ids = sorted({o.edition_id for o in observations} | {
            eid for d in dependencies for eid in self.selections[d]["edition_ids"]})
        geo_methods = sorted({o.geography_method for o in observations} | {
            method for d in dependencies for method in self.selections[d]["geography_methods"]})
        sid = digest([run["cutoff_id"], measure, code, bedroom, method,
                      [o.observation_id for o in observations], list(dependencies), reason])
        entry = dict(selection_id=sid, cutoff_id=run["cutoff_id"], measure=measure,
                     la_code=code, bedroom=bedroom, value=value,
                     unit=FEATURE_UNITS.get(measure, UNITS.get(measure)), missing_reason=reason,
                     transformation_method=method, vintage_tier=tier,
                     pit_status="exact" if exact else "approximate" if value is not None else "unresolved",
                     input_selection_ids=list(dependencies),
                     period_key=observations[0].period_key if observations else (
                         self.selections[dependencies[0]]["period_key"] if dependencies else None),
                     edition_ids=edition_ids, geography_methods=geo_methods,
                     availability_note="Retained actual edition dates; no backdating. " +
                         ("Period-only historical proxy, publication at cutoff unverified." if proxy else ""))
        if sid in self.selections:
            if self.selections[sid] != entry:
                from processing.contracts import ContractError
                raise ContractError("Conflicting selection identity")
            return value, sid
        self.selections[sid] = entry
        for i, o in enumerate(observations):
            for oid in o.input_ids or (o.observation_id,):
                self.inputs.append(dict(selection_id=sid, observation_id=oid,
                                        role="input_" + str(i)))
        return value, sid

    def base(self, measure, code, bedroom, run, period=None, edition=None, label=False):
        key = (measure, code, bedroom, run["cutoff_id"], period, edition, label)
        if key in self.cache:
            return self.cache[key]
        o, status = self.selector.select(measure, code, bedroom, run,
                                         period=period, edition=edition, label=label)
        if o is None:
            scope = (measure, code, bedroom)
            reason = "not_yet_available" if scope in self.selector.index else "source_absent"
            if any(not candidate.published_on for values in self.selector.index.get(scope, {}).values()
                   for candidate in values):
                reason = "unresolved_availability"
            result = self._save(run, measure, code, bedroom, None, reason,
                                "label" if label else "direct")
        else:
            result = self._save(run, measure, code, bedroom, o.value, o.missing_reason,
                                "label" if label else o.geography_method, (o,), (status,))
        genuine_missing_density = (measure == "population_density" and
            ((o is None and (measure, code, bedroom) not in self.selector.index) or
             (o is not None and o.value is None and status == "eligible")))
        if genuine_missing_density:
            pop, pop_id, pop_obs = self.base("population", code, 0, run)
            if pop_obs:
                area, area_id, area_obs = self.base("land_area", code, 0, run, pop_obs.period_key)
                if (pop is not None and area is not None and area > 0 and area_obs and
                        pop_obs.definition == area_obs.definition):
                    result = self._save(run, measure, code, bedroom, pop / area, "none",
                                        "density_derived", dependencies=(pop_id, area_id))
        self.cache[key] = (*result, o)
        return self.cache[key]

    def derived(self, name, code, bedroom, run):
        if name in MIGRATION_RATES:
            return self.migration_rate(name, code, bedroom, run)
        if name in DERIVED:
            measure, lag = DERIVED[name]
            a, aid, current = self.base(measure, code, bedroom, run)
            if current:
                previous = shift_month(date.fromisoformat(current.period_key), -lag).isoformat()
                # Monthly rates must use the same eligible numerical edition.
                edition = current.edition_id if name in {"rent_growth_3m", "rent_growth_12m", "hpi_growth_12m"} else None
                b, bid, prior = self.base(measure, code, bedroom, run, previous, edition)
            else:
                b, bid, prior = None, aid, None
            valid = current and prior and current.definition == prior.definition and current.unit == prior.unit
            value = 100 * (a / b - 1) if valid and a is not None and b is not None and b > 0 else None
            reason = "none" if value is not None else "insufficient_compatible_history"
        else:
            measure = "new_build_completions" if name == "completion_rate" else "net_additions"
            a, aid, current = self.base(measure, code, 0, run)
            if current:
                denominator = (date.fromisoformat(current.period_start) - timedelta(days=1)).isoformat()
                b, bid, prior = self.base("dwelling_stock", code, 0, run, denominator)
            else:
                b, bid, prior = None, aid, None
            valid = current and prior and current.period_start.endswith("04-01") and prior.period_key.endswith("03-31")
            value = 100 * a / b if valid and a is not None and b is not None and b > 0 else None
            reason = "none" if value is not None else "missing_compatible_beginning_year_stock"
        if value is not None and not math.isfinite(value):
            value, reason = None, "invalid_arithmetic"
        deps = tuple(dict.fromkeys((aid, bid)))
        return self._save(run, name, code, bedroom, value, reason,
                          "growth_rate" if name in DERIVED else "supply_ratio", dependencies=deps)

    def migration_rate(self, name, code, bedroom, run):
        """Use the selected flow's beginning-period MYE, independently vintage-selected."""
        a, aid, current = self.base(MIGRATION_RATES[name], code, 0, run)
        dependencies = [aid]
        value = None
        reason = "missing_migration_numerator"
        if current:
            end = date.fromisoformat(current.period_end)
            beginning = date(end.year - 1, 6, 30).isoformat()
            if (current.period_key != current.period_end or
                    current.period_start != f"{end.year - 1}-07-01" or
                    current.period_end != f"{end.year}-06-30"):
                reason = "incorrect_migration_annual_period"
            else:
                b, bid, prior = self.base("population", code, 0, run, beginning)
                dependencies.append(bid)
                if prior is None:
                    reason = "missing_or_ineligible_beginning_population"
                elif prior.period_start != beginning or prior.period_end != beginning:
                    reason = "incorrect_population_reference_period"
                elif (current.la_code != prior.la_code or
                      current.definition != prior.definition or
                      current.definition != "mid_year:usual_residents" or
                      current.geography_method not in {"direct", "approved_code_alias"} or
                      prior.geography_method not in {"direct", "approved_code_alias", "predecessor_sum"}):
                    reason = "incompatible_population_geography_or_definition"
                elif b is None:
                    reason = "missing_beginning_population"
                elif b <= 0:
                    reason = "non_positive_beginning_population"
                elif a is not None:
                    value, reason = 1000 * a / b, "none"
        if value is not None and not math.isfinite(value):
            value, reason = None, "invalid_arithmetic"
        return self._save(run, name, code, bedroom, value, reason,
                          "migration_per_1000_beginning_population", dependencies=tuple(dependencies))
