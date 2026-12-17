"""Tests for config parsing and maze output."""

from pathlib import Path

import pytest

import a_maze_ing


def test_read_config(tmp_path: Path) -> None:
    """Read config values and ignore comments."""
    config_path = tmp_path / "config.txt"
    config_path.write_text(
        "# comment\n"
        "WIDTH=5\n"
        "HEIGHT=6\n"
        "ENTRY=0,0\n"
        "EXIT=4,5\n"
        "OUTPUT_FILE=maze.txt\n"
        "PERFECT=True\n"
        "SEED=42\n",
        encoding="utf-8",
    )

    config = a_maze_ing.read_config(str(config_path))

    assert config["WIDTH"] == "5"
    assert config["HEIGHT"] == "6"
    assert config["ENTRY"] == "0,0"
    assert config["PERFECT"] == "True"
    assert config["SEED"] == "42"


def test_main_rejects_out_of_bounds_entry(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Report an error when ENTRY is outside the configured maze."""
    config_path = tmp_path / "config.txt"
    config_path.write_text(
        "WIDTH=2\n"
        "HEIGHT=2\n"
        "ENTRY=2,0\n"
        "EXIT=1,1\n"
        "OUTPUT_FILE=maze.txt\n"
        "PERFECT=False\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(
        a_maze_ing.sys,
        "argv",
        ["a_maze_ing.py", str(config_path)],
    )

    assert a_maze_ing.main() == 1
    assert "ENTRY is outside the maze bounds" in capsys.readouterr().err


def test_write_maze(tmp_path: Path) -> None:
    """Write hex rows and the entry, exit, and solution lines."""
    output_path = tmp_path / "maze.txt"

    a_maze_ing.write_maze(
        str(output_path),
        [[15, 14], [11, 10]],
        (0, 0),
        (1, 1),
        "ES",
    )

    assert output_path.read_text(encoding="utf-8") == (
        "FE\n"
        "BA\n"
        "\n"
        "0,0\n"
        "1,1\n"
        "ES\n"
    )
