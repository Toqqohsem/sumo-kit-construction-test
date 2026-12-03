"""Quality gate, report-only (design §10.2; R7; D1, D2).

A failed check marks the run invalid; the run still writes every table and its record and exits 0.
A check that cannot be evaluated is recorded as "not_evaluated", which never counts as passed.
"""

from simkit.models import GateCheck, GateResult, QualityGateConfig


def _ratio_check(name: str, numerator: int, denominator: int, threshold: float) -> GateCheck:
    if denominator == 0:
        return GateCheck(name=name, status="not_evaluated", threshold=threshold, reason="denominator is zero")
    value = numerator / denominator
    return GateCheck(name=name, status="failed" if value > threshold else "passed", value=round(value, 6),
                     threshold=threshold)


def evaluate(stats: dict, cfg: QualityGateConfig, cut_boundary: GateCheck | None) -> GateResult:
    inserted, waiting = stats["vehicles_inserted"], stats["vehicles_waiting"]
    checks = [
        GateCheck(name="inserted", status="failed" if inserted == 0 else "passed", value=float(inserted),
                  threshold=1.0, reason="no vehicle was inserted (D2)" if inserted == 0 else None),
        _ratio_check("teleport_share", stats["teleports_total"], inserted, cfg.max_teleport_share),  # OQ-7
        _ratio_check("backlog_share", waiting, inserted + waiting, cfg.max_backlog_share),  # D1
        GateCheck(name="collisions", status="failed" if stats["collisions"] > cfg.max_collisions else "passed",
                  value=float(stats["collisions"]), threshold=float(cfg.max_collisions)),
        cut_boundary or GateCheck(name="cut_boundary", status="not_evaluated",
                                  reason="no cut-boundary check installed (M4b)"),
    ]
    valid = not any(c.status == "failed" for c in checks)
    return GateResult(mode=cfg.mode, valid=valid, checks=checks)
