"""Settings, sources and trip-model files, and the trip-model gate (M5a design §3, §4, §7).

The settings and sources files are pydantic models. The trip model is read as plain YAML first: its template holds
`TODO(calibration)` where numbers belong, so only the gate decides whether it is complete, and only a model that
passes the gate is turned into the typed `TripModel` (R3.1, R3.2).
"""

import datetime
import os
import re
from collections.abc import Hashable
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Annotated, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

from simkit.errors import InputAccessDenied, InputUnreadable, InvalidInput, MissingInput
from simkit.models import Name, Sha256, Strict
from simkit.pop import AGE_BANDS, LABOUR_STATUSES, SEXES
from simkit.timewin import hhmm_to_seconds

Code = Annotated[str, Field(pattern=r"^[a-z]{3}$")]
RegionName = Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9-]*$", max_length=64)]
Text = Annotated[str, Field(min_length=1, max_length=2000)]  # URLs, citations, document titles
Shape = Literal["population_district", "lfs_district", "lfs_state_sex", "employment_sector", "wages_occupation",
                "hh_income", "hh_poverty", "transcribed"]
Attribute = Literal["persons", "labour", "sector", "occupation", "income", "poverty", "national_income", "vehicles",
                    "household_size"]
StateTable = Literal["labour", "income", "poverty"]
_NAME_KEY = re.compile(r"^(default|[a-z0-9_]+|[a-z0-9_]+@(\d{4})-(\d{4}))$")
TODO = "TODO(calibration)"
SYNTHETIC_APPROVER = "synthetic fixture"
SYNTHETIC_ENV = "SIMKIT_ALLOW_SYNTHETIC_TRIP_MODEL"
SHAPE_REASON = "trip model shape: "


_MERGE_TAG = "tag:yaml.org,2002:merge"  # the key `<<`
_VALUE_TAG = "tag:yaml.org,2002:value"  # the key `=`
_SPELLING_MAX = 80
_WORDS_MAX = 200  # of a constructor's own words: `float()` puts the whole text it was given into them
# The four scalar constructors of PyYAML that refuse a text with an exception that is not a `yaml.YAMLError`: the
# YAML kind, its tag and the classes it raises. Measured with PyYAML 6.0.4 on Python 3.12, on the inputs named here.
_REFUSED_SCALARS = (
    ("bool", "tag:yaml.org,2002:bool", (KeyError,)),  # KeyError: `!!bool x`
    # ValueError: `0x_`, an integer of 4301 digits, `!!int abc`. IndexError: `!!int ""`
    ("int", "tag:yaml.org,2002:int", (ValueError, IndexError)),
    # ValueError: `!!float abc`. IndexError: `!!float ""`
    ("float", "tag:yaml.org,2002:float", (ValueError, IndexError)),
    # ValueError: a date that does not exist, written without quotes (2026-02-30). AttributeError: `!!timestamp x`
    ("timestamp", "tag:yaml.org,2002:timestamp", (ValueError, AttributeError)),
)


class _RepeatedKey(Exception):
    """One mapping writes a key twice. Not a `yaml.YAMLError`, so the `is not YAML` branch never sees it."""

    def __init__(self, first: str, first_line: int, second: str, second_line: int):
        super().__init__(f"{second!r} at line {second_line} is the same key as {first!r} at line {first_line}")
        self.first = first
        self.first_line = first_line
        self.second = second
        self.second_line = second_line


class _ValueNotBuilt(Exception):
    """PyYAML's constructor refused one scalar with an exception that is not a `yaml.YAMLError`."""

    def __init__(self, node: yaml.Node, kind: str, cause: Exception):
        super().__init__(f"PyYAML's constructor refused a YAML {kind} with {type(cause).__name__}")
        self.node = node
        self.kind = kind
        self.cause = cause


def _refusing(kind: str, build, classes: tuple[type[Exception], ...]):
    """PyYAML's constructor `build`, with those classes turned into `_ValueNotBuilt`.

    The `try` holds the one call into PyYAML and nothing of ours, so an error of our own code is never taken for the
    user's invalid file: it still ends as exit 1, the code `simkit/errors.py` keeps for a bug.
    """

    def construct(loader, node):
        try:
            return build(loader, node)
        except classes as exc:
            raise _ValueNotBuilt(node, kind, exc) from exc

    return construct


def _spelling(node: yaml.Node) -> str:
    """A key or a value as its text writes it, never `repr()` of what was loaded: Python refuses to print a very
    long integer."""
    if isinstance(node, yaml.ScalarNode):
        return node.value[:_SPELLING_MAX]
    return f"<{node.id}>"


