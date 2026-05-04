#!/usr/bin/env python3
"""
Zkopíruje celý WSC datapack (např. rozbalený Pro Data Pack) do repozitáře:
    <repo>/data/wsc_datapack_v78/

Spuštění z kořene projektu:
    python scripts/copy_wsc_datapack_into_repo.py
    python scripts/copy_wsc_datapack_into_repo.py --source "D:\\stahovani\\pro_datapack_v78"
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        type=Path,
        default=Path.home() / "Downloads" / "pro_datapack_v78",
        help="Složka se soubory datapacku (CSV + obrázky).",
    )
    parser.add_argument(
        "--dest-name",
        default="wsc_datapack_v78",
        help="Podsložka v data/ (výchozí: wsc_datapack_v78).",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[1]
    dest = repo_root / "data" / args.dest_name
    src: Path = args.source.expanduser()

    if not src.is_dir():
        print(f"CHYBA: zdrojová složka neexistuje: {src}", file=sys.stderr)
        return 1
    if not (src / "settings.csv").is_file() and not (src / "clubs.csv").is_file():
        print(
            f"CHYBA: ve zdroji chybí aspoň settings.csv nebo clubs.csv: {src}",
            file=sys.stderr,
        )
        return 1

    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dest, dirs_exist_ok=True)
    print(f"OK: zkopírováno do {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
