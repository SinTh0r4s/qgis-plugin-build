from __future__ import annotations

from pathlib import Path
from typing import Annotated, Any, ClassVar, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError
from typani import Err, Ok, Result

from qgis_build_backend._build._error import BuildError

type QgisVersion = Annotated[str, Field(pattern=r"^\d+\.\d+(\.\d+)?$")]


class Options(BaseModel):
    """The table [tool.qgis-build-backend] in pyproject.toml."""

    model_config: ClassVar[ConfigDict] = ConfigDict(
        alias_generator=lambda name: name.replace("_", "-"),  # primary_license <-> primary-license
        extra="forbid",
        frozen=True,
        use_attribute_docstrings=True,  # shown in error messages and in the README
    )

    source: Path
    """Folder with the plugin code. Its content becomes the plugin folder in the zip."""

    about: str
    """Long description of the plugin. The short one is description in [project]."""

    qgis_minimum_version: QgisVersion
    """Oldest supported QGIS version, such as "4.0"."""

    qgis_maximum_version: QgisVersion | None = None
    """Newest supported QGIS version, such as "4.99". If not set, QGIS assumes all versions with the same major version."""

    display_name: str | None = None
    """Plugin name shown in QGIS. If not set, the project name is used."""

    package_name: str | None = None
    """Name of the plugin folder. If not set, the project name with underscores is used. QGIS identifies the plugin by it, so don't change it after the first upload."""

    primary_license: Path | None = None
    """License file that is added to the zip as LICENSE, the only name the QGIS plugin repository accepts. Only needed if the project has several license files. The others are added to the folder licenses."""

    changelog: Path | None = None
    """Text file, such as "CHANGELOG.md". Its content is shown as changelog in QGIS."""

    icon: Path | None = None
    """Path of the plugin icon, starting at the project root, such as "icon.png". An icon outside the source folder is added to the top level of the plugin folder."""

    category: Literal["Raster", "Vector", "Database", "Mesh", "Web"] | None = None
    """QGIS menu the plugin belongs to: Raster, Vector, Database, Mesh or Web."""

    plugin_dependencies: list[str] = []
    """Other QGIS plugins that QGIS installs together with this one."""

    inject_qpip: bool = True
    """Adds the QGIS plugin qpip to plugin-dependencies if the project has Python dependencies. qpip installs them in QGIS. Set it to false if you provide them in another way."""

    experimental: bool = False
    """Marks this version as experimental. QGIS hides it unless the user allows experimental plugins."""

    deprecated: bool = False
    """Marks the whole plugin as deprecated, not only this version."""

    server: bool = False
    """The plugin has an interface for QGIS Server."""

    has_processing_provider: bool = False
    """The plugin adds algorithms to the QGIS processing toolbox."""

    @property
    def icon_in_plugin(self) -> str | None:
        """Path of the icon inside the plugin folder."""
        if self.icon is None:
            return None
        inside_source = self.icon.is_relative_to(self.source)
        return self.icon.relative_to(self.source).as_posix() if inside_source else self.icon.name


def load_options(pyproject: dict[str, Any]) -> Result[Options, BuildError]:
    try:
        return Ok(Options.model_validate(pyproject.get("tool", {}).get("qgis-build-backend", {})))
    except ValidationError as error:
        messages = {"extra_forbidden": "unknown option", "missing": "is required"}
        descriptions = {field.alias: field.description for field in Options.model_fields.values()}
        lines = ["Invalid [tool.qgis-build-backend] in pyproject.toml:"]
        for item in error.errors():
            option = ".".join(map(str, item["loc"]))
            lines.append(f"  {option}: {messages.get(item['type'], item['msg'])}")
            if description := descriptions.get(str(item["loc"][0])):
                lines.append(f"    {description}")
        return Err(BuildError(message="\n".join(lines)))
