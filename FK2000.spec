# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('app', 'app'),
        ('quizzes', 'quizzes'),
        ('docs', 'docs'),
        ('logo main.png', '.'),
        ('app_icon.ico', '.'),
        ('Roboto-Medium.ttf', '.'),
        ('Sparon-Demo.otf', '.'),
        ('sidebar logoo.png', '.'),
        ('sidebarsurat.png', '.'),
        ('sidebar.png', '.'),
        ('taze main.png', '.'),
        ('main logo.png', '.'),
        ('exe logo.png', '.'),
        ('exe_logo.ico', '.'),
        ('radargame', 'radargame'),
        ('fire_zone/radar_coverage_3d_ru.html', 'html_apps'),
        ('dolandyrysh_simulator.html', 'html_apps'),
        ('FARR/data/FAR.html', 'html_apps'),
    ],
    hiddenimports=['PIL', 'PIL._tkinter_finder', 'PIL.Image', 'PIL.ImageTk'],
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
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='FK2000_BilimMerkezi',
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
    icon='exe_logo.ico'
)
