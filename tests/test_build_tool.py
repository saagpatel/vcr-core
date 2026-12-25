"""The build tool in uv.lock must be the one the build asks for."""

import tomllib
from pathlib import Path


def test_locked_build_tool_matches_the_build_system() -> None:
    project = tomllib.loads((Path(__file__).parents[1] / "pyproject.toml").read_text())
    assert project["dependency-groups"]["build"] == project["build-system"]["requires"]
