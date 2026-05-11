# Soccer OOP Project

Ctvrtletni projekt (kategorie Hra) v Python + Pygame.

## Splneni spolecnych pozadavku
- [x] README.md v repozitari.
- [x] OOP kod logicky rozdeleny do slozek (`game/`, `docs/`, `build/`, `tools/`, `assets/`).
- [x] Build do spustitelneho `.exe` souboru s vlastni ikonou.
- [x] Mapa struktury projektu s dedicnosti a polymorfismem (`docs/project_structure_map.md`).
- [x] Prubezny commit progres (viz historie gitu).

## Co projekt umi
- Vyber 2 tymu z menu.
- Vyber skinu hry (2 varianty).
- Vyber obtiznosti (3 varianty).
- Vyber levelu (2 komplexni levely).
- 5 typu nepratelske AI (enemy archetypes).
- Pauza v prubehu hry + nastaveni v pause menu.
- Skore, kickoff, casovac zapasu, rematch.

## Splneni pozadavku (kategorie Hra)
- [x] Minimalne 2 komplexnejsi levely.
- [x] Nejmene 5 druhu nepratel.
- [x] Vyber herniho skinu (2 varianty).
- [x] Herni menu s nastavenim a pauzou behem hry.
- [x] OOP implementace (tridy, odpovednosti, role-based polymorfismus).

## Struktura projektu
```
.
|-- soccer_game.py            # launcher
|-- game/
|   |-- __init__.py
|   |-- config.py             # konstanty okna, hriste a barev
|   |-- core.py               # pygame aplikace a hlavni stavovy loop
|   |-- enemies.py            # polymorfni enemy AI archetypy
|   |-- entities.py           # herni entity Ball a Player
|   |-- fonts.py              # trida FontBook pro sdilene fonty
|   |-- levels.py             # polymorfni levely
|   |-- match.py              # logika zapasu a herni pravidla
|   |-- menu.py               # menu a vyber tymu/nastaveni
|   |-- options.py            # skiny a obtiznosti
|   `-- resources.py          # AssetLoader a TeamRepository pro assety/data tymu
|-- docs/
|   `-- project_structure_map.md
|-- build/
|   `-- build_exe.ps1
|-- SoccerOOPProject.spec   # pyinstaller spec (vytvori se po buildu)
|-- tools/
|   `-- png_to_ico.py
|-- assets/
|   `-- game_icon.ico         # vygenerovana ikona
`-- *.png                     # loga klubu + pitch asset
```

## Ovladani
### Menu
- Klik mysi: vyber tymu.
- `SPACE`: start zapasu.
- `L`: prepnout level.
- `S`: prepnout skin.
- `D`: prepnout obtiznost.

### Zapas
- `LMB hold + release`: pass / shoot.
- `P` nebo `ESC`: pause / resume.
- `M` (v pause): zpet do menu.
- `R` (pause nebo end): restart zapasu.
- `A` (v pause): zap/vyp aim line.
- `H` (v pause): zap/vyp hint text.
- `N` (po vyhre levelu): odemknout dalsi level.

## Levely
1. `Classic Stadium`
- Standardni fyzika mice.
- Vyvazena AI.

2. `Storm Arena`
- Silnejsi AI tlak.
- Bocni vitr ovlivnuje volny mic.
- Zpomalena zona v prostredni casti hriste.

## 5 typu enemy AI
- `Sweeper Keeper` (GK)
- `Destroyer` (DEF)
- `Playmaker` (MID)
- `Sprinter` (WNG)
- `Sniper` (ST)

Kazdy typ ma odlisne rozhodovani (shoot/pass/dribble), tlak a rychlost.

## Jak popsat OOP u obhajoby
- `GameApplication` ridi aplikaci, inicializuje Pygame a prepina mezi menu a zapasem.
- `Menu` a `TeamCard` se staraji jen o vyber tymu, levelu, skinu a obtiznosti.
- `Match` je hlavni objekt zapasu. Drzi hrace, mic, skore, cas, pauzu a vola AI.
- `Ball` a `Player` jsou herni entity s vlastnim stavem a metodami pro pohyb/vykresleni.
- `AssetLoader` nacita obrazky a `TeamRepository` sklada tymova data pro menu a zapas.
- `LevelBase` ma spolecne API levelu. `ClassicLevel` a `StormLevel` meni fyziku a rychlost bez zmeny kodu v `Match`.
- `EnemyTypeBase` ma spolecne API enemy AI. Pet potomku meni rozhodovani pri strele, nahravce a driblingu.
- Polymorfismus je hlavne v metodach `apply_ball_effects()`, `movement_modifier()`, `should_shoot()` a `dribble_target()`.

## Spusteni projektu
```powershell
python soccer_game.py
```

## Build do .exe s vlastni ikonou
1. Vytvor ikonku (.ico) z PNG:
```powershell
python tools/png_to_ico.py france_paris-saint-germain_256x256.football-logos.cc.png assets/game_icon.ico
```

2. Nainstaluj zavislosti:
```powershell
pip install -r requirements.txt
```

3. Vytvor .exe:
```powershell
powershell -ExecutionPolicy Bypass -File build/build_exe.ps1
```

Skript automaticky pouzije .venv Python, pokud existuje.

Vysledny soubor bude ve slozce `dist/`.

## Poznamka k OOP mape
Podrobna mapa trid, odpovednosti a polymorfismu je v souboru:
- `docs/project_structure_map.md`

## Moje prace
- Navrh a implementace cele herni logiky v OOP stylu.
- Navrh AI archetypu pro role nepratelu a jejich polymorfni chovani.
- Implementace menu, nastaveni, pauzy, level mechanik a progression flow.
- Priprava build pipeline (PyInstaller) a vlastni ikony.
- Dokumentace a mapa architektury projektu.
