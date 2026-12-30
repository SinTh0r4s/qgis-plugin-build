from __future__ import annotations

import re
from configparser import ConfigParser
from configparser import Error as ConfigParserError
from typing import TYPE_CHECKING, Final
from zipfile import ZipFile

from typani import Err, Ok, Result

from qgis_build_backend._build._error import BuildError

if TYPE_CHECKING:
    from pathlib import Path

_MAX_SIZE: Final[int] = 25_000_000
_FORBIDDEN: Final[re.Pattern[str]] = re.compile(r"(^|/)(__MACOSX|__pycache__|\.git)/|\.pyc$")
# metadata.txt field -> where to set it in pyproject.toml
_REQUIRED_FIELDS: Final[dict[str, str]] = {
    "name": "name in [project]",
    "description": "description in [project]",
    "about": "about in [tool.qgis-build-backend]",
    "version": "version in [project]",
    "qgisMinimumVersion": "qgis-minimum-version in [tool.qgis-build-backend]",
    "author": "authors in [project]",
    "email": "authors in [project]",
    "homepage": "Homepage in [project.urls]",
    "repository": "Repository in [project.urls]",
    "tracker": "Issues in [project.urls]",
}


def find_publish_problems(plugin_zip: Path) -> list[str]:
    """Reasons why the QGIS plugin repository would reject this zip."""
    with ZipFile(plugin_zip) as archive:
        files = {name: archive.read(name) for name in archive.namelist()}
    folders = {name.partition("/")[0] for name in files}
    if len(folders) != 1:
        return ["The zip must contain exactly one folder"]
    folder = folders.pop()
    metadata = _read_metadata(files.get(f"{folder}/metadata.txt", b""))
    if isinstance(metadata, Err):
        return [metadata.err.message]
    fields = metadata.unwrap()
    icon = fields.get("icon")

    checks = {
        f"The zip is larger than {_MAX_SIZE // 1_000_000} MB": plugin_zip.stat().st_size > _MAX_SIZE,
        f"The folder name {folder!r} is not a valid Python name": not folder.isidentifier(),
        "LICENSE is missing. Add a license file to the project root": f"{folder}/LICENSE" not in files,
        "__init__.py with classFactory is missing": b"classFactory" not in files.get(f"{folder}/__init__.py", b""),
        f"The icon {icon!r} does not exist": icon is not None and f"{folder}/{icon}" not in files,
        **{
            f"{name} is missing. Set {origin}": not fields.get(name.lower())
            for name, origin in _REQUIRED_FIELDS.items()
        },
        **{f"{name} is not allowed": True for name in files if _FORBIDDEN.search(name)},
    }
    return [problem for problem, applies in checks.items() if applies]


def _read_metadata(content: bytes) -> Result[dict[str, str], BuildError]:
    parser = ConfigParser()
    try:
        parser.read_string(content.decode())
        return Ok(dict(parser["general"]))
    except (ConfigParserError, KeyError, UnicodeDecodeError) as error:
        return Err(BuildError(message=f"metadata.txt is missing or invalid: {error}"))
