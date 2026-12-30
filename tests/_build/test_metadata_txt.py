from __future__ import annotations

from configparser import ConfigParser
from typing import TYPE_CHECKING

import pytest
from hatchling.metadata.core import ProjectMetadata
from hatchling.plugin.manager import PluginManager

from qgis_build_backend._build._metadata_txt import render_metadata_txt
from qgis_build_backend._build._options import load_options

if TYPE_CHECKING:
    from tests._build.conftest import PluginProject


def read_metadata(plugin: PluginProject, changelog: str | None = None) -> dict[str, str]:
    """Reads the metadata in the same way as QGIS."""
    project = ProjectMetadata(str(plugin.root), PluginManager(), plugin.pyproject).core
    parser = ConfigParser()
    parser.optionxform = str  # pyright: ignore[reportAttributeAccessIssue]  # keeps upper case letters
    parser.read_string(render_metadata_txt(project, "1.2", load_options(plugin.pyproject).unwrap(), changelog))
    return dict(parser["general"])


def test_maps_all_fields(plugin: PluginProject) -> None:
    plugin.options.update({"display-name": "My Plugin", "icon": "icon.png", "category": "Raster", "experimental": True})

    assert read_metadata(plugin, changelog="1.2: More trees") == {
        "name": "My Plugin",
        "description": "Counts trees",
        "about": "Counts all trees in a picture",
        "version": "1.2",
        "qgisMinimumVersion": "4.0",
        "author": "Jane Doe, John Doe",
        "email": "jane@example.com",
        "homepage": "https://example.com",
        "repository": "https://example.com/code",
        "tracker": "https://example.com/issues",
        "tags": "trees",
        "category": "Raster",
        "icon": "icon.png",
        "experimental": "True",
        "deprecated": "False",
        "server": "False",
        "hasProcessingProvider": "False",
        "plugin_dependencies": "qpip",
        "changelog": "1.2: More trees",
    }


def test_leaves_out_missing_fields(plugin: PluginProject) -> None:
    del plugin.project["authors"]
    del plugin.project["urls"]

    assert not {"author", "email", "homepage", "repository", "tracker"} & read_metadata(plugin).keys()


def test_keeps_special_characters(plugin: PluginProject) -> None:
    changelog = "Changes\n\n## 1.2\n  - 50% faster\n; done"

    assert read_metadata(plugin, changelog)["changelog"] == "Changes\n\n1.2\n- 50% faster\ndone"


@pytest.mark.parametrize(
    ("options", "expected"),
    [
        ({}, "qpip"),
        ({"plugin-dependencies": ["Other"]}, "Other, qpip"),
        ({"plugin-dependencies": ["qpip==1.0"]}, "qpip==1.0"),
        ({"inject-qpip": False}, None),
    ],
)
def test_injects_qpip(plugin: PluginProject, options: dict[str, object], expected: str | None) -> None:
    plugin.options.update(options)

    assert read_metadata(plugin).get("plugin_dependencies") == expected


def test_does_not_inject_qpip_without_dependencies(plugin: PluginProject) -> None:
    del plugin.project["dependencies"]

    assert "plugin_dependencies" not in read_metadata(plugin)
