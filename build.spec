# -*- mode: python ; coding: utf-8 -*-

import os
import sys

block_cipher = None

src_dir = os.path.join(os.getcwd(), 'src')

a = Analysis(
    ['src\\main.py'],
    pathex=[src_dir],
    binaries=[],
    datas=[
        ('assets\\icon.ico', 'assets'),
    ],
    hiddenimports=[
        'splash',
        'setup_wizard',
        'gui',
        'customtkinter',
        'yt_dlp',
        'PIL',
        'requests',
        'urllib3',
        'brotli',
        'certifi',
        'mutagen',
        'pycryptodomex',
        'websockets',
        'yt_dlp_ejs',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter.test',
        'unittest',
        'pydoc',
        'test',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='PyDLP',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets\\icon.ico',
)
