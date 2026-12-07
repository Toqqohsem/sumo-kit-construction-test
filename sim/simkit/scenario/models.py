"""Library file models (M5b design §3; R1.1). Light: pydantic only.

A number is `{value, source}`, or the string `TODO(calibration)` where no source exists yet (R1.2). The models accept
TODO so a template validates as a shape; the gate (library.py) refuses every TODO before a file is used.
"""

from typing import Annotated, Literal

from pydantic import Field, model_validator

from simkit.models import Name, Strict

TODO = "TODO(calibration)"
Todo = Literal["TODO(calibration)"]
Unknown = Literal["unknown"]  # D16: an approved "not known", distinct from TODO
Text = Annotated[str, Field(min_length=1, max_length=2000)]
Id = Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9.-]*$", max_length=128)]
HHMM = Annotated[str, Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")]

# FS › How: SUMO settings names exactly these as the mapping table's parameters (R2.2).
SHIFT_PARAMS = ("jmDriveAfterRedTime", "jmIgnoreFoeProb", "lcAssertive", "lcPushy", "minGap", "minGapLat",
                "speedFactor", "tau")
ShiftParam = Literal["jmDriveAfterRedTime", "jmIgnoreFoeProb", "lcAssertive", "lcPushy", "minGap", "minGapLat",
                     "speedFactor", "tau"]
OTHER_CLASSES = ("bus", "motorcycle", "trailer", "truck")  # one type each (R2.1)
FLEET_CLASSES = ("bus", "delivery", "trailer", "truck")
STYLES = ("angry", "anxious", "careful", "dissociative", "risky")  # FS's five (OQ-4: until answered, these names)
VTYPE_FACTOR_PARAMS = ("accel", "decel", "minGap", "tau")  # FS rain row: longer gaps, gentler acceleration


class Source(Strict):
    id: Id
    citation: Text
    url: Text
    where: Text


class Approval(Strict):
    by: Text | None = None
    date: Text | None = None


class Number(Strict):
    value: Annotated[float, Field(allow_inf_nan=False)]  # NaN and infinity reach SUMO as text it may accept
    source: Name


class TimeOfDay(Strict):
    value: HHMM
    source: Name


class EdgeList(Strict):
    value: Annotated[list[Name], Field(min_length=1)]
    source: Name


Num = Number | Todo


class Library(Strict):
    id: Id
    approval: Approval
    sources: list[Source] = []


# ---------------------------------------------------------------- personas (design §3.3)


class Shift(Strict):
    factor: Num | None = None
    set: Num | None = None

    @model_validator(mode="after")
    def _one(self) -> "Shift":
        if (self.factor is None) == (self.set is None):
            raise ValueError("a shift is {factor: …} or {set: …}, exactly one")
        return self


class Style(Strict):
    share: Num
    shift: dict[ShiftParam, Shift] = {}


class ClassSpec(Strict):
    shift: dict[ShiftParam, Shift] = {}


class PersonaLibrary(Library):
    calibrated: bool
    defaults: Literal["sumo-1.28"]
    styles: Annotated[dict[Id, Style], Field(min_length=1)]  # cars only: one share table (R2.3)
    classes: dict[Literal["bus", "motorcycle", "trailer", "truck"], ClassSpec] = {}
    urgency: None = None  # OQ-5: no urgency variant in v0


# ---------------------------------------------------------------- fleets (design §3.4)


class Fleet(Library):
    vclass: Literal["bus", "delivery", "trailer", "truck"]
    length_m: Num
    width_m: Num
    accel: Num
    decel: Num
    mass_kg: Num | Unknown  # laden mass, SUMO's `mass`
    gvw_kg: Num | Unknown  # registered gross vehicle weight (BDM), for the ban warning (R4.1)


# ---------------------------------------------------------------- conditions (design §3.5)


class Window(Strict):
    start: TimeOfDay | Todo
    end: TimeOfDay | Todo


WindowSpec = Literal["whole_run"] | Window


class LaneSpeedFactor(Strict):
    kind: Literal["lane_speed_factor"]
    window: WindowSpec
    factor: Num


class VTypeFactors(Strict):
    kind: Literal["vtype_factors"]
    window: WindowSpec  # the gate refuses anything but whole_run (D6)
    factors: Annotated[dict[Literal["accel", "decel", "minGap", "tau"], Num], Field(min_length=1)]


class ClosedEdges(Strict):
    kind: Literal["closed_edges"]
    window: WindowSpec
    network_version: Name | Todo | None = None
    edges: EdgeList | Todo


Change = Annotated[LaneSpeedFactor | VTypeFactors | ClosedEdges, Field(discriminator="kind")]


class Condition(Library):
    changes: Annotated[list[Change], Field(min_length=1)]


# ---------------------------------------------------------------- closures and origins (design §3.6)


class Closure(Strict):
    id: Id
    approaches: Annotated[list[Name], Field(min_length=1)]
    source: Name


class ClosureFile(Library):
    closures: list[Closure] = []


class Origin(Strict):
    id: Id
    edge: Name
    pos_m: Num


class OriginFile(Library):
    network_version: Name | None = None
    origins: list[Origin] = []


KINDS: dict[str, type[Library]] = {"personas": PersonaLibrary, "fleets": Fleet, "conditions": Condition,
                                   "closures": ClosureFile, "origins": OriginFile}
VERSIONED = ("personas", "fleets", "conditions")  # their ids end -v<N> (R1.1)
