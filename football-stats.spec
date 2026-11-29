# -*- mode: python ; coding: utf-8 -*-
import sys
from pathlib import Path

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=[
        (str(Path("resources") / "styles.qss"), "resources"),
        (str(Path("database") / "esquema.sql"), "database"),
    ],
    hiddenimports=[
        "pandas",
        "openpyxl",
        "matplotlib",
        "sqlite3",
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=[
        "tkinter",
    ],
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="FootballStatistics",
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="FootballStatistics",
)
