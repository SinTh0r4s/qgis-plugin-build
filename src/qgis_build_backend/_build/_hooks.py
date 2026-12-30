from __future__ import annotations

from hatchling.plugin import hookimpl

from qgis_build_backend._build._builder import QgisBuilder


@hookimpl
def hatch_register_builder() -> type[QgisBuilder]:
    return QgisBuilder
