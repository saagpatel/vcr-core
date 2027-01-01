"""Built wheel and source archive contents."""

import subprocess
import tarfile
import zipfile
from pathlib import Path

# Every package file a release ships. A new module has to be added here on purpose.
PACKAGE_FILES = {
    "vcr_core/__init__.py",
    "vcr_core/py.typed",
    "vcr_core/schema/vcr-v0.1.schema.json",
    "vcr_core/score.py",
    "vcr_core/vcr.py",
    "vcr_core/verify.py",
}


def test_built_artifacts_hold_the_package_files_and_exclude_venv(tmp_path: Path) -> None:
    root = Path(__file__).parents[1]
    subprocess.run(["uv", "build", "--out-dir", str(tmp_path)], cwd=root, check=True)

    wheels = list(tmp_path.glob("*.whl"))
    sdists = list(tmp_path.glob("*.tar.gz"))
    assert len(wheels) == 1
    assert len(sdists) == 1

    with zipfile.ZipFile(wheels[0]) as wheel:
        wheel_names = set(wheel.namelist())
    assert {name for name in wheel_names if ".dist-info/" not in name} == PACKAGE_FILES

    with tarfile.open(sdists[0], "r:gz") as sdist:
        sdist_names = {name.split("/", 1)[1] for name in sdist.getnames() if "/" in name}
    assert {name for name in sdist_names if name.startswith("vcr_core/")} == PACKAGE_FILES
    assert not any(".venv" in name.split("/") for name in sdist_names)
