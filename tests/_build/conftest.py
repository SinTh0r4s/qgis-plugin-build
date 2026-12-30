from __future__ import annotations

import tomllib
from typing import TYPE_CHECKING, Any

import pytest

from qgis_build_backend._build._builder import QgisBuilder

if TYPE_CHECKING:
    from pathlib import Path

PYPROJECT = """
[project]
name = "my-plugin"
version = "1.2"
description = "Counts trees"
readme = "README.md"
keywords = ["trees"]
authors = [{ name = "Jane Doe", email = "jane@example.com" }, { name = "John Doe" }]
dependencies = ["scipy>=1.0"]

[project.urls]
Homepage = "https://example.com"
Repository = "https://example.com/code"
"Bug Tracker" = "https://example.com/issues"

[tool.qgis-build-backend]
source = "src"
about = "Counts all trees in a picture"
qgis-minimum-version = "4.0"
"""


class PluginProject:
    """A plugin that is ready to be published. Each test changes what it needs."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.pyproject: dict[str, Any] = tomllib.loads(PYPROJECT)
        self.write("src/__init__.py", "def classFactory(iface): ...")
        self.write("README.md", "Read me")
        self.write("LICENSE", "MIT")

    @property
    def project(self) -> dict[str, Any]:
        return self.pyproject["project"]

    @property
    def options(self) -> dict[str, Any]:
        return self.pyproject["tool"]["qgis-build-backend"]

    def write(self, path: str, content: str) -> None:
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content, encoding="utf-8")

    def build(self) -> Path:
        [plugin_zip] = QgisBuilder(str(self.root), config=self.pyproject).build(directory=str(self.root / "dist"))
        return self.root / plugin_zip


@pytest.fixture
def plugin(tmp_path: Path) -> PluginProject:
    return PluginProject(tmp_path)
