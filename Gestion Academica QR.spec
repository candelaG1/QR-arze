# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_data_files

datas = []
datas += collect_data_files('reportlab')


a = Analysis(
    ['launcher.py'],
    pathex=[],
    binaries=[('venv\\Lib\\site-packages\\pyzbar\\libiconv.dll', 'pyzbar'), ('venv\\Lib\\site-packages\\pyzbar\\libzbar-64.dll', 'pyzbar')],
    datas=datas,
    hiddenimports=['qrcode', 'PySide6', 'PySide6.QtCore', 'PySide6.QtGui', 'PySide6.QtWidgets', 'PySide6.QtNetwork', 'qtawesome', 'cv2', 'numpy', 'reportlab.lib.pagesizes', 'reportlab.lib.styles', 'reportlab.lib.units', 'reportlab.platypus', 'reportlab.lib.colors', 'reportlab.lib'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='Gestion Academica QR',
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
    version='version.txt',
    icon=['icono.png'],
)
