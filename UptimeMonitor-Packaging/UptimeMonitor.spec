# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for Uptime Monitoring (Windows one-file build).
# Build with:  pyinstaller UptimeMonitor.spec --noconfirm

from PyInstaller.utils.hooks import collect_submodules

hiddenimports = []
hiddenimports += collect_submodules('cryptography')
hiddenimports += ['bcrypt', 'flask_cors', 'flask_login', 'jinja2', 'click',
                  'werkzeug', 'sqlite3',
                  # System tray
                  'pystray', 'pystray._win32', 'PIL', 'PIL.Image', 'PIL.ImageDraw']

# Read-only assets shipped inside the bundle. 'app.py' is included as a data
# file too so the frozen app's dotenv/path logic matches dev layout.
datas = [
    ('frontend', 'frontend'),
    ('logo', 'logo'),
    ('monitors.json', '.'),
]

a = Analysis(
    ['run_app.py'],
    pathex=['.'],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'numpy', 'pandas'],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='UptimeMonitor',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,         # windowed: no console — runs in the system tray, logs to file
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,             # set to 'logo/app.ico' later if you make an icon
)