class _UniqueKeyLoader(yaml.SafeLoader):
    """`yaml.SafeLoader` that refuses a mapping that, as loaded, would hold fewer keys than its text writes.

    The keys of one mapping are compared as loaded, so two spellings of one dictionary key (`1` and `1.0`, `yes` and
    `true`, `a` and `"a"`, `1` and `true`) are a repeated key, and keys that stay apart as loaded (`0` and `"0"`)
    are not. A merge key (`<<`) is not a key of its own: it merges another mapping in, and a key written beside it
    overrides the merged one, which is YAML's merge rule and not a repeat.

    Its constructors of a bool, an int, a float and a timestamp are PyYAML's own, wrapped below the class: a text
    that one of them refuses with an exception that is not a `yaml.YAMLError` is raised as `_ValueNotBuilt`.
    """

    def __init__(self, stream):
        super().__init__(stream)
        self._keys_checked: set[yaml.MappingNode] = set()

    def _refuse_repeated_keys(self, node: yaml.MappingNode) -> None:
        # Once per mapping, at its first sight: `flatten_mapping` rewrites `node.value` in place, and after that
        # the pairs are no longer the ones written (merged keys stand beside the keys that override them).
        if node in self._keys_checked:
            return
        self._keys_checked.add(node)
        seen: dict = {}  # loaded key -> its key node, for this mapping only
        for key_node, _ in node.value:
            if key_node.tag == _MERGE_TAG:
                continue
            if key_node.tag == _VALUE_TAG:
                # SafeLoader has no constructor for this tag: `flatten_mapping` loads the key as the string written.
                if not isinstance(key_node, yaml.ScalarNode):
                    continue
                key = key_node.value
            else:
                key = self.construct_object(key_node, deep=True)  # cached per node: built once
            if not isinstance(key, Hashable):
                continue  # PyYAML's own `found unhashable key` follows
            if key in seen:
                first = seen[key]
                raise _RepeatedKey(_spelling(first), first.start_mark.line + 1,
                                   _spelling(key_node), key_node.start_mark.line + 1)
            seen[key] = key_node

    def construct_mapping(self, node, deep=False):
        if isinstance(node, yaml.MappingNode):
            self._refuse_repeated_keys(node)
        return super().construct_mapping(node, deep=deep)

    def flatten_mapping(self, node):
        # A mapping that another one merges in is flattened here, before (or without) its own `construct_mapping`.
        self._refuse_repeated_keys(node)
        super().flatten_mapping(node)


# `add_constructor` on a subclass copies the table of constructors first (yaml/constructor.py, `add_constructor`), so
# these four entries are `_UniqueKeyLoader`'s alone: `yaml.SafeLoader` keeps PyYAML's own functions.
for _kind, _tag, _classes in _REFUSED_SCALARS:
    _UniqueKeyLoader.add_constructor(_tag, _refusing(_kind, yaml.SafeLoader.yaml_constructors[_tag], _classes))
del _kind, _tag, _classes


def _children(node: yaml.Node):
    if isinstance(node, yaml.MappingNode):
        for key_node, value_node in node.value:
            yield key_node
            yield value_node
    elif isinstance(node, yaml.SequenceNode):
        yield from node.value


def _self_reference(root: yaml.Node) -> yaml.Node | None:
    """The first collection node that is reachable from itself, or None.

    Depth-first with an explicit stack, no recursion. Each node is walked once, however many aliases lead to it.
    """
    finished: set[int] = set()
    on_path = {id(root)}
    stack = [(root, _children(root))]
    while stack:
        node, children = stack[-1]
        child = next(children, None)
        if child is None:
            stack.pop()
            on_path.discard(id(node))
            finished.add(id(node))
        elif id(child) in on_path:
            return child
        elif isinstance(child, yaml.CollectionNode) and id(child) not in finished:
            on_path.add(id(child))
            stack.append((child, _children(child)))
    return None


