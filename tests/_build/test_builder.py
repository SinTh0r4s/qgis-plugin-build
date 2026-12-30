from __future__ import annotations

import os
from typing import TYPE_CHECKING
from zipfile import ZipFile

import pytest
from hatchling.plugin.manager import PluginManager

from qgis_build_backend._build import _hooks
from qgis_build_backend._build._builder import QgisBuilder
from qgis_build_backend._build._options import Options

if TYPE_CHECKING:
    from pathlib import Path

    from tests._build.conftest import PluginProject


def read_zip(plugin_zip: Path) -> dict[str, str]:
    with ZipFile(plugin_zip) as archive:
        return {name: archive.read(name).decode() for name in archive.namelist()}


def test_registers_the_target() -> None:
    plugins = PluginManager()
    plugins.manager.register(_hooks)

    assert plugins.builder.get("qgis-plugin-build") is QgisBuilder


def test_builds_complete_plugin(plugin: PluginProject, capsys: pytest.CaptureFixture[str]) -> None:
    plugin.write("src/gui/dialog.ui", "<ui/>")

    plugin_zip = plugin.build()

    assert plugin_zip.name == "my-plugin-1.2.zip"
    files = read_zip(plugin_zip)
    assert files.pop("my_plugin/metadata.txt").startswith("[general]\nname=my-plugin\n")
    assert files == {
        "my_plugin/__init__.py": "def classFactory(iface): ...",
        "my_plugin/gui/dialog.ui": "<ui/>",
        "my_plugin/LICENSE": "MIT",
        "my_plugin/README.md": "Read me",
        "my_plugin/requirements.txt": "scipy>=1.0\n",
    }
    assert not capsys.readouterr().err


def test_leaves_out_what_the_project_does_not_have(plugin: PluginProject) -> None:
    del plugin.project["dependencies"]
    del plugin.project["readme"]

    assert read_zip(plugin.build()).keys() == {
        "my_plugin/__init__.py",
        "my_plugin/LICENSE",
        "my_plugin/metadata.txt",
    }


def test_same_files_give_same_zip(plugin: PluginProject) -> None:
    first = plugin.build().read_bytes()
    os.utime(plugin.root / "src/__init__.py", (0, 0))

    assert plugin.build().read_bytes() == first


def test_hatchling_options_filter_the_source(plugin: PluginProject) -> None:
    plugin.write("src/Makefile", "")
    plugin.pyproject["tool"]["hatch"] = {"build": {"targets": {QgisBuilder.PLUGIN_NAME: {"exclude": ["Makefile"]}}}}

    assert "my_plugin/Makefile" not in read_zip(plugin.build())


def test_package_name_can_be_changed(plugin: PluginProject) -> None:
    plugin.options["package-name"] = "Trees"

    assert "Trees/__init__.py" in read_zip(plugin.build())


@pytest.mark.parametrize("name", ["metadata.txt", "requirements.txt", "README.md", "LICENSE"])
def test_reserved_files_in_source_are_ignored(
    plugin: PluginProject, name: str, capsys: pytest.CaptureFixture[str]
) -> None:
    plugin.write(f"src/{name}", "from source")

    assert read_zip(plugin.build())[f"my_plugin/{name}"] != "from source"
    assert f"IGNORED src/{name}!" in capsys.readouterr().err


def test_incomplete_plugin_is_built_with_warning(plugin: PluginProject, capsys: pytest.CaptureFixture[str]) -> None:
    (plugin.root / "LICENSE").unlink()

    assert plugin.build().exists()
    assert "Not ready for the QGIS plugin repository:\n  - LICENSE is missing" in capsys.readouterr().err


def test_missing_source_folder(plugin: PluginProject) -> None:
    plugin.options["source"] = "plugin"

    with pytest.raises(SystemExit, match="Source folder not found: plugin"):
        plugin.build()


def test_explains_invalid_options(plugin: PluginProject) -> None:
    del plugin.options["about"]
    plugin.options.update({"color": "red", "inject-qpip": "maybe"})

    with pytest.raises(SystemExit) as error:
        plugin.build()

    assert error.value.code == (
        "Invalid [tool.qgis-build-backend] in pyproject.toml:\n"
        "  about: is required\n"
        f"    {Options.model_fields['about'].description}\n"
        "  inject-qpip: Input should be a valid boolean, unable to interpret input\n"
        f"    {Options.model_fields['inject_qpip'].description}\n"
        "  color: unknown option"
    )


def test_every_option_is_documented() -> None:
    assert [name for name, field in Options.model_fields.items() if not field.description] == []


def test_changelog_file_ends_up_in_metadata(plugin: PluginProject) -> None:
    plugin.write("CHANGELOG.md", "1.2: More trees")
    plugin.options["changelog"] = "CHANGELOG.md"

    assert "changelog=1.2: More trees\n" in read_zip(plugin.build())["my_plugin/metadata.txt"]


def test_missing_changelog(plugin: PluginProject) -> None:
    plugin.options["changelog"] = "CHANGELOG.md"

    with pytest.raises(SystemExit, match="Changelog not found"):
        plugin.build()


@pytest.mark.parametrize(
    ("icon", "expected"),
    [("icon.png", "icon.png"), ("images/icon.png", "icon.png"), ("src/gui/icon.png", "gui/icon.png")],
)
def test_icon_path_starts_at_the_project_root(
    plugin: PluginProject, icon: str, expected: str, capsys: pytest.CaptureFixture[str]
) -> None:
    plugin.write(icon, "tree")
    plugin.options["icon"] = icon

    files = read_zip(plugin.build())

    assert [name for name, content in files.items() if content == "tree"] == [f"my_plugin/{expected}"]
    assert f"icon={expected}\n" in files["my_plugin/metadata.txt"]
    assert not capsys.readouterr().err


def test_icon_replaces_file_with_same_name_in_source(plugin: PluginProject, capsys: pytest.CaptureFixture[str]) -> None:
    plugin.write("images/icon.png", "from root")
    plugin.write("src/icon.png", "from source")
    plugin.options["icon"] = "images/icon.png"

    assert read_zip(plugin.build())["my_plugin/icon.png"] == "from root"
    assert "IGNORED src/icon.png!" in capsys.readouterr().err


def test_missing_icon(plugin: PluginProject) -> None:
    plugin.options["icon"] = "icon.png"

    with pytest.raises(SystemExit, match="Icon not found"):
        plugin.build()


def test_single_license_is_renamed(plugin: PluginProject) -> None:
    (plugin.root / "LICENSE").rename(plugin.root / "COPYING.txt")

    assert read_zip(plugin.build())["my_plugin/LICENSE"] == "MIT"


def test_several_licenses_need_a_primary_one(plugin: PluginProject) -> None:
    plugin.write("LICENSE-ICONS", "CC0")

    with pytest.raises(SystemExit, match="Found several license files: LICENSE, LICENSE-ICONS"):
        plugin.build()


def test_primary_license(plugin: PluginProject) -> None:
    plugin.write("LICENSE-ICONS", "CC0")
    plugin.options["primary-license"] = "LICENSE-ICONS"

    files = read_zip(plugin.build())

    assert files["my_plugin/LICENSE"] == "CC0"
    assert files["my_plugin/licenses/LICENSE"] == "MIT"


def test_unknown_primary_license(plugin: PluginProject) -> None:
    plugin.options["primary-license"] = "GPL"

    with pytest.raises(SystemExit, match="'GPL' is not one of the license files"):
        plugin.build()
