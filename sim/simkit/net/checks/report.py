"""The checks' report, `checks.json` (M3 design §5; R4.1, R4.9).

`checks.json` holds only what the network and the check settings decide, so two builds of the same inputs
write the same bytes (R3.5). Timings and memory, which differ on every run, travel separately as
`host_metrics` and go to `build.json`.
"""

from dataclasses import asdict, dataclass, field

LIST_CAP = 50  # items kept in `offenders` and `listed` per check; `measured` counts are always complete


@dataclass
class CheckResult:
    name: str
    passed: bool
    threshold: dict = field(default_factory=dict)
    measured: dict = field(default_factory=dict)
    offenders: list[dict] = field(default_factory=list)  # what failed, capped
    listed: list[dict] = field(default_factory=list)  # counted, not failed, capped
    settings: dict = field(default_factory=dict)
    host_metrics: dict = field(default_factory=dict)  # not in checks.json

    def as_dict(self) -> dict:
        d = asdict(self)
        del d["host_metrics"]
        d["offenders"] = d["offenders"][:LIST_CAP]
        d["listed"] = d["listed"][:LIST_CAP]
        return d


def report(region: str, version: str, results: list[CheckResult]) -> dict:
    return {
        "region": region,
        "version": version,
        "all_passed": all(r.passed for r in results),
        "checks": [r.as_dict() for r in results],
    }


def host_metrics(results: list[CheckResult]) -> dict:
    return {r.name: r.host_metrics for r in results if r.host_metrics}
