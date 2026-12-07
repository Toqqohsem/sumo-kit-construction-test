"""Region file: `scenarios/regions/<region>.yaml` (M3 design §3; R1, R2.1, R2.2, R4.9).

The region file is the single source for a region's districts, its pinned extract and the check
settings (R1.4, R4.9). District boundary relations are looked up in the extract by name, never typed
from memory (D2); a district that matches no relation, or several, stops the build (R1.3).
"""

import hashlib
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Literal

import yaml
from pydantic import Field, ValidationError, model_validator

from simkit.errors import InvalidInput, MissingInput
from simkit.models import Name, Sha256, Strict

RegionName = Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9-]*$", max_length=64)]


class District(Strict):
    """One district; `osm_*` and `admin_level` are filled from the extract by `check-region` (D2)."""

    name: Name
    osm_relation: Annotated[int, Field(gt=0)] | None = None
    osm_name: Name | None = None
    admin_level: Name | None = None
    aliases: list[Name] = []


class Extract(Strict):
    """The pinned OSM extract (R2.1; OQ-2). All three are null until the first lookup."""

    url: Name | None = None
    sha256: Sha256 | None = None
    osm_timestamp: Name | None = None


class EmptyNetRun(Strict):
    """Settings of the empty-network test run (R4.5; D7; OQ-7): a test load, not traffic data."""

    period_s: Annotated[float, Field(gt=0)]
    duration_s: Annotated[float, Field(gt=0)]
    end_extra_s: Annotated[float, Field(ge=0)]  # the run's cap after the last departure
    seed: Annotated[int, Field(ge=0, le=2**31 - 1)]


class CheckSettings(Strict):
    """Thresholds and scopes of the automated checks (R4.9; OQ-4 to OQ-7, OQ-16)."""

    main_road_classes: Annotated[list[Name], Field(min_length=1)]
    dead_end_scope: Literal["main", "all"]
    island_min_length_m: Annotated[float, Field(ge=0)]
    test_run: EmptyNetRun
    geo_tolerance_m: Annotated[float, Field(gt=0)]
    geo_sample_junctions: Annotated[int, Field(gt=0)]


class Region(Strict):
    region: RegionName
    source: Name
    districts: Annotated[list[District], Field(min_length=1)]
    extract: Extract
    checks: CheckSettings

    @model_validator(mode="after")
    def _distinct_names(self) -> "Region":
        seen: dict[str, str] = {}
        for d in self.districts:
            for n in (d.name, *d.aliases):
                key = normalise(n)
                if key in seen and seen[key] != d.name:
                    raise ValueError(f"name {n!r} is used by districts {seen[key]!r} and {d.name!r}")
                seen[key] = d.name
        ids = [d.osm_relation for d in self.districts if d.osm_relation is not None]
        if len(ids) != len(set(ids)):
            raise ValueError(f"two districts record the same osm_relation: {sorted(ids)}")
        return self

    def pinned(self) -> bool:
        """True when the extract and every district's relation are recorded (the build needs this)."""
        return self.extract.sha256 is not None and all(d.osm_relation is not None for d in self.districts)


@dataclass(frozen=True)
class LoadedRegion:
    region: Region
    path: Path
    sha256: str  # of the file's bytes, recorded in build.json (R5.3)


def load_region(path: Path) -> LoadedRegion:
    try:
        raw = path.read_bytes()
    except FileNotFoundError as exc:
        raise MissingInput(f"region file {path} not found") from exc
    try:
        region = Region.model_validate(yaml.safe_load(raw))
    except (yaml.YAMLError, ValidationError) as exc:
        raise InvalidInput(f"region file {path} is invalid: {exc}") from exc
    return LoadedRegion(region, path, hashlib.sha256(raw).hexdigest())


# ---------------------------------------------------------------- district lookup (R1.2, R1.3; D2; OQ-15)


