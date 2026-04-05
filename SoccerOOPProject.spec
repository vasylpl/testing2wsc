# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['soccer_game.py'],
    pathex=[],
    binaries=[],
    datas=[('spain_real-madrid_256x256.football-logos.cc.png', '.'), ('spain_barcelona_256x256.football-logos.cc.png', '.'), ('england_manchester-city_256x256.football-logos.cc.png', '.'), ('england_arsenal_64x64.football-logos.cc.png', '.'), ('italy_inter_256x256.football-logos.cc.png', '.'), ('germany_bayern-munchen_256x256.football-logos.cc.png', '.'), ('germany_borussia-dortmund_256x256.football-logos.cc.png', '.'), ('france_paris-saint-germain_256x256.football-logos.cc.png', '.'), ('france_marseille_256x256.football-logos.cc.png', '.')],
    hiddenimports=[],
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
    name='SoccerOOPProject',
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
    icon=['assets\\game_icon.ico'],
)
