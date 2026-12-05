"""Canonical preprocessing contracts; source identities remain in native metadata."""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import asdict, dataclass
from datetime import date, datetime, timezone

VERSION = "modelling-v4"
UNITS = {
    "current_rent_gbp": "GBP/month", "cpi_inflation": "%", "cpih_inflation": "%",
    "cpi_index": "index", "cpih_index": "index", "bank_rate": "%", "btl_rate": "%",
    "earnings_gbp": "GBP/year", "unemployment_rate": "%", "house_price_gbp": "GBP",
    "hpi_index": "index", "population": "persons", "population_density": "persons/km2",
    "net_internal_migration": "persons", "net_international_migration": "persons",
    "dwelling_stock": "dwellings", "new_build_completions": "dwellings",
    "net_additions": "dwellings", "land_area": "km2",
}
DERIVED = {
    "rent_growth_3m": ("current_rent_gbp", 3),
    "rent_growth_12m": ("current_rent_gbp", 12),
    "earnings_growth": ("earnings_gbp", 12),
    "population_growth": ("population", 12),
    "hpi_growth_12m": ("hpi_index", 12),
}
MIGRATION_RATES = {
    "net_internal_migration_per_1000": "net_internal_migration",
    "net_international_migration_per_1000": "net_international_migration",
}
FEATURE_UNITS = {**{k: v for k, v in UNITS.items() if k != "land_area"},
                 **{k: "%" for k in DERIVED},
                 "completion_rate": "%", "net_additions_rate": "%",
                 **{k: "persons/1000 residents/year" for k in MIGRATION_RATES}}
ALIASES = {"E08000016": "E08000038", "E08000019": "E08000039",
           "E08000020": "E08000037", "E06000048": "E06000057",
           "E07000097": "E07000242", "E07000101": "E07000243"}
ADDITIVE = {"population", "dwelling_stock", "new_build_completions", "net_additions"}


class ContractError(ValueError):
    """A correctness failure, distinct from a documented missing source/value."""


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str,
                      allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def checksum(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def cutoff_timestamp(value):
    """Parse an evidenced instant; never assign a timezone to a naive value."""
    if value is None or str(value) == "NaT":
        return None
    try:
        instant = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if instant.utcoffset() is None:
            raise ValueError("Timezone required")
        return instant.astimezone(timezone.utc)
    except (ValueError, TypeError) as exc:
        raise ContractError("Cutoff timestamp must be timezone-aware ISO 8601") from exc


def effective_cutoff_date(run):
    """Date-grained effectivity at an actual UTC cutoff or earliest window bound.

    Bank Rate retains its approved effective-date grain, not an invented
    announcement instant or an artificial monthly lag.
    """
    instant = cutoff_timestamp(run.get("cutoff_at"))
    return instant.date().isoformat() if instant else run["cutoff_lower"]


def shift_month(day: date, months: int) -> date:
    # All feature reference dates used here are month starts, March/June ends,
    # or 5 April; preserve the native day rather than use a 365-day offset.
    import calendar
    n = day.year * 12 + day.month - 1 + months
    y, m = divmod(n, 12)
    return date(y, m + 1, min(day.day, calendar.monthrange(y, m + 1)[1]))


@dataclass(frozen=True)
class Observation:
    observation_id: str
    edition_id: str
    dataset: str
    measure: str
    source_code: str
    la_code: str
    bedroom: int
    period_key: str
    period_start: str
    period_end: str
    value: float | None
    unit: str
    published_on: str | None
    original_certified: bool = False
    first_release: bool = False
    vintage_order: str = ""
    definition: str = ""
    missing_reason: str = "none"
    geography_method: str = "direct"
    metadata_json: str = "{}"
    input_ids: tuple[str, ...] = ()
    period_available_from: str | None = None

    def __post_init__(self):
        if self.measure not in UNITS or self.unit != UNITS[self.measure]:
            raise ContractError(f"Invalid measure/units: {self.measure}/{self.unit}")
        if self.value is not None and not math.isfinite(self.value):
            raise ContractError("Non-finite observation")
        if self.period_start > self.period_end:
            raise ContractError("Reversed native observation period")
        for d in (self.period_key, self.period_start, self.period_end):
            date.fromisoformat(d)
        if self.published_on:
            date.fromisoformat(self.published_on)
        if self.period_available_from:
            date.fromisoformat(self.period_available_from)

    def record(self):
        r = asdict(self)
        r["input_ids"] = list(self.input_ids)
        return r
