"""Stage config and stack outputs (M4 design §9; R10.2).

The Region comes from infra/config/<stage>.json; the state machine and bucket from the deployed stacks'
outputs (CloudFormation describe-stacks). Nothing here is a literal Region, account or ARN.
"""

import json
import os
from dataclasses import dataclass
from pathlib import Path

ROOT_ENV = "SUMO_SIM_ROOT"


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class Stage:
    name: str
    region: str


@dataclass(frozen=True)
class Targets:
    state_machine_arn: str
    bucket: str


def repo_root(start: Path | None = None) -> Path:
    """$SUMO_SIM_ROOT, or the nearest folder above the working directory that holds infra/config/."""
    if os.environ.get(ROOT_ENV):
        return Path(os.environ[ROOT_ENV])
    here = (start or Path.cwd()).resolve()
    for folder in (here, *here.parents):
        if (folder / "infra" / "config").is_dir():
            return folder
    raise ConfigError(f"no infra/config/ above {here}; run sim inside the repository or set {ROOT_ENV}")


def load_stage(stage: str, root: Path | None = None) -> Stage:
    path = (root or repo_root()) / "infra" / "config" / f"{stage}.json"
    if not path.is_file():
        raise ConfigError(f"config/{stage}.json not found at {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    region = data.get("region")
    if not isinstance(region, str) or not region:
        raise ConfigError(f"config/{stage}.json has no region")
    return Stage(name=stage, region=region)


def stack_outputs(cloudformation, stack_name: str) -> dict[str, str]:
    stacks = cloudformation.describe_stacks(StackName=stack_name)["Stacks"]
    return {o["OutputKey"]: o["OutputValue"] for o in stacks[0].get("Outputs", [])}


def targets(cloudformation, stage: str) -> Targets:
    workflow = stack_outputs(cloudformation, f"sumo-sim-{stage}-workflow")
    data = stack_outputs(cloudformation, f"sumo-sim-{stage}-data")
    try:
        return Targets(state_machine_arn=workflow["StudyRunnerArn"], bucket=data["BucketName"])
    except KeyError as exc:
        raise ConfigError(f"stack output {exc.args[0]} not found: is the {stage} stage deployed?") from exc
