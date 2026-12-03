import simkit
from simkit import cli


def test_version_is_set():
    assert simkit.__version__ == "0.1.0"


def test_cli_without_command_prints_help(capsys):
    assert cli.main([]) == 0
    assert "simkit" in capsys.readouterr().out
