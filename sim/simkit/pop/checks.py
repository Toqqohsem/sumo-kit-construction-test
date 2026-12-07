"""Checks (M5a R5; design §11) and `checks.json`.

Each check says whether it is independent (it can catch a real problem) or by construction (exact unless the code is
wrong). Three always can fail the build: `match_cells`, `match_totals` and `forbidden_columns`; `style_association`
can too once `bias_fail_threshold` is set (OQ-13). Everything else is report only (`passed` null).
"""

import bisect
import math
import statistics
from decimal import Decimal

CELLS = 36  # 2 sexes x 18 age bands per district
NOT_COVERED = ["sector x occupation", "income x household size", "income x labour status",
               "vehicle ownership x income", "car x motorcycle ownership", "labour status x age within 15-64"]


def _num(v):
    """A JSON number: an int when whole, else a float."""
    if isinstance(v, Decimal):
        return int(v) if v == v.to_integral_value() else float(v)
    return v


def check(name: str, kind: str, passed, measured, threshold=None) -> dict:
    out = {"name": name, "kind": kind, "passed": passed, "measured": measured}
    if threshold is not None:
        out["threshold"] = threshold
    return out


def report(region: str, version: str, checks: list[dict]) -> dict:
    return {"region": region, "version": version, "all_passed": not any(c["passed"] is False for c in checks),
            "checks": checks}


def failed(rep: dict) -> list[str]:
    return [c["name"] for c in rep["checks"] if c["passed"] is False]


# ---------------------------------------------------------------- checks that can fail (R5.1, R5.4)


def rounding_bound(fraction: Decimal, n: int = CELLS) -> Decimal:
    """f x 50 x (n + 1) + n/2: DOSM rounds the n cells and the total to 100 people each, and each scaled cell is
    rounded again (design §11)."""
    return fraction * 50 * (n + 1) + Decimal(n) / 2


def match_cells(per_district: dict[str, tuple[dict, dict]], tolerance: int) -> dict:
    """Every generated cell against round(f x 1000 x v)."""
    cells, off = 0, []
    for d in sorted(per_district):
        generated, expected = per_district[d]
        for cell in sorted(expected):
            cells += 1
            if abs(generated.get(cell, 0) - expected[cell]) > tolerance:
                off.append({"district": d, "sex": cell[0], "age_band": cell[1], "generated": generated.get(cell, 0),
                            "expected": expected[cell]})
    return check("match_cells", "by construction", not off, {"cells": cells, "cells_off": len(off), "off": off[:50]},
                 {"cell": tolerance})


def match_totals(per_district: dict[str, tuple[int, Decimal]], fraction: Decimal) -> dict:
    """Each district total within the rounding bound of f x 1000 x T (independent: it tests DOSM's consistency too)."""
    bound = rounding_bound(fraction)
    measured, bad = {}, []
    for d in sorted(per_district):
        generated, total = per_district[d]
        published = total * 1000 * fraction
        measured[d] = {"generated": generated, "published": _num(published), "bound": _num(bound)}
        if abs(Decimal(generated) - published) > bound:
            bad.append(d)
    if bad:
        measured["failed_districts"] = bad
    return check("match_totals", "independent", not bad, measured, {"district_total": "rounding bound"})


def forbidden_columns(dropped: dict[str, list[str]], tables: dict[str, list[str]]) -> dict:
    from simkit.pop.sources import is_forbidden

    in_bundle = sorted(f"{t}.{c}" for t, cols in tables.items() for c in cols if is_forbidden(c))
    at_import = sorted({c for cols in dropped.values() for c in cols})
    return check("forbidden_columns", "independent", not in_bundle,
                 {"dropped_at_import": at_import, "in_bundle": in_bundle})


# ---------------------------------------------------------------- measures for the report-only checks (R5.2-R5.4)


def share_below_lognormal(threshold: float, median: float, sigma: float) -> float:
    """Phi(ln(threshold / median) / sigma): the fitted log-normal's share below a threshold."""
    return statistics.NormalDist().cdf(math.log(threshold / median) / sigma)


def share_below(values, threshold: float) -> float:
    return sum(1 for v in values if v < threshold) / len(values) if len(values) else 0.0


def cramers_v(table: list[list[int]]) -> float | None:
    """Bias-corrected Cramer's V (Bergsma 2013). None when the table has under two rows or columns with data."""
    rows = [r for r in table if sum(r)]
    cols = [j for j in range(len(table[0]) if table else 0) if sum(r[j] for r in rows)]
    rows = [[r[j] for j in cols] for r in rows]
    n = sum(sum(r) for r in rows)
    r, k = len(rows), len(cols)
    if r < 2 or k < 2 or n < 2:
        return None
    rs = [sum(x) for x in rows]
    cs = [sum(rows[i][j] for i in range(r)) for j in range(k)]
    chi2 = sum((rows[i][j] - rs[i] * cs[j] / n) ** 2 / (rs[i] * cs[j] / n) for i in range(r) for j in range(k))
    phi2 = max(0.0, chi2 / n - (k - 1) * (r - 1) / (n - 1))
    rc = r - (r - 1) ** 2 / (n - 1)
    kc = k - (k - 1) ** 2 / (n - 1)
    denom = min(kc - 1, rc - 1)
    return math.sqrt(phi2 / denom) if denom > 0 else None


def feasibility_diversity(published: dict, generated: dict) -> dict:
    """Person-weighted feasibility (generated persons in a combination the table allows) and diversity (published
    weight of the non-empty combinations the population contains)."""
    persons = sum(generated.values())
    feasible = sum(n for c, n in generated.items() if published.get(c, 0) > 0)
    weight = sum(float(w) for w in published.values() if w > 0)
    present = sum(float(w) for c, w in published.items() if w > 0 and generated.get(c, 0) > 0)
    missing = sorted(str(c) for c, w in published.items() if w > 0 and not generated.get(c, 0))
    return {"persons": persons, "feasibility": feasible / persons if persons else None,
            "diversity": present / weight if weight else None, "published_combinations_absent": missing[:50]}


def deciles(values: list[int]) -> list[float]:
    return statistics.quantiles(values, n=10) if len(values) >= 2 else []


def decile_of(v: float, cuts: list[float]) -> int:
    return bisect.bisect_right(cuts, v)


# ---------------------------------------------------------------- the report-only checks


def report_only(name: str, kind: str, measured) -> dict:
    return check(name, kind, None, measured)