def _load_yaml(path: Path, what: str):
    # The classes below are the known ways a read fails, not all of them: a path that holds a NUL byte, for one,
    # raises ValueError and is not caught.
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise MissingInput(f"{what} {path} not found") from exc
    except PermissionError as exc:
        raise InputAccessDenied(f"{what} {path} cannot be read: {exc.strerror or exc}") from exc
    except OSError as exc:  # a folder, a path under a file, a symlink loop, an I/O error
        raise InputUnreadable(f"{what} {path} cannot be read: {exc.strerror or exc}") from exc
    except UnicodeDecodeError as exc:
        raise InvalidInput(f"{what} {path} is not UTF-8 text: {exc}") from exc
    # An exception of the load that is not a `yaml.YAMLError` is handled in one place only: where PyYAML builds a bool,
    # an int, a float or a timestamp from one scalar. `_UniqueKeyLoader` wraps those four constructors, and each turns
    # the classes measured for it (`_REFUSED_SCALARS`) into `_ValueNotBuilt`, which is refused below as InvalidInput.
    # The known ones, not all: KeyError from the bool (`!!bool x`); ValueError (`0x_`; an integer of more than 4300
    # digits; `!!int abc`) and IndexError (`!!int ""`) from the int; ValueError (`!!float abc`) and IndexError
    # (`!!float ""`) from the float; ValueError (an unquoted date that does not exist, 2026-02-30) and AttributeError
    # (`!!timestamp x`) from the timestamp. Any other class, from these four or from another part of the load, is
    # still not handled and ends as a traceback (exit 1). One of them is known and left on purpose, RecursionError:
    # measured, a value nested 1200 levels deep raises it in the composer (`get_single_node`), and a key nested 400
    # levels deep in the constructor. It says that the stack ran out, not where it was used up, so catching it here
    # could report an endless recursion of our own as the user's invalid file.
    try:
        loader = _UniqueKeyLoader(text)  # inside the try: the reader refuses unprintable characters here
        try:
            node = loader.get_single_node()
            if node is None:
                return None
            # Before construction: `flatten_mapping` takes the merge pair out of a mapping that merges itself
            # (`&a {<<: *a}`), so after it this check would find nothing and that mapping would load as `{}`.
            loop = _self_reference(node)
            if loop is not None:
                raise InvalidInput(f"{what} {path} holds an alias that refers to itself: the value that starts at "
                                   f"line {loop.start_mark.line + 1} contains itself")
            return loader.construct_document(node)
        finally:
            loader.dispose()
    except _RepeatedKey as exc:
        raise InvalidInput(f"{what} {path} repeats a key: {exc.second!r} at line {exc.second_line} is the same key "
                           f"as {exc.first!r} at line {exc.first_line}; a mapping may write each key once") from exc
    except _ValueNotBuilt as exc:
        cause = exc.cause
        raise InvalidInput(f"{what} {path} holds {_spelling(exc.node)!r} at line {exc.node.start_mark.line + 1}, "
                           f"which cannot be loaded as a YAML {exc.kind} "
                           f"({type(cause).__name__}: {str(cause)[:_WORDS_MAX]})") from exc
    except yaml.YAMLError as exc:
        raise InvalidInput(f"{what} {path} is not YAML: {exc}") from exc


# ---------------------------------------------------------------- sources (design §4)


class Transcribed(Strict):
    document: Text
    document_sha256: Sha256 | None = None
    table: Text
    pages: Text
    by: Text | None = None
    checked_by: Text | None = None


class SourceEntry(Strict):
    id: Annotated[str, Field(pattern=r"^[a-z0-9_]+$")]
    url: Text
    file: Name
    sha256: Sha256 | None  # null in the template; build and check-sources refuse it (design §4)
    licence: Text
    publisher: Text
    shape: Shape
    transcribed: Transcribed | None = None

    @model_validator(mode="after")
    def _transcription(self) -> "SourceEntry":
        if (self.shape == "transcribed") != (self.transcribed is not None):
            raise ValueError(f"source {self.id}: shape 'transcribed' and a 'transcribed' block go together")
        return self


class SourcesFile(Strict):
    note: str | None = None
    sources: Annotated[list[SourceEntry], Field(min_length=1)]

    @model_validator(mode="after")
    def _unique(self) -> "SourcesFile":
        ids = [s.id for s in self.sources]
        if len(ids) != len(set(ids)):
            raise ValueError(f"source ids repeat: {sorted(ids)}")
        return self

    def by_id(self) -> dict[str, SourceEntry]:
        return {s.id: s for s in self.sources}


# ---------------------------------------------------------------- settings (design §3)


class PolygonsRef(Strict):
    file: Name
    sha256: Sha256 | None  # null until the polygons file lands; build refuses null (design §3)
    network: Name


class DistrictSpec(Strict):
    name: Name
    code: Code
    state: Name
    names: dict[str, Name]
    state_tables: list[StateTable] = []

    @field_validator("names")
    @classmethod
    def _keys(cls, v: dict[str, str]) -> dict[str, str]:
        if "default" not in v:
            raise ValueError("names must have a 'default' spelling")
        for key in v:
            m = _NAME_KEY.match(key)
            if not m:
                raise ValueError(f"name key {key!r} is not default, <source id> or <source id>@<from>-<to>")
            if m.group(2) and int(m.group(2)) > int(m.group(3)):
                raise ValueError(f"name key {key!r}: the year range runs backwards")
        return v

    def spelling(self, source_id: str, year: int) -> str:
        """The name a table uses for this district (design §3 › Name keys)."""
        for key, value in sorted(self.names.items()):
            m = _NAME_KEY.match(key)
            if m.group(2) and key.split("@")[0] == source_id and int(m.group(2)) <= year <= int(m.group(3)):
                return value
        return self.names.get(source_id, self.names["default"])


