from __future__ import annotations

from typing import TYPE_CHECKING
from zipfile import ZipFile

import pytest

from qgis_build_backend._build import _publish_check
from qgis_build_backend._build._publish_check import find_publish_problems

if TYPE_CHECKING:
    from pathlib import Path

    from tests._build.conftest import PluginProject


def test_complete_plugin_has_no_problems(plugin: PluginProject) -> None:
    assert find_publish_problems(plugin.build()) == []


def test_reports_missing_metadata(plugin: PluginProject) -> None:
    del plugin.project["authors"]
    del plugin.project["urls"]

    assert find_publish_problems(plugin.build()) == [
        "author is missing. Set authors in [project]",
        "email is missing. Set authors in [project]",
        "homepage is missing. Set Homepage in [project.urls]",
        "repository is missing. Set Repository in [project.urls]",
        "tracker is missing. Set Issues in [project.urls]",
    ]


def test_reports_invalid_plugin(plugin: PluginProject) -> None:
    plugin.write("src/__init__.py", "")
    plugin.write("src/icon.png", "")
    plugin.options.update({"package-name": "my-plugin", "icon": "src/icon.png"})
    plugin.pyproject["tool"]["hatch"] = {"build": {"exclude": ["icon.png"]}}

    assert find_publish_problems(plugin.build()) == [
        "The folder name 'my-plugin' is not a valid Python name",
        "__init__.py with classFactory is missing",
        "The icon 'icon.png' does not exist",
    ]


@pytest.mark.parametrize("name", ["module.pyc", "__pycache__/x", ".git/config"])
def test_reports_forbidden_files(plugin: PluginProject, name: str) -> None:
    plugin_zip = plugin.build()
    with ZipFile(plugin_zip, "a") as archive:
        archive.writestr(f"my_plugin/{name}", "")

    assert find_publish_problems(plugin_zip) == [f"my_plugin/{name} is not allowed"]


def test_reports_large_zip(plugin: PluginProject, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(_publish_check, "_MAX_SIZE", 0)

    assert find_publish_problems(plugin.build()) == ["The zip is larger than 0 MB"]


def test_reports_several_folders(tmp_path: Path) -> None:
    plugin_zip = tmp_path / "plugin.zip"
    with ZipFile(plugin_zip, "w") as archive:
        archive.writestr("one/file", "")
        archive.writestr("two/file", "")

    assert find_publish_problems(plugin_zip) == ["The zip must contain exactly one folder"]


def test_reports_unreadable_metadata(tmp_path: Path) -> None:
    plugin_zip = tmp_path / "plugin.zip"
    with ZipFile(plugin_zip, "w") as archive:
        archive.writestr("plugin/metadata.txt", "[general]\nabout=50% faster")

    [problem] = find_publish_problems(plugin_zip)

    assert problem.startswith("metadata.txt is missing or invalid:")
