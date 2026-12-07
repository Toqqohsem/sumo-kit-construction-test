"""Driving style and route familiarity (M5a R2.6, R2.8; R3.4; design §6 › Driving style).

A person's style is drawn from the cited shares alone: `draw(shares, rng)` receives no person attribute, so income,
job and age can never set it (AGENTS §8). Without shares (OQ-6) the column is null. Route familiarity stays null until
OQ-16 names a method.
"""

from simkit.pop import choose, cumulative
from simkit.pop.config import StyleShares
from simkit.rng import for_purpose


def draw(shares, rng) -> str:
    return choose(*cumulative(shares), rng)


def assign(code: str, n: int, shares: StyleShares | None, seed: int) -> list[str | None]:
    """One style per person, in person-id order, from `style:<code>`."""
    if shares is None:
        return [None] * n
    rng = for_purpose(seed, f"style:{code}")
    return [draw(shares.shares, rng) for _ in range(n)]


def route_familiarity(n: int) -> list[None]:
    """Null until OQ-16 names a method (R2.8)."""
    return [None] * n
