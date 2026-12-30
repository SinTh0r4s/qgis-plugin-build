from __future__ import annotations

from typing import TYPE_CHECKING

from typani import Err, Ok, Result, propagate

from qgis_build_backend._build._error import BuildError
from qgis_build_backend._build._metadata_txt import render_metadata_txt
from qgis_build_backend._build._options import Options

if TYPE_CHECKING:
    from pathlib import Path

    from hatchling.metadata.core import CoreMetadata


@propagate
def generate_files(
    root: Path, project: CoreMetadata, version: str, options: Options
) -> Result[dict[str, bytes], BuildError]:
    """Everything in the zip that does not come from the source folder: path in the plugin folder -> content."""
    changelog = _read_changelog(root, options.changelog).unwrap()
    files = {"metadata.txt": render_metadata_txt(project, version, options, changelog).encode()}
    if project.dependencies:
        files["requirements.txt"] = "".join(f"{dependency}\n" for dependency in project.dependencies).encode()
    if project.readme_path:
        readme = root / project.readme_path
        files[readme.name] = readme.read_bytes()
    files |= _read_icon(root, options).unwrap()
    primary_license = _select_license(project.license_files, options.primary_license).unwrap()
    for file in project.license_files:
        files["LICENSE" if file == primary_license else f"licenses/{file}"] = (root / file).read_bytes()
    return Ok(files)


def _read_changelog(root: Path, changelog: Path | None) -> Result[str | None, BuildError]:
    if changelog is None:
        return Ok(None)
    file = root / changelog
    if not file.is_file():
        return Err(BuildError(message=f"Changelog not found: {file}"))
    return Ok(file.read_text(encoding="utf-8"))


def _read_icon(root: Path, options: Options) -> Result[dict[str, bytes], BuildError]:
    if options.icon is None:
        return Ok({})
    file = root / options.icon
    if not file.is_file():
        return Err(BuildError(message=f"Icon not found: {file}"))
    if file.is_relative_to(root / options.source):
        return Ok({})  # already collected with the source folder
    return Ok({file.name: file.read_bytes()})


def _select_license(files: list[str], primary: Path | None) -> Result[str | None, BuildError]:
    found = ", ".join(files) or "none"
    if primary is not None and primary.as_posix() not in files:
        return Err(BuildError(message=f"primary-license '{primary}' is not one of the license files. Found: {found}"))
    if primary is None and len(files) > 1:
        return Err(
            BuildError(
                message=f"Found several license files: {found}\n"
                "Set primary-license in [tool.qgis-build-backend], or narrow down license-files in [project].\n"
                f"  primary-license: {Options.model_fields['primary_license'].description}"
            )
        )
    return Ok(primary.as_posix() if primary else next(iter(files), None))