class AttributeSource(Strict):
    source: Annotated[str, Field(pattern=r"^[a-z0-9_]+$")]
    year: int
    state_source: Annotated[str, Field(pattern=r"^[a-z0-9_]+$")] | None = None


class Methods(Strict):
    household_size: Literal["zero_truncated_poisson"]
    head_min_age_band: str
    home_place: Literal["uniform_in_district"]

    @field_validator("head_min_age_band")
    @classmethod
    def _band(cls, v: str) -> str:
        if v not in AGE_BANDS:
            raise ValueError(f"{v!r} is not an age band")
        return v


class IncomeBand(Strict):
    name: Name
    min_rm: Annotated[int, Field(ge=0)]
    max_rm: Annotated[int, Field(gt=0)] | None = None  # None: no upper bound


class IncomeBands(Strict):
    source: Annotated[str, Field(pattern=r"^[a-z0-9_]+$")]
    bands: Annotated[list[IncomeBand], Field(min_length=1)]


class PovertyLine(Strict):
    source: Annotated[str, Field(pattern=r"^[a-z0-9_]+$")]
    by_state: dict[str, Annotated[int, Field(gt=0)]]  # monthly household income, RM


class StyleShares(Strict):
    source: Annotated[str, Field(pattern=r"^[a-z0-9_]+$")]
    shares: dict[Name, Annotated[float, Field(gt=0)]]

    @model_validator(mode="after")
    def _sum(self) -> "StyleShares":
        if abs(sum(self.shares.values()) - 1.0) > 1e-9:
            raise ValueError(f"driving-style shares sum to {sum(self.shares.values())}, not 1")
        return self


class CheckSettings(Strict):
    match_cell_tolerance: Annotated[int, Field(ge=0)]
    bias_fail_threshold: Annotated[float, Field(gt=0, le=1)] | None = None


REQUIRED_ATTRIBUTES = ("persons", "labour", "sector", "occupation", "income", "poverty", "national_income",
                       "vehicles", "household_size")


class Settings(Strict):
    note: str | None = None
    region: RegionName
    region_code: Code
    sources: Name
    polygons: PolygonsRef
    data_year: Annotated[int, Field(ge=1900, le=2100)]
    seed: Annotated[int, Field(ge=0, le=2**31 - 1)]
    sample_fraction: str
    districts: Annotated[list[DistrictSpec], Field(min_length=1)]
    attributes: dict[Attribute, AttributeSource]
    methods: Methods
    income_bands: IncomeBands | None = None
    poverty_line: PovertyLine | None = None
    driving_style_shares: StyleShares | None = None
    checks: CheckSettings

    @field_validator("sample_fraction")
    @classmethod
    def _fraction(cls, v: str) -> str:
        try:
            f = Decimal(v)
        except InvalidOperation as exc:
            raise ValueError(f"sample_fraction {v!r} is not a number") from exc
        if not f.is_finite() or not (0 < f <= 1):
            raise ValueError(f"sample_fraction must be in (0, 1], not {v}")
        return v

    @model_validator(mode="after")
    def _consistent(self) -> "Settings":
        codes = [d.code for d in self.districts]
        names = [d.name for d in self.districts]
        if len(codes) != len(set(codes)) or len(names) != len(set(names)):
            raise ValueError("district codes and names must be unique")
        missing = [a for a in REQUIRED_ATTRIBUTES if a not in self.attributes]
        if missing:
            raise ValueError(f"attributes missing: {missing}")
        for d in self.districts:
            for t in d.state_tables:
                if self.attributes[t].state_source is None:
                    raise ValueError(f"district {d.name} takes {t} from a state table, but {t} has no state_source")
        return self

    @property
    def fraction(self) -> Decimal:
        return Decimal(self.sample_fraction)

    def districts_by_code(self) -> list[DistrictSpec]:
        """Districts in ascending code order: the order of generation and of every output file (design §10)."""
        return sorted(self.districts, key=lambda d: d.code)

    def source_ids(self) -> set[str]:
        ids = set()
        for a in self.attributes.values():
            ids.add(a.source)
            if a.state_source:
                ids.add(a.state_source)
        for extra in (self.income_bands, self.poverty_line, self.driving_style_shares):
            if extra is not None:
                ids.add(extra.source)
        return ids


def check_against_sources(settings: Settings, sources: SourcesFile) -> None:
    """Every source id the settings name exists, and every name key names a known source (design §3)."""
    known = sources.by_id()
    missing = sorted(settings.source_ids() - known.keys())
    if missing:
        raise InvalidInput(f"the settings name sources the sources file lacks: {missing}")
    for d in settings.districts:
        for key in d.names:
            sid = key.split("@")[0]
            if key != "default" and sid not in known:
                raise InvalidInput(f"district {d.name}: name key {key!r} names an unknown source")


