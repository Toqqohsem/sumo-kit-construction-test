"""The Lambda images carry simkit's models without pyarrow and SUMO (M4 OQ-1 (a), design §5).

`simkit.study`, `simkit.summary` and `simkit.ids` must import in a process where pyarrow and sumolib
cannot be imported, as in the expand and summary Lambda images.
"""

import subprocess
import sys
import textwrap

BLOCKER = textwrap.dedent(
    """
    import importlib.abc
    import sys

    BLOCKED = {"pyarrow", "sumolib", "traci", "libsumo"}

    class Block(importlib.abc.MetaPathFinder):
        def find_spec(self, name, path=None, target=None):
            if name.split(".")[0] in BLOCKED:
                raise ImportError(f"{name} is blocked: the Lambda images do not have it")
            return None

    sys.meta_path.insert(0, Block())
    """
)


def run_blocked(code: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-c", BLOCKER + code], capture_output=True, text=True, timeout=60)


def test_light_modules_import_without_pyarrow_or_sumolib():
    result = run_blocked("import simkit.study, simkit.summary, simkit.ids, simkit.models, simkit.bundles, "
                         "simkit.scenario.models, simkit.scenario.library, simkit.scenario.schedule, "
                         "simkit.scenario.ban, simkit.scenario.transfer; print('ok')")
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "ok"


def test_the_blocker_really_blocks():
    result = run_blocked("import pyarrow")
    assert result.returncode != 0
    assert "blocked" in result.stderr
