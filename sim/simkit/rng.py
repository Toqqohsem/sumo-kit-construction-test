"""Seeded Python random generators, one per purpose (design §9; R3.2).

Every random draw in simkit, and in the modules that extend it, comes from
for_purpose(seed, purpose). random.Random seeded with a str hashes it with SHA-512,
so the sequence does not depend on PYTHONHASHSEED or the process. The module-level
random.* functions are never used (a unit test scans the source).
"""

import random


def for_purpose(seed: int, purpose: str) -> random.Random:
    """A generator for one purpose within one run, derived only from the run's seed."""
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise TypeError("seed must be an int")
    if not purpose:
        raise ValueError("purpose must be a non-empty string")
    return random.Random(f"{seed}:{purpose}")
