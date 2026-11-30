"""The release-please files (#266) agree with pyproject.toml."""

import json
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_manifest_version_matches_pyproject():
    # release-please changes both files in the release PR. A hand edit of one file only breaks the next release.
    manifest = json.loads((ROOT / ".release-please-manifest.json").read_text(encoding="utf-8"))
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert manifest == {".": pyproject["project"]["version"]}


def test_config_is_one_python_package_with_v_tags():
    config = json.loads((ROOT / "release-please-config.json").read_text(encoding="utf-8"))
    assert list(config["packages"]) == ["."]
    assert config["packages"]["."]["release-type"] == "python"
    assert config["include-component-in-tag"] is False  # tags are vX.Y.Z
