WSC datapack (Pro Data Pack v78 nebo jiný ve stejné struktuře) patří sem celý obsah:
  clubs.csv, players.csv, stadiums.csv, competitions.csv, settings.csv
  složky adboards/, club_logos/, competition_logos/, trophy_images/

Jak to dostat do repozitáře:
  1) Otevři terminál v kořeni projektu testing2wsc
  2) Spusť:  python scripts/copy_wsc_datapack_into_repo.py
     (volitelně: --source "C:\cesta\k\pro_datapack_v78")

Hra datapack hledá v tomto pořadí (první platná složka vyhrává):
  - složka z proměnné prostředí WSC_DATAPACK_DIR (plná cesta)
  - data/wsc_datapack_v78/
  - data/pro_datapack_v78/
  - pro_datapack_v78/ (vedle kořene projektu)
  - %USERPROFILE%\Downloads\pro_datapack_v78\
  Vždy musí existovat clubs.csv i settings.csv.

Ve hře (soccer_game.py): pokud je tato složka vyplněná, menu načte všechny řádky
z clubs.csv; dlouhý seznam se posouvá kolečkem myši nebo PgUp/PgDn/Home/End.
Loga klubů se načítají až pro viditelné řádky (aby start hry byl rychlý).

Kompletní CSV (tisíce klubů / hráčů) máš v souborech; k datům přistupuješ z Pythonu
modulem game.wsc_datapack.
