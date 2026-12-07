"""netconvert helpers that need no SUMO: exit reasons and the header strip (M3 design §4, §10)."""

import os

import pytest

from simkit.errors import InconsistentOutput
from simkit.net import convert


@pytest.mark.skipif(os.name == "nt", reason="POSIX wait statuses")
@pytest.mark.parametrize(
    ("status", "code", "words"),
    [
        (247 << 8, 247, "SIGKILL: usually out of memory"),  # the wheel's wrapper: 256 - 9
        (137 << 8, 137, "SIGKILL: usually out of memory"),  # a shell: 128 + 9
        (9, -9, "killed by SIGKILL"),  # the binary itself, killed
        (241 << 8, 241, "SIGTERM"),  # 256 - 15
        (1 << 8, 1, "exit 1"),
    ],
)
def test_exit_text_names_the_signal_however_it_is_reported(status, code, words):
    got_code, text = convert._exit_text(status)
    assert got_code == code and words in text


def test_strip_header_removes_only_the_leading_comment(tmp_path):
    src, dst = tmp_path / "raw.net.xml", tmp_path / "net.net.xml"
    src.write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n\n<!-- generated on 2026-12-07 by netconvert\n'
                    b'  <configuration/>\n-->\n\n<net version="1.20" lefthand="true">\n<!-- kept -->\n</net>\n')
    convert.strip_header(src, dst)
    assert dst.read_bytes() == (b'<?xml version="1.0" encoding="UTF-8"?>\n\n<net version="1.20" lefthand="true">\n'
                                b"<!-- kept -->\n</net>\n")
    convert.assert_lefthand(dst)


def test_a_network_without_lefthand_is_refused(tmp_path):
    p = tmp_path / "net.net.xml"
    p.write_bytes(b'<?xml version="1.0"?>\n<net version="1.20">\n</net>\n')
    with pytest.raises(InconsistentOutput, match="not a left-hand network"):
        convert.assert_lefthand(p)
