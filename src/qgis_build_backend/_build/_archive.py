from __future__ import annotations

import time
from typing import TYPE_CHECKING
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from hatchling.builders.utils import get_reproducible_timestamp, set_zip_info_mode

if TYPE_CHECKING:
    from pathlib import Path


def write_zip(target: Path, folder: str, files: dict[str, bytes]) -> None:
    """The same files always give the same zip: order, dates, permissions and operating system are fixed."""
    date_time = time.gmtime(get_reproducible_timestamp())[:6]
    with ZipFile(target, "w") as archive:
        for name, content in sorted(files.items()):
            info = ZipInfo(f"{folder}/{name}", date_time)
            info.compress_type = ZIP_DEFLATED
            info.create_system = 3  # Unix. Python would store the current system instead
            set_zip_info_mode(info)
            archive.writestr(info, content)
