# Project Structure Map (OOP)

## Modulova mapa
- `soccer_game.py`
  - Launcher aplikace.
  - Importuje `main()` z `game.core`.

- `game/config.py`
  - Konstanty okna, FPS, rozmeru hriste, branky a zakladnich barev.

- `game/core.py`
  - Obsahuje tridu `GameApplication`.
  - Inicializuje Pygame, vytvari okno a prepina stav `MENU` / `MATCH`.

- `game/fonts.py`
  - Obsahuje `FontBook`, tedy centralni misto pro vsechny fonty.

- `game/options.py`
  - Obsahuje datove konfigurace skinu a obtiznosti.

- `game/resources.py`
  - Obsahuje `AssetLoader` a `TeamRepository`.
  - Nacita loga a sklada data tymu pro menu a zapas.

- `game/levels.py`
  - Obsahuje dedicnost levelu.

- `game/enemies.py`
  - Obsahuje dedicnost nepratelskych AI archetypu.

- `game/entities.py`
  - Obsahuje herni entity `Ball` a `Player`.

- `game/menu.py`
  - Obsahuje UI tridy menu.

- `game/match.py`
  - Obsahuje pravidla zapasu, AI orchestrace, skore, timer, pauzu a vykresleni zapasu.

## Tridy a odpovednosti
- `GameApplication`
  - Hlavni aplikacni objekt.
  - Vytvari okno, fonty, menu a zapas.
  - Deleguje udalosti do `Menu` nebo `Match`.

- `AssetLoader`
  - Objekt pro nacitani obrazku.
  - Pokud soubor chybi, vytvori nahradni obrazek, aby hra nespadla.

- `TeamRepository`
  - Objekt pro sestaveni dat vsech tymu.
  - Oddeluje data tymu od logiky menu a zapasu.

- `LevelBase`
  - Zakladni API pro levely.
  - Definuje fyziku, AI multiplikatory a hooky pro specialni efekty.

- `ClassicLevel(LevelBase)`
  - Vychozi level bez specialnich efektu.

- `StormLevel(LevelBase)`
  - Rozsiruje chovani levelu (vitr, zpomalena zona, tezsi chytani pro GK).

- `EnemyTypeBase`
  - Zakladni AI archetyp pro enemy hrace.
  - Definuje rozhodovaci metody `should_shoot()` a `dribble_target()`.

- `SweeperKeeperType(EnemyTypeBase)`
- `DestroyerType(EnemyTypeBase)`
- `PlaymakerType(EnemyTypeBase)`
- `SprinterType(EnemyTypeBase)`
- `SniperType(EnemyTypeBase)`
  - 5 specializovanych enemy archetypu s odlisnym rozhodovanim a parametry.

- `TeamCard`
  - UI karta tymu v menu.

- `Menu`
  - Stav vyberu tymu + herni nastaveni (level, skin, obtiznost).

- `Ball`
  - Stav a fyzika mice, odrazy, golove detekce.

- `Player`
  - Herni entita hrace (pozice, role, pohyb, vykresleni).

- `Match`
  - Orchestrace celeho zapasu:
    - spawn lineups,
    - AI update,
    - drzeni mice,
    - tackling,
    - goalkeeper reactions,
    - skore + timer,
    - pause/settings,
    - rendering.

## Kde probiha polymorfismus
1. Level polymorfismus
- `Match` vola API `self.level.apply_ball_effects(...)` a `self.level.movement_modifier(...)`.
- Chovani se meni podle konkretniho potomka (`ClassicLevel` vs `StormLevel`) bez zmeny volajiciho kodu.

2. Enemy AI polymorfismus
- Kazdy enemy hrac ma navazany objekt typu `EnemyTypeBase` potomka.
- `Match.enemy_carrier_ai()` vola `should_shoot()` a `dribble_target()` polymorfne podle typu enemy.

## Datove vazby
- `GameApplication` -> vytvari `Menu` a podle vyberu vytvari `Match`.
- `Menu` -> drzi vybrany `level`, `skin`, `difficulty` a indexy tymu.
- `Match` -> drzi kolekce `my_players`, `opp_players`, `ball`.
- `Player` (enemy) -> odkaz na enemy archetyp (potomek `EnemyTypeBase`).

## Textove UML schema
```
GameApplication
  |- AssetLoader
  |- TeamRepository
  |- Menu --> TeamCard
  `- Match --> Ball
          |-> Player (my)
          `-> Player (enemy) --> EnemyTypeBase (polymorphic subtype)

LevelBase
  |- ClassicLevel
  `- StormLevel

EnemyTypeBase
  |- SweeperKeeperType
  |- DestroyerType
  |- PlaymakerType
  |- SprinterType
  `- SniperType
```
