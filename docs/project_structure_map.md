# Project Structure Map (OOP)

## Modulova mapa
- `soccer_game.py`
  - Launcher aplikace.
  - Importuje `main()` z `game.core`.

- `game/core.py`
  - Obsahuje domenove tridy hry, AI, menu, update loop a render logiku.

## Tridy a odpovednosti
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
- `Menu` -> vytvari `Match` s vybranym `level`, `skin`, `difficulty`.
- `Match` -> drzi kolekce `my_players`, `opp_players`, `ball`.
- `Player` (enemy) -> odkaz na enemy archetyp (potomek `EnemyTypeBase`).

## Textove UML schema
```
LevelBase
  |- ClassicLevel
  `- StormLevel

EnemyTypeBase
  |- SweeperKeeperType
  |- DestroyerType
  |- PlaymakerType
  |- SprinterType
  `- SniperType

Menu --> Match --> Ball
             |-> Player (my)
             `-> Player (enemy) --> EnemyTypeBase (polymorphic subtype)
```
