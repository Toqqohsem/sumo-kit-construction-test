"""M5b task 2: the packaged SUMO defaults equal what this image's SUMO reports (D4; design §3.2).

SUMO defaults shift silently between releases (AGENTS §11 rule 2). This test re-reads every value marked `read` and
fails on any difference; the `documented` ones (jm*, which SUMO cannot report when unset) are checked for presence.
"""

import pytest

from simkit.scenario import defaults

pytestmark = pytest.mark.golden


def test_m5b_defaults_packaged_file_equals_the_image():
    packaged = defaults.load()
    measured = defaults.read()
    assert packaged["sumo_version"] == measured["sumo_version"] == "1.28.0"
    assert sorted(packaged["classes"]) == sorted(defaults.CLASSES)
    for cls, values in measured["classes"].items():
        for param, value in values.items():
            assert packaged["read_by"][param].startswith("read:"), param
            assert packaged["classes"][cls][param] == value, (cls, param)
    for param, value in defaults.DOCUMENTED.items():
        assert packaged["read_by"][param].startswith("documented:")
        assert all(packaged["classes"][c][param] == value for c in defaults.CLASSES)


def test_m5b_defaults_regenerate_byte_identical(tmp_path):
    out = tmp_path / "d.yaml"
    assert defaults.main(["--out", str(out)]) == 0
    assert out.read_bytes() == defaults.DATA.read_bytes()