def normalise(name: str) -> str:
    """Case-, accent- and whitespace-insensitive form of a name, for matching only."""
    decomposed = unicodedata.normalize("NFKD", name.casefold())
    text = "".join(c for c in decomposed if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", text).strip()


@dataclass(frozen=True)
class Boundary:
    """A `boundary=administrative` relation found in the extract."""

    relation: int
    name: str
    admin_level: str | None
    name_en: str | None = None
    name_ms: str | None = None


@dataclass(frozen=True)
class Match:
    district: str
    relation: int
    osm_name: str
    admin_level: str | None
    matched_on: str  # the district name or alias that matched, or "recorded id"


def _describe(b: Boundary) -> str:
    extra = "".join(f" {k}={v!r}" for k, v in (("name:en", b.name_en), ("name:ms", b.name_ms)) if v)
    return f"r{b.relation} {b.name!r} admin_level={b.admin_level}{extra}"


def match_districts(region: Region, boundaries: list[Boundary]) -> list[Match]:
    """One relation per district, or InvalidInput naming every district that fails (R1.3).

    A district with a recorded `osm_relation` must find that relation in the extract, with a name that is
    still the district's name or an alias. Otherwise the relation is looked up by name: any
    `boundary=administrative` relation whose `name` equals the district's name or an alias (OQ-15), at the
    district's `admin_level` when the region file records one before the lookup.
    """
    by_id = {b.relation: b for b in boundaries}
    by_name: dict[str, list[Boundary]] = {}
    for b in boundaries:
        by_name.setdefault(normalise(b.name), []).append(b)

    matches: list[Match] = []
    problems: list[str] = []
    for d in region.districts:
        names = [d.name, *d.aliases]
        if d.osm_relation is not None:
            b = by_id.get(d.osm_relation)
            if b is None:
                problems.append(f"{d.name}: recorded relation {d.osm_relation} is not in the extract")
            elif normalise(b.name) not in {normalise(n) for n in names}:
                problems.append(f"{d.name}: recorded relation {d.osm_relation} is now named {b.name!r}")
            else:
                matches.append(Match(d.name, b.relation, b.name, b.admin_level, "recorded id"))
            continue
        found: dict[int, tuple[Boundary, str]] = {}
        for n in names:
            for b in by_name.get(normalise(n), []):
                if d.admin_level is None or b.admin_level == d.admin_level:  # a recorded level narrows the match
                    found.setdefault(b.relation, (b, n))
        if len(found) == 1:
            b, n = next(iter(found.values()))
            matches.append(Match(d.name, b.relation, b.name, b.admin_level, n))
        elif not found:
            near = sorted(
                (b for b in boundaries if any(normalise(n) in normalise(b.name) for n in names)),
                key=lambda b: b.relation,
            )[:10]
            hint = "; names containing it: " + ", ".join(_describe(b) for b in near) if near else ""
            problems.append(f"{d.name}: no boundary=administrative relation named {names}{hint}")
        else:
            listed = ", ".join(_describe(b) for b, _ in sorted(found.values(), key=lambda x: x[0].relation))
            problems.append(f"{d.name}: {len(found)} relations match: {listed}")
    if problems:
        raise InvalidInput("district lookup stopped (R1.3): " + "; ".join(problems))
    return matches


def with_lookup(region: Region, matches: list[Match], url: str | None, sha256: str, osm_timestamp: str | None) -> dict:
    """The region file's content with the lookup and the extract pin filled in, for `check-region --write`."""
    data = region.model_dump(mode="json", exclude_defaults=False)
    found = {m.district: m for m in matches}
    for d in data["districts"]:
        m = found[d["name"]]
        d.update(osm_relation=m.relation, osm_name=m.osm_name, admin_level=m.admin_level)
        if not d["aliases"]:
            del d["aliases"]
    data["extract"] = {"url": url if url is not None else region.extract.url, "sha256": sha256,
                       "osm_timestamp": osm_timestamp}
    return data
