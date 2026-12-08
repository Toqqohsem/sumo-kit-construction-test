"""Generated SUMO files equal the reviewed expected files byte for byte (task 10; R3.1, R4.1, R4.2).

To update the expected files after a deliberate change, run with SIMKIT_REGEN_EXPECTED=1 and
review the diff before committing.
"""

import os
from pathlib import Path

import pytest
from conftest import golden_variant, make_golden_store

from simkit import assemble, bundles, cli, config
from simkit.models import RunConfig
from simkit.store import LocalStore

EXPECTED = Path(__file__).resolve().parent / "expected"
REGEN = os.environ.get("SIMKIT_REGEN_EXPECTED") == "1"


def override_config(tmp_path: Path, **changes) -> config.LoadedConfig:
    data = config.load().config.model_dump(mode="json")
    for k, v in changes.items():
        if k == "ssm":
            data["ssm"].update(v)
        else:
            data[k] = v
    p = tmp_path / "override.yaml"
    p.write_text(RunConfig.model_validate(data).model_dump_json())
    return config.load(p)


def assemble_golden(tmp_path: Path, workdir: Path, loaded=None, **variant_changes) -> assemble.Assembled:
    v = golden_variant(**variant_changes)
    root = make_golden_store(tmp_path / f"store-{workdir.name}", [v])
    s = LocalStore(root)
    run = bundles.load_variant(s, v["study_id"], v["variant_id"])
    inputs = bundles.fetch(s, run, workdir)
    return assemble.assemble_session(inputs, loaded or config.load(), workdir)


def compare(case: str, workdir: Path, names: list[str]) -> None:
    for name in names:
        got = (workdir / name).read_bytes()
        expected = EXPECTED / case / name
        if REGEN:
            expected.parent.mkdir(parents=True, exist_ok=True)
            expected.write_bytes(got)
        assert got == expected.read_bytes().replace(b"\r\n", b"\n"), f"{case}/{name} differs from expected"


SESSION_FILES = ["run.sumocfg", "edgedata.add.xml", "gates.add.xml"]


def test_session_xml_matches_expected(tmp_path):
    a = assemble_golden(tmp_path, tmp_path / "w")
    compare("session-xml", a.workdir, SESSION_FILES)
    assert a.options["--seed"] == "1" and a.options["--begin"] == "79200" and a.options["--end"] == "80100"
    assert a.output_path == "xml" and not a.ssm_on
    assert set(a.outputs) == {"tripinfo", "edgedata", "gate_queue", "stats"}
    assert a.detector_gate == {"gate.east.a1": "east"}


def test_session_parquet_ssm_sublane_matches_expected(tmp_path):
    loaded = override_config(tmp_path, sumo_output_format="parquet", lateral_resolution_m=0.9,
                             ssm={"device_probability": 1.0, "thresholds": {"TTC": 3.0, "DRAC": 3.0, "PET": 2.0}})
    a = assemble_golden(tmp_path, tmp_path / "w", loaded)
    compare("session-parquet-ssm", a.workdir, SESSION_FILES)
    assert a.ssm_on and "conflicts" in a.outputs and a.outputs["tripinfo"].suffix == ".parquet"
    assert a.options["--output.column-header"] == "full"


def test_same_bytes_in_two_directories(tmp_path):
    a = assemble_golden(tmp_path, tmp_path / "one")
    b = assemble_golden(tmp_path, tmp_path / "deeper" / "two")
    for name in SESSION_FILES:
        assert (a.workdir / name).read_bytes() == (b.workdir / name).read_bytes()
    assert a.sumocfg_sha256 == b.sumocfg_sha256


def test_every_generated_file_declares_its_schema(tmp_path):
    a = assemble_golden(tmp_path, tmp_path / "w")
    for name in SESSION_FILES:
        assert b"xsi:noNamespaceSchemaLocation" in (a.workdir / name).read_bytes(), name


def test_seed_reaches_the_config(tmp_path):
    a = assemble_golden(tmp_path, tmp_path / "w", seed=99)
    assert '<seed value="99"/>' in a.sumocfg.read_text()


def test_world_config_matches_expected(tmp_path):
    golden = Path(__file__).resolve().parents[1] / "golden"
    cfg = config.load().config
    work = tmp_path / "world"
    path = assemble.assemble_world(golden / "net" / "net.net.xml.gz", golden / "worlds" / "w1" / "routes.rou.xml.gz",
                                   79200, 80100, 1, cfg, work)
    compare("world", work, ["world.sumocfg", "edgedata.add.xml"])
    text = path.read_text()
    for forbidden in ("laneAreaDetector", "lateral-resolution", "device.ssm"):
        assert forbidden not in text
    assert "laneAreaDetector" not in (work / "edgedata.add.xml").read_text()
    assert '<mesosim value="true"/>' in text and '<vehroute-output.exit-times value="true"/>' in text


@pytest.mark.parametrize(
    "changes,error,code,match",
    [
        # M5b: a feature whose libraries the study never uploaded (design §4, §13)
        ({"personas": "kl-mix-v0"}, "MissingInput", 3, "libraries/manifest.json not found"),
        ({"deliveries": [{"fleet": "f", "count": 1, "origin": "o", "gate": "east", "first_departure": "22:00",
                          "headway_min": 6}]}, "MissingInput", 3, "libraries/manifest.json not found"),
        # an enabled closure the site does not define: exit 2, which M4's redrive check relies on (R5.6)
        ({"closures": [{"id": "kerb", "enabled": True}]}, "InvalidInput", 2, "closure kerb is not defined"),
        ({"render": True}, "Unsupported", 2, "render"),
    ],
)
def test_unsupported_features_refused(tmp_path, changes, error, code, match):
    from simkit import errors

    with pytest.raises(getattr(errors, error), match=match) as exc:
        assemble_golden(tmp_path, tmp_path / "w", **changes)
    assert exc.value.exit_code == code


def test_disabled_closure_is_fine(tmp_path):
    a = assemble_golden(tmp_path, tmp_path / "w", closures=[{"id": "kerb", "enabled": False}])
    assert a.sumocfg.is_file()


def test_run_refuses_meso_with_exit_2(capsys):
    code = cli.main(["run", "--store", "file:///nowhere", "--study-id", "s", "--variant-id", "0" * 12,
                     "--model", "meso"])
    assert code == 2
    assert "M4b" in capsys.readouterr().err


def test_assemble_cli_writes_sumocfg(tmp_path, capsys):
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v])
    code = cli.main(["assemble", "--store", root.as_uri(), "--study-id", "golden", "--variant-id", v["variant_id"],
                     "--workdir", str(tmp_path / "w")])
    assert code == 0
    assert (tmp_path / "w" / "run.sumocfg").is_file()