def load_settings(path: Path) -> Settings:
    data = _load_yaml(path, "settings file")
    try:
        return Settings.model_validate(data)
    except ValidationError as exc:
        raise InvalidInput(f"settings file {path} is invalid: {exc}") from exc


def load_sources(path: Path) -> SourcesFile:
    data = _load_yaml(path, "sources file")
    try:
        return SourcesFile.model_validate(data)
    except ValidationError as exc:
        raise InvalidInput(f"sources file {path} is invalid: {exc}") from exc


def resolve(settings_path: Path, relative: str) -> Path:
    return (settings_path.parent / relative).resolve()


# ---------------------------------------------------------------- trip model (design §7)

WHO_RULES = ("every_person", "employed_only", "by_age_band")
DESTINATION_RULES = ("same_district", "uniform_in_region")  # gravity: not in this build (docs/50)
KEY_FIELDS = ("age_band", "labour_status", "sex", "owns_car", "owns_motorcycle")
PERSONAL_KEYS = ("age_band", "labour_status", "sex")  # reading these needs a published citation (R3.4, OQ-19)
# The values a person or a household can have for each key field. `_profiles` builds its profiles from these and the
# gate tests a row's key against them, so the two cannot drift apart.
KEY_VALUES = {
    "age_band": AGE_BANDS,
    "labour_status": (*LABOUR_STATUSES, "not_working_age"),
    "sex": SEXES,
    "owns_car": (False, True),
    "owns_motorcycle": (False, True),
}


