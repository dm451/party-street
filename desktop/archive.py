"""Preserve Electron's macOS framework symlinks and Linux executable bits."""
import os
import sys
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

folder = Path(sys.argv[1])
with ZipFile(folder.with_suffix(".zip"), "w", ZIP_DEFLATED, compresslevel=3) as archive:
    for path in sorted(folder.rglob("*")):
        name = path.relative_to(folder.parent).as_posix()
        if path.is_symlink():
            link = ZipInfo(name)
            link.create_system = 3
            link.external_attr = path.lstat().st_mode << 16
            archive.writestr(link, os.readlink(path))
        elif path.is_file():
            archive.write(path, name)

with ZipFile(folder.with_suffix(".zip")) as archive:
    corrupt = archive.testzip()
    if corrupt:
        raise ValueError(f"Archive verification failed for {corrupt}")
    if not any(name.endswith("/app.asar") for name in archive.namelist()):
        raise ValueError("Game missing from desktop package")
