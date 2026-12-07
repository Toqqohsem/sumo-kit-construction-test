"""UTM on WGS84, both ways, in pure Python (M3 D10; R4.6).

`sumolib`'s `convertXY2LonLat` imports `pyproj`, which neither the image nor the CI host has (AGENTS §3
pins the stack). The geo check needs only the inverse of the projection `netconvert --proj.utm` writes,
so simkit carries it: the Krüger series to sixth order in n, as given by C. F. F. Karney, "Transverse
Mercator with an accuracy of a few nanometers", J. Geodesy 85 (2011), eqs. (35)-(36). Within a UTM zone
the series is accurate to well under a millimetre. The forward direction is here for the tests.
"""

import math
import re
from dataclasses import dataclass

A_WGS84 = 6378137.0
F_WGS84 = 1 / 298.257223563
K0 = 0.9996
FALSE_EASTING = 500000.0
FALSE_NORTHING_SOUTH = 10000000.0

_n = F_WGS84 / (2 - F_WGS84)
_n2, _n3, _n4, _n5, _n6 = _n**2, _n**3, _n**4, _n**5, _n**6
_A = A_WGS84 / (1 + _n) * (1 + _n2 / 4 + _n4 / 64 + _n6 / 256)  # 2*pi*A is the meridian's circumference
_E = math.sqrt(F_WGS84 * (2 - F_WGS84))  # first eccentricity

_ALPHA = (
    _n / 2 - 2 * _n2 / 3 + 5 * _n3 / 16 + 41 * _n4 / 180 - 127 * _n5 / 288 + 7891 * _n6 / 37800,
    13 * _n2 / 48 - 3 * _n3 / 5 + 557 * _n4 / 1440 + 281 * _n5 / 630 - 1983433 * _n6 / 1935360,
    61 * _n3 / 240 - 103 * _n4 / 140 + 15061 * _n5 / 26880 + 167603 * _n6 / 181440,
    49561 * _n4 / 161280 - 179 * _n5 / 168 + 6601661 * _n6 / 7257600,
    34729 * _n5 / 80640 - 3418889 * _n6 / 1995840,
    212378941 * _n6 / 319334400,
)
_BETA = (
    _n / 2 - 2 * _n2 / 3 + 37 * _n3 / 96 - _n4 / 360 - 81 * _n5 / 512 + 96199 * _n6 / 604800,
    _n2 / 48 + _n3 / 15 - 437 * _n4 / 1440 + 46 * _n5 / 105 - 1118711 * _n6 / 3870720,
    17 * _n3 / 480 - 37 * _n4 / 840 - 209 * _n5 / 4480 + 5569 * _n6 / 90720,
    4397 * _n4 / 161280 - 11 * _n5 / 504 - 830251 * _n6 / 7257600,
    4583 * _n5 / 161280 - 108847 * _n6 / 3991680,
    20648693 * _n6 / 638668800,
)


@dataclass(frozen=True)
class Zone:
    number: int  # 1..60
    south: bool

    @property
    def central_meridian(self) -> float:
        return -183.0 + 6.0 * self.number


_WGS84 = re.compile(r"^\+?(ellps|datum)=WGS84$", re.IGNORECASE)


def parse_proj(proj: str) -> Zone | None:
    """The zone of a `+proj=utm` WGS84 projection string, or None for anything else.

    netconvert writes, for example, "+proj=utm +zone=47 +ellps=WGS84 +datum=WGS84 +units=m +no_defs".
    """
    tokens = proj.split()
    params = {}
    for t in tokens:
        key, _, value = t.lstrip("+").partition("=")
        params[key.lower()] = value
    if params.get("proj") != "utm":
        return None
    if not any(_WGS84.match(t.lstrip("+")) for t in tokens):
        return None
    if params.get("units", "m") != "m":
        return None
    try:
        number = int(params.get("zone", ""))
    except ValueError:
        return None
    if not 1 <= number <= 60:
        return None
    return Zone(number, "south" in params)


def to_lonlat(zone: Zone, easting: float, northing: float) -> tuple[float, float]:
    """Inverse UTM: (easting, northing) in metres to (lon, lat) in degrees."""
    x = easting - FALSE_EASTING
    y = northing - (FALSE_NORTHING_SOUTH if zone.south else 0.0)
    eta = x / (K0 * _A)
    xi = y / (K0 * _A)

    xi1 = xi
    eta1 = eta
    for j, b in enumerate(_BETA, start=1):
        xi1 -= b * math.sin(2 * j * xi) * math.cosh(2 * j * eta)
        eta1 -= b * math.cos(2 * j * xi) * math.sinh(2 * j * eta)

    sinh_eta1 = math.sinh(eta1)
    sin_xi1 = math.sin(xi1)
    cos_xi1 = math.cos(xi1)
    tau1 = sin_xi1 / math.sqrt(sinh_eta1**2 + cos_xi1**2)

    tau = tau1
    for _ in range(20):  # Newton's method; converges in 2-3 steps
        sigma = math.sinh(_E * math.atanh(_E * tau / math.sqrt(1 + tau**2)))
        tau_i = tau * math.sqrt(1 + sigma**2) - sigma * math.sqrt(1 + tau**2)
        delta = (
            (tau1 - tau_i)
            / math.sqrt(1 + tau_i**2)
            * (1 + (1 - _E**2) * tau**2)
            / ((1 - _E**2) * math.sqrt(1 + tau**2))
        )
        tau += delta
        if abs(delta) < 1e-14:
            break

    lat = math.degrees(math.atan(tau))
    lon = zone.central_meridian + math.degrees(math.atan2(sinh_eta1, cos_xi1))
    return lon, lat


def from_lonlat(zone: Zone, lon: float, lat: float) -> tuple[float, float]:
    """Forward UTM: (lon, lat) in degrees to (easting, northing) in metres."""
    phi = math.radians(lat)
    lam = math.radians(lon - zone.central_meridian)
    tau = math.tan(phi)
    sigma = math.sinh(_E * math.atanh(_E * tau / math.sqrt(1 + tau**2)))
    tau1 = tau * math.sqrt(1 + sigma**2) - sigma * math.sqrt(1 + tau**2)
    xi1 = math.atan2(tau1, math.cos(lam))
    eta1 = math.asinh(math.sin(lam) / math.sqrt(tau1**2 + math.cos(lam) ** 2))

    xi = xi1
    eta = eta1
    for j, a in enumerate(_ALPHA, start=1):
        xi += a * math.sin(2 * j * xi1) * math.cosh(2 * j * eta1)
        eta += a * math.cos(2 * j * xi1) * math.sinh(2 * j * eta1)

    easting = FALSE_EASTING + K0 * _A * eta
    northing = K0 * _A * xi + (FALSE_NORTHING_SOUTH if zone.south else 0.0)
    return easting, northing


def quarter_meridian() -> float:
    """Distance from the equator to a pole along a meridian, in metres (10,001,965.729 m on WGS84)."""
    return _A * math.pi / 2


def distance_m(lon1: float, lat1: float, lon2: float, lat2: float) -> float:
    """Great-circle distance on a sphere of WGS84's mean radius; ample for errors of a metre or less."""
    r = 6371008.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(h)))
