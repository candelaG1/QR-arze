# -*- mode: python ; coding: utf-8 -*-

# Este es un archivo de especificaciones de PyInstaller. 
# Le dice a PyInstaller cómo empaquetar tu aplicación.

import os
import glob

# --- RECOPILAR ARCHIVOS DE DATOS ---
# PyInstaller necesita saber qué archivos y carpetas adicionales incluir.
# Las rutas aquí son relativas al directorio de este archivo .spec.

datas = []

# 1. Incluir archivos principales
datas += [('about.txt', '.'), ('profiles.json', '.'), ('icono.png', '.')]

# 2. Incluir directorios completos
# Agregamos las carpetas 'dialogs', 'styles' y todas las de 'perfil-N'
dirs_to_include = ['dialogs', 'styles']
# Usamos glob para encontrar todas las carpetas que empiezan con 'perfil-'
for profile_dir in glob.glob('perfil-*'):
    if os.path.isdir(profile_dir):
        dirs_to_include.append(profile_dir)

for dirname in dirs_to_include:
    datas.append((dirname, dirname)) # (fuente, destino)

# 3. Incluir fuentes de qtawesome (muy importante para los iconos)
try:
    import qtawesome
    qta_font_path = os.path.join(os.path.dirname(qtawesome.__file__), 'fonts')
    datas.append((qta_font_path, 'qtawesome/fonts'))
except (ImportError, FileNotFoundError):
    print("Advertencia: No se pudo encontrar la carpeta de fuentes de qtawesome.")

# 4. Incluir datos de OpenCV (para el detector de QR)
try:
    import cv2
    cv2_data_path = os.path.join(os.path.dirname(cv2.__file__), 'data')
    datas.append((cv2_data_path, 'cv2/data'))
except (ImportError, FileNotFoundError):
    print("Advertencia: No se pudo encontrar la carpeta de datos de cv2.")


# --- CONFIGURACIÓN DE LA COMPILACIÓN ---

block_cipher = None

a = Analysis(
    ['launcher.py'],
    pathex=[],
    binaries=[
        ('perfil-1/libzbar-64.dll', '.'),
        ('perfil-1/libiconv.dll', '.'),
        ('perfil-2/libzbar-64.dll', '.'),
        ('perfil-2/libiconv.dll', '.'),
        ('perfil-3/libzbar-64.dll', '.'),
        ('perfil-3/libiconv.dll', '.'),
        ('perfil-4/libzbar-64.dll', '.'),
        ('perfil-4/libiconv.dll', '.')
    ],
    datas=datas,
    hiddenimports=[
        'PySide6.QtSvg',
        'PySide6.QtNetwork',
        'qtawesome',
        'reportlab',
        'reportlab.platypus',
        'reportlab.lib',
        'reportlab.lib.colors',
        'reportlab.lib.styles',
        'qrcode',
        'PIL',
        'cv2',
        'numpy',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Gestion Academica QR',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icono.png',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Gestion Academica QR',
)