class TripSource(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: Annotated[str, Field(pattern=r"^[a-z0-9_]+$")]
    citation: Text
    url: Text
    where: Text


class KeyedDistribution(BaseModel):
    model_config = ConfigDict(extra="forbid")
    key: dict[str, str | bool] = {}
    distribution: dict[str, float]
    source: str


class KeyedShares(BaseModel):
    model_config = ConfigDict(extra="forbid")
    key: dict[str, str | bool] = {}
    shares: dict[str, float]
    source: str


class DepartProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    purpose: str
    bins: list[tuple[str, str, float]]
    source: str


class WhoTravels(BaseModel):
    model_config = ConfigDict(extra="forbid")
    rule: str
    age_bands: list[str] = []
    source: str


class Destination(BaseModel):
    model_config = ConfigDict(extra="forbid")
    rule: str
    parameters: dict[str, float] = {}
    source: str


class Approval(BaseModel):
    model_config = ConfigDict(extra="forbid")
    by: str | None
    date: str | None


class TripModel(BaseModel):
    """A trip model that passed the gate: every value present and numeric (design §7)."""

    model_config = ConfigDict(extra="forbid")
    note: str | None = None
    approval: Approval
    day_start: str
    sources: list[TripSource] = []
    who_travels: WhoTravels
    trips_per_day: list[KeyedDistribution]
    purposes: list[KeyedShares]
    return_home: bool
    modes: list[KeyedShares]
    mode_vehicle: dict[str, str | None]
    depart_profiles: list[DepartProfile]
    destination: Destination


def _todo_paths(obj, path="") -> list[str]:
    out = []
    if isinstance(obj, dict):
        for k in sorted(obj, key=str):
            out += _todo_paths(obj[k], f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out += _todo_paths(v, f"{path}[{i}]")
    elif isinstance(obj, str) and TODO in obj:
        out.append(path)
    return out


def hhmm_seconds(value: str) -> int:
    """'HH:MM' Malaysia time to seconds since 00:00: the time base M2 defines (simkit.timewin)."""
    try:
        return hhmm_to_seconds(value)
    except ValueError as exc:
        raise ValueError(f"{value!r} is not HH:MM") from exc


def map_to_day(t: int, day_start: int) -> int:
    """A time before day_start belongs to the next morning (design §7; R3.3)."""
    return t + 86_400 if t < day_start else t


def map_end_to_day(t: int, day_start: int) -> int:
    """A bin's end: an end at day_start itself closes the day, so it maps to the next morning too."""
    return t + 86_400 if t <= day_start else t


def _is_synthetic_approver(by) -> bool:
    # A `!!binary` value loads as bytes, and the typed model takes bytes that are UTF-8 as that text.
    if isinstance(by, bytes):
        return by == SYNTHETIC_APPROVER.encode()
    return by == SYNTHETIC_APPROVER


_UNQUOTED_TIME = "YAML reads an unquoted time such as 18:00 as a number"


def _is_whole_number(value) -> bool:
    """A whole number as YAML loads one. To Python `true` is an int too; here it is not a whole number."""
    return isinstance(value, int) and not isinstance(value, bool)


def _shown(value) -> str:
    """`repr()` for a gate reason. Python refuses to print a very long integer, also inside a list or a mapping."""
    try:
        return repr(value)
    except ValueError:
        return "<a value that holds an integer too long to print>"


def gate(raw, environ=None) -> list[str]:
    """Every reason the trip model cannot be used; an empty list means it passed (design §7)."""
    environ = os.environ if environ is None else environ
    reasons: list[str] = []
    if not isinstance(raw, dict):
        return ["the trip model is not a mapping"]
    for p in _todo_paths(raw):
        reasons.append(f"TODO(calibration) at {p}")
    approval = raw.get("approval") or {}
    if not isinstance(approval, dict) or not approval.get("by") or not approval.get("date"):
        reasons.append("approval missing: approval.by and approval.date must be set")
    elif _is_synthetic_approver(approval.get("by")) and environ.get(SYNTHETIC_ENV) != "1":
        reasons.append(f"approved by '{SYNTHETIC_APPROVER}': a test fixture, refused outside tests")
    if isinstance(approval, dict) and isinstance(approval.get("date"), datetime.date):
        reasons.append(f'approval.date: {approval["date"]} is a date to YAML, not text; '
                       f'quote it ("{approval["date"]}")')
    day_start = None
    if _is_whole_number(raw.get("day_start")):
        reasons.append(f"day_start: {_shown(raw.get('day_start'))} is a number where a time belongs; "
                       f"{_UNQUOTED_TIME}, so quote the time, as in \"18:00\"")
    elif not _todo_paths(raw.get("day_start")):
        try:
            day_start = hhmm_seconds(str(raw.get("day_start")))
        except ValueError:
            reasons.append(f"day_start {raw.get('day_start')!r} is not HH:MM")
    sources = {}
    raw_sources = raw.get("sources") or []
    if not isinstance(raw_sources, list):
        reasons.append("sources must be a list")
        raw_sources = []
    for i, s in enumerate(raw_sources):
        if not isinstance(s, dict) or not isinstance(s.get("id"), str) or not s.get("id"):
            reasons.append(f"sources[{i}]: must be a mapping with a text id")
        elif all(str(s.get(f) or "").strip() for f in ("citation", "url", "where")):
            sources[s["id"]] = s
        else:
            reasons.append(f"source {s.get('id')}: citation, url and where must all be set")

    def check_source(block_name: str, block: dict, personal: bool) -> None:
        src = block.get("source") if isinstance(block, dict) else None
        if src is None or (isinstance(src, str) and TODO in src):
            if src is None:
                reasons.append(f"{block_name}: no source")
            return
        if not isinstance(src, str):
            reasons.append(f"{block_name}: source {src!r} must be a sources id or 'assumption'")
            return
        if src == "assumption":
            if personal:
                reasons.append(f"{block_name} reads age, sex, labour status, job or income: 'assumption' is not "
                               f"enough, it must name a published source (R3.4)")
        elif src not in sources:
            reasons.append(f"{block_name}: source {src!r} is not an entry in sources")

    def numbers(block_name: str, mapping) -> None:
        if not isinstance(mapping, dict) or not mapping:
            reasons.append(f"{block_name}: empty")
            return
        vals = []
        summable = True  # False once a value has no place in a sum: a NaN, an integer beyond the float range
        for k in sorted(mapping, key=str):
            v = mapping[k]
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                if not (isinstance(v, str) and TODO in v):
                    reasons.append(f"{block_name}.{k}: {v!r} is not a number")
                return
            if v != v:  # NaN. Not math.isnan: it raises OverflowError for an integer beyond the float range.
                reasons.append(f"{block_name}.{k}: NaN is not a share")
                summable = False
                continue
            if v < 0:
                reasons.append(f"{block_name}.{k}: negative")
            try:
                vals.append(float(v))
            except OverflowError:
                reasons.append(f"{block_name}.{k}: an integer beyond the float range is not a share")
                summable = False
        if summable and abs(sum(vals) - 1.0) > 1e-9:
            reasons.append(f"{block_name}: shares sum to {sum(vals)}, not 1")

    def keyed(block_name: str, rows, field: str) -> None:
        if not isinstance(rows, list) or not rows:
            reasons.append(f"{block_name}: no rows")
            return
        for i, row in enumerate(rows):
            name = f"{block_name}[{i}]"
            if not isinstance(row, dict):
                reasons.append(f"{name}: not a mapping")
                continue
            key = row.get("key") or {}
            if not isinstance(key, dict):
                reasons.append(f"{name}: key must be a mapping of field to value")
                key = {}
            bad = sorted(str(k) for k in set(key) - set(KEY_FIELDS))
            if bad:
                reasons.append(f"{name}: unknown key fields {bad}")
            for key_field in KEY_FIELDS:
                if key_field not in key:
                    continue
                value = key[key_field]
                if isinstance(value, str) and TODO in value:
                    continue  # it has its TODO(calibration) reason
                if not any(value == real for real in KEY_VALUES[key_field]):
                    listed = ", ".join(str(real).lower() if isinstance(real, bool) else real
                                       for real in KEY_VALUES[key_field])
                    reasons.append(f"{name}: key {key_field} is {_shown(value)}, which names nothing: no person or "
                                   f"household has that value ({key_field} is one of: {listed})")
            check_source(name, row, personal=bool(set(key) & set(PERSONAL_KEYS)))
            numbers(f"{name}.{field}", row.get(field))
        _overlaps(block_name, rows)

    def _key(r):
        k = (r.get("key") or {}) if isinstance(r, dict) else None
        return k if isinstance(k, dict) else None

    def _overlaps(block_name: str, rows) -> None:
        for prof in _profiles():
            hits = [i for i, r in enumerate(rows) if _key(r) is not None and _matches(_key(r), prof)]
            if len(hits) > 1:
                reasons.append(f"{block_name}: rows {hits} both match {prof}; rows must not overlap")
                return
            if not hits and travels(prof):
                reasons.append(f"{block_name}: no row matches {prof}; every person who travels needs one")
                return

    who = raw.get("who_travels") or {}
    if not isinstance(who, dict):
        reasons.append("who_travels must be a mapping")
        who = {}
    rule = who.get("rule")
    bands = who.get("age_bands") or []
    if not isinstance(bands, list) or not all(isinstance(b, str) for b in bands):
        reasons.append("who_travels.age_bands must be a list of age bands")
        bands = []
    if rule is not None and not (isinstance(rule, str) and TODO in rule):
        if not isinstance(rule, str) or rule not in WHO_RULES:
            reasons.append(f"who_travels.rule {rule!r} is not one of {list(WHO_RULES)}")
        if rule == "by_age_band" and not (bands and all(b in AGE_BANDS for b in bands)):
            reasons.append("who_travels.age_bands must list age bands")
        if rule != "by_age_band" and bands:
            reasons.append(f"who_travels.age_bands is read only by the rule by_age_band, not {rule!r}")
    check_source("who_travels", who, personal=rule in ("employed_only", "by_age_band"))

    def travels(prof: dict) -> bool:
        if not isinstance(rule, str) or rule not in WHO_RULES:
            return False  # already a reason; coverage is checked once the rule is known
        return who_selects(rule, bands, prof)

    def rows_of(block: str) -> list:
        """A keyed block's rows, or no rows when it is not a list (keyed() gives that reason)."""
        rows = raw.get(block) or []
        return rows if isinstance(rows, list) else []

    keyed("trips_per_day", raw.get("trips_per_day"), "distribution")
    for i, row in enumerate(rows_of("trips_per_day")):
        dist = row.get("distribution") if isinstance(row, dict) else None
        for k in dist if isinstance(dist, dict) else {}:
            if _is_whole_number(k):
                reasons.append(f"trips_per_day[{i}].distribution: the trip count {_shown(k)} is a number to YAML, "
                               f"not text; quote it (\"{_shown(k)}\")")
            if not str(k).isdigit():
                reasons.append(f"trips_per_day[{i}].distribution: {k!r} is not a trip count")
    keyed("purposes", raw.get("purposes"), "shares")
    keyed("modes", raw.get("modes"), "shares")

    rh = raw.get("return_home")
    if not isinstance(rh, bool) and not (isinstance(rh, str) and TODO in rh):
        reasons.append("return_home must be true or false")

    mv = raw.get("mode_vehicle") or {}
    if not isinstance(mv, dict):
        reasons.append("mode_vehicle must be a mapping of mode to vehicle class")
        mv = {}
    for mode, vc in sorted(mv.items(), key=lambda kv: str(kv[0])):
        if vc not in ("passenger", "motorcycle", None):
            reasons.append(f"mode_vehicle.{mode}: {vc!r} is not passenger, motorcycle or null")
    for i, row in enumerate(rows_of("modes")):
        shares = row.get("shares") if isinstance(row, dict) else None
        for mode in shares if isinstance(shares, dict) else {}:
            if mode not in mv:
                reasons.append(f"modes[{i}]: mode {mode!r} has no entry in mode_vehicle")

    purposes = set()
    for row in rows_of("purposes"):
        shares = row.get("shares") if isinstance(row, dict) else None
        if isinstance(shares, dict):
            purposes |= set(shares)
    profiled = set()
    profiles = raw.get("depart_profiles") or []
    if not isinstance(profiles, list):
        reasons.append("depart_profiles must be a list")
        profiles = []
    for i, prof in enumerate(profiles):
        name = f"depart_profiles[{i}]"
        if not isinstance(prof, dict):
            reasons.append(f"{name}: not a mapping")
            continue
        purpose = prof.get("purpose")
        if not isinstance(purpose, str):
            reasons.append(f"{name}: purpose must be text")
        elif purpose in profiled:
            reasons.append(f"{name}: purpose {purpose!r} has a depart profile already; one profile per purpose")
        profiled.add(purpose if isinstance(purpose, str) else None)
        check_source(name, prof, personal=False)
        shares = {}
        bins = prof.get("bins") or []
        for j, b in enumerate(bins if isinstance(bins, list) else [None]):
            if not (isinstance(b, list) and len(b) == 3):
                reasons.append(f"{name}.bins[{j}]: must be [from, to, share]")
                continue
            shares[str(j)] = b[2]
            if any(_is_whole_number(x) for x in b[:2]):
                reasons.append(f"{name}.bins[{j}]: {_shown(b[:2])} holds a number where a time belongs; "
                               f"{_UNQUOTED_TIME}, so quote each time, as in \"18:00\"")
            if day_start is not None and not any(TODO in str(x) for x in b[:2]):
                try:
                    if _is_whole_number(b[0]):
                        continue  # the reason above stands in place of "is not HH:MM"; the check ends where it did
                    lo = map_to_day(hhmm_seconds(str(b[0])), day_start)
                    if _is_whole_number(b[1]):
                        continue
                    hi = map_end_to_day(hhmm_seconds(str(b[1])), day_start)
                    if str(b[0]) == str(b[1]):
                        reasons.append(f"{name}.bins[{j}]: starts and ends at {b[0]}; a bin needs a width")
                    elif hi <= lo:
                        reasons.append(f"{name}.bins[{j}]: ends before it starts once mapped by day_start "
                                       f"(it straddles day_start or midnight wrongly); split it")
                except ValueError as exc:
                    reasons.append(f"{name}.bins[{j}]: {exc}")
        numbers(f"{name}.bins", shares)
    for p in sorted(purposes - profiled, key=str):
        reasons.append(f"purpose {p!r} has no depart profile")

    dest = raw.get("destination") or {}
    if not isinstance(dest, dict):
        reasons.append("destination must be a mapping")
        dest = {}
    drule = dest.get("rule")
    if drule is not None and not (isinstance(drule, str) and TODO in drule):
        if not isinstance(drule, str) or drule not in DESTINATION_RULES:
            reasons.append(f"destination.rule {drule!r} is not one of {list(DESTINATION_RULES)}")
        elif dest.get("parameters"):
            reasons.append(f"destination.rule {drule} takes no parameters; they would be ignored")
    check_source("destination", dest, personal=False)

    reasons += [f"{SHAPE_REASON}{r}" for r in _unknown_keys(raw)]  # always: a misspelt key is an invalid model
    if not reasons:
        try:
            TripModel.model_validate(raw)
        except ValidationError as exc:
            reasons.append(f"{SHAPE_REASON}{exc}")
    return sorted(set(reasons))


def _unknown_keys(raw: dict) -> list[str]:
    """Keys the trip model's shape does not have, at the top and in each block: a misspelt key (design §13, exit 2)."""
    def extra(where: str, block, model) -> list[str]:
        if not isinstance(block, dict):
            return []
        return [f"unknown key {where}{k!r}" for k in sorted(set(block) - set(model.model_fields), key=str)]

    out = extra("", raw, TripModel)
    for name, model in (("approval", Approval), ("who_travels", WhoTravels), ("destination", Destination)):
        out += extra(f"{name}.", raw.get(name), model)
    for name, model in (("sources", TripSource), ("trips_per_day", KeyedDistribution), ("purposes", KeyedShares),
                        ("modes", KeyedShares), ("depart_profiles", DepartProfile)):
        rows = raw.get(name)
        for i, row in enumerate(rows if isinstance(rows, list) else []):
            out += extra(f"{name}[{i}].", row, model)
    return out


def _profiles() -> list[dict]:
    """Every combination of the key fields a person and household can have, for the overlap check."""
    out = []
    for band in KEY_VALUES["age_band"]:
        for status in KEY_VALUES["labour_status"]:
            for sex in KEY_VALUES["sex"]:
                for car in KEY_VALUES["owns_car"]:
                    for moto in KEY_VALUES["owns_motorcycle"]:
                        out.append({"age_band": band, "labour_status": status, "sex": sex, "owns_car": car,
                                    "owns_motorcycle": moto})
    return out


def _matches(key: dict, profile: dict) -> bool:
    return all(profile.get(k) == v for k, v in key.items())


def who_selects(rule: str, age_bands: list[str], profile: dict) -> bool:
    """Whether `who_travels` selects a person with this profile (design §7)."""
    if rule == "every_person":
        return True
    if rule == "employed_only":
        return profile["labour_status"] == "employed"
    if rule == "by_age_band":
        return profile["age_band"] in age_bands
    raise ValueError(f"unknown who_travels rule {rule!r}")


def load_trip_model(path: Path):
    """The raw YAML, for the gate. The synthetic fixture is refused by its approver, not its path (design §7)."""
    return _load_yaml(path, "trip model")
