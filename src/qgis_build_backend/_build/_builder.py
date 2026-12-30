from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final, override

from hatchling.builders.config import BuilderConfig
from hatchling.builders.plugin.interface import BuilderInterface
from hatchling.plugin.manager import PluginManager
from typani import Err, Ok, Result, propagate

from qgis_build_backend._build._archive import write_zip
from qgis_build_backend._build._error import BuildError
from qgis_build_backend._build._generated_files import generate_files
from qgis_build_backend._build._options import Options, load_options
from qgis_build_backend._build._publish_check import find_publish_problems

if TYPE_CHECKING:
    from collections.abc import Callable

# These belong in the project root or are generated, so a copy in the source folder is never used
_RESERVED: Final[set[str]] = {"metadata.txt", "requirements.txt", "license", "readme.md"}


class QgisBuilder(BuilderInterface[BuilderConfig, PluginManager]):
    PLUGIN_NAME = "qgis-plugin-build"

    @override
    def get_version_api(self) -> dict[str, Callable[..., str]]:
        return {"standard": self._build_or_exit}

    @property
    @override
    def target_config(self) -> dict[str, Any]:
        """Hatchling collects the files, so its own options such as exclude work as well."""
        source = load_options(self.metadata.config).map(lambda options: [options.source.as_posix()]).unwrap_or([])
        return {"only-include": source, "sources": source, **super().target_config}

    def _build_or_exit(self, directory: str, **_build_data: object) -> str:
        result = self._build(Path(directory))
        if isinstance(result, Err):
            sys.exit(result.err.message)
        return str(result.unwrap())

    @propagate
    def _build(self, directory: Path) -> Result[Path, BuildError]:
        root, project, version = Path(self.root), self.metadata.core, self.metadata.version
        options = load_options(self.metadata.config).unwrap()
        generated = generate_files(root, project, version, options).unwrap()
        source = self._read_source(options, generated).unwrap()

        plugin_zip = directory / f"{project.raw_name}-{version}.zip"
        write_zip(plugin_zip, options.package_name or project.name.replace("-", "_"), source | generated)

        if problems := find_publish_problems(plugin_zip):
            lines = "".join(f"\n  - {problem}" for problem in problems)
            self.app.display_warning(f"WARNING: Not ready for the QGIS plugin repository:{lines}")
        return Ok(plugin_zip)

    def _read_source(self, options: Options, generated: dict[str, bytes]) -> Result[dict[str, bytes], BuildError]:
        if not (Path(self.root) / options.source).is_dir():
            return Err(BuildError(message=f"Source folder not found: {options.source}"))
        reserved = _RESERVED | {name.lower() for name in generated}
        files: dict[str, bytes] = {}
        for file in self.recurse_included_files():
            name = Path(file.distribution_path).as_posix()
            if name.lower() in reserved:
                self.app.display_warning(
                    f"WARNING: IGNORED {options.source.as_posix()}/{name}! "
                    "This file is generated or taken from the project root. Remove it from the source folder."
                )
            else:
                files[name] = Path(file.path).read_bytes()
        return Ok(files)
