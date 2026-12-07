"""Household, person and trip ids (M5a R2.9; design §6 › Tables).

`<code>h<7 digits>` and `<code>p<7 digits>`, numbered from 1 within a district; the SUMO vehicle id of a trip is
`<person_id>-<trip_no>` (AGENTS §8). The district code is three lowercase letters, so ids are plain ASCII letters,
digits and one hyphen: none of the characters SUMO refuses in an id, and no leading ':' (SUMO's internal edges).
"""

import re

from simkit.errors import InvalidInput

DIGITS = 7
MAX_INDEX = 10**DIGITS - 1
_CODE = re.compile(r"^[a-z]{3}$")
# SUMO refuses these in vehicle and network ids (SUMOXMLDefinitions::isValidVehicleID, isValidNetID).
SUMO_FORBIDDEN = set(" \t\n\r|\\'\";,<>&")
ID_PATTERN = re.compile(r"^[a-z]{3}[hp][0-9]{7}$")
TRIP_PATTERN = re.compile(r"^[a-z]{3}p[0-9]{7}-[1-9][0-9]*$")


def _make(code: str, kind: str, index: int) -> str:
    if not _CODE.match(code):
        raise InvalidInput(f"district code {code!r} is not three lowercase letters")
    if isinstance(index, bool) or not isinstance(index, int) or not 1 <= index <= MAX_INDEX:
        raise InvalidInput(f"{kind} index {index!r} is outside 1-{MAX_INDEX}: a district holds at most {MAX_INDEX:,}")
    return f"{code}{kind}{index:0{DIGITS}d}"


def household_id(code: str, index: int) -> str:
    return _make(code, "h", index)


def person_id(code: str, index: int) -> str:
    return _make(code, "p", index)


def trip_id(person: str, trip_no: int) -> str:
    """The SUMO vehicle id: `person_id` + `-` + `trip_no` (AGENTS §8)."""
    if isinstance(trip_no, bool) or not isinstance(trip_no, int) or trip_no < 1:
        raise InvalidInput(f"trip_no {trip_no!r} must be a whole number from 1")
    return f"{person}-{trip_no}"


def sumo_safe(value: str) -> bool:
    return bool(value) and not value.startswith(":") and not (set(value) & SUMO_FORBIDDEN)


def check_capacity(code: str, count: int, kind: str) -> None:
    """Stop before generating a district whose ids would overflow seven digits."""
    if count > MAX_INDEX:
        raise InvalidInput(f"district {code}: {count:,} {kind} exceed the {MAX_INDEX:,} that seven-digit ids hold")
