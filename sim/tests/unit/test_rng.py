import ast
import os
import subprocess
import sys
from pathlib import Path

import pytest

from simkit import rng

SIMKIT_DIR = Path(__file__).resolve().parents[2] / "simkit"


def draws(seed, purpose, n=5):
    r = rng.for_purpose(seed, purpose)
    return [r.random() for _ in range(n)]


def test_same_inputs_same_sequence():
    assert draws(7, "deliveries") == draws(7, "deliveries")


def test_different_purposes_differ():
    assert draws(7, "deliveries") != draws(7, "personas")


def test_different_seeds_differ():
    assert draws(7, "deliveries") != draws(8, "deliveries")


@pytest.mark.parametrize("bad", ["", None])
def test_purpose_required(bad):
    with pytest.raises((ValueError, TypeError)):
        rng.for_purpose(1, bad)


def test_seed_must_be_int():
    with pytest.raises(TypeError):
        rng.for_purpose("1", "x")
    with pytest.raises(TypeError):
        rng.for_purpose(True, "x")


def test_stable_across_processes_and_hash_seeds():
    code = "from simkit import rng; r = rng.for_purpose(42, 'p'); print([r.random() for _ in range(3)])"
    outs = set()
    for hashseed in ("0", "1", "12345"):
        env = {**os.environ, "PYTHONHASHSEED": hashseed}
        res = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, check=True)
        outs.add(res.stdout.strip())
    assert len(outs) == 1


def test_no_module_level_random_calls():
    """No simkit module calls random.<function> on the global generator."""
    offenders = []
    for path in SIMKIT_DIR.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "random"
                and node.func.attr != "Random"
            ):
                offenders.append(f"{path.name}:{node.lineno} random.{node.func.attr}")
            if isinstance(node, ast.ImportFrom) and node.module == "random":
                names = [a.name for a in node.names if a.name != "Random"]
                if names:
                    offenders.append(f"{path.name}:{node.lineno} from random import {names}")
    assert offenders == []
