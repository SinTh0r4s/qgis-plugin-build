from __future__ import annotations

import re
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from hatchling.metadata.core import CoreMetadata

    from qgis_build_backend._build._options import Options

# https://packaging.python.org/en/latest/specifications/well-known-project-urls/
_HOMEPAGE: Final[set[str]] = {"homepage"}
_REPOSITORY: Final[set[str]] = {"source", "repository", "sourcecode", "github"}
_TRACKER: Final[set[str]] = {"issues", "bugs", "issue", "bug", "tracker", "issuetracker", "bugtracker"}


def render_metadata_txt(project: CoreMetadata, version: str, options: Options, changelog: str | None) -> str:
    authors: list[dict[str, str]] = project.config.get("authors", [])
    fields = {
        "name": options.display_name or project.raw_name,
        "description": project.description,
        "about": options.about,
        "version": version,
        "qgisMinimumVersion": options.qgis_minimum_version,
        "qgisMaximumVersion": options.qgis_maximum_version,
        "author": ", ".join(author["name"] for author in authors if "name" in author),
        "email": next((author["email"] for author in authors if "email" in author), None),
        "homepage": _find_url(project.urls, _HOMEPAGE),
        "repository": _find_url(project.urls, _REPOSITORY),
        "tracker": _find_url(project.urls, _TRACKER),
        "tags": ", ".join(project.keywords),
        "category": options.category,
        "icon": options.icon_in_plugin,
        "experimental": str(options.experimental),
        "deprecated": str(options.deprecated),
        "server": str(options.server),
        "hasProcessingProvider": str(options.has_processing_provider),
        "plugin_dependencies": ", ".join(_plugin_dependencies(project, options)),
        "changelog": changelog,
    }
    return "[general]\n" + "".join(f"{name}={_escape(value)}\n" for name, value in fields.items() if value)


def _find_url(urls: dict[str, str], labels: set[str]) -> str | None:
    return next((url for label, url in urls.items() if re.sub(r"[\W_]", "", label).lower() in labels), None)


def _plugin_dependencies(project: CoreMetadata, options: Options) -> list[str]:
    has_qpip = any(re.match(r"qpip\b", plugin) for plugin in options.plugin_dependencies)
    if project.dependencies and options.inject_qpip and not has_qpip:
        return [*options.plugin_dependencies, "qpip"]
    return options.plugin_dependencies


def _escape(value: str) -> str:
    """QGIS reads the file with configparser, where % is special and lines starting with # or ; are comments."""
    return re.sub(r"\n[ \t]*[#;]*[ \t]*", "\n ", value.strip()).replace("%", "%%")
