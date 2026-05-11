"""
WSC datapack: hledá složku s clubs.csv + settings.csv na několika typických místech
a načítá CSV. Cesta nemusí být jen data/wsc_datapack_v78/ — viz get_datapack_root().
"""
from __future__ import annotations

import csv
import os
import unicodedata
from pathlib import Path

# Výchozí podsložka po skriptu scripts/copy_wsc_datapack_into_repo.py
RELATIVE_DATAPACK_DIR = Path("data") / "wsc_datapack_v78"


def _is_valid_datapack_folder(folder: Path) -> bool:
    if not folder.is_dir():
        return False
    return (folder / "clubs.csv").is_file() and (folder / "settings.csv").is_file()


def _candidate_folders(project_root: Path) -> list[Path]:
    """Pořadí hledání — první platná výhra."""
    out: list[Path] = []
    env = os.environ.get("WSC_DATAPACK_DIR", "").strip()
    if env:
        out.append(Path(env).expanduser())
    out.extend(
        [
            project_root / RELATIVE_DATAPACK_DIR,
            project_root / "data" / "pro_datapack_v78",
            project_root / "pro_datapack_v78",
            Path.home() / "Downloads" / "pro_datapack_v78",
        ]
    )
    return out


def get_datapack_root(project_root: Path) -> Path | None:
    for folder in _candidate_folders(project_root):
        if _is_valid_datapack_folder(folder):
            return folder.resolve()
    return None


def is_datapack_installed(project_root: Path) -> bool:
    return get_datapack_root(project_root) is not None


def datapack_status_message(project_root: Path, team_count: int) -> str:
    root = get_datapack_root(project_root)
    if root:
        return f"WSC datapack: {team_count} klubu | {root}"
    return (
        "Bez datapacku (vychozich 9 tymu). Dej clubs.csv+settings.csv do "
        "data/wsc_datapack_v78 nebo spust copy skript / WSC_DATAPACK_DIR"
    )


def read_settings(project_root: Path) -> dict[str, str]:
    root = get_datapack_root(project_root)
    if root is None:
        return {}
    path = root / "settings.csv"
    out: dict[str, str] = {}
    if not path.is_file():
        return out
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "," not in line:
                continue
            key, _, rest = line.partition(",")
            out[key.strip()] = rest.strip()
    return out


def _read_id_name_rows(path: Path) -> list[tuple[int, str]]:
    if not path.is_file():
        return []
    rows: list[tuple[int, str]] = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for parts in csv.reader(f):
            if len(parts) < 2:
                continue
            try:
                i = int(parts[0].strip())
            except ValueError:
                continue
            name = ",".join(p.strip() for p in parts[1:]).strip()
            if name:
                rows.append((i, name))
    return rows


def load_clubs_ordered(project_root: Path) -> list[tuple[int, str]]:
    root = get_datapack_root(project_root)
    if root is None:
        return []
    return _read_id_name_rows(root / "clubs.csv")


def load_players(project_root: Path) -> dict[int, str]:
    root = get_datapack_root(project_root)
    if root is None:
        return {}
    return dict(_read_id_name_rows(root / "players.csv"))


def load_competitions(project_root: Path) -> dict[int, str]:
    root = get_datapack_root(project_root)
    if root is None:
        return {}
    return dict(_read_id_name_rows(root / "competitions.csv"))


def load_stadiums(project_root: Path) -> dict[int, str]:
    root = get_datapack_root(project_root)
    if root is None:
        return {}
    return dict(_read_id_name_rows(root / "stadiums.csv"))


def club_logo_file(project_root: Path, club_id: int) -> str:
    """Absolutní cesta k .webp — funguje i mimo kořen projektu (Downloads)."""
    root = get_datapack_root(project_root)
    if root is None:
        return str(project_root / RELATIVE_DATAPACK_DIR / "club_logos" / f"{club_id}.webp")
    return str((root / "club_logos" / f"{club_id}.webp").resolve())


def club_logo_relative_path(club_id: int) -> str:
    """Zpětná kompatibilita — jen když datapack leží v RELATIVE_DATAPACK_DIR uvnitř projektu."""
    return str(RELATIVE_DATAPACK_DIR / "club_logos" / f"{club_id}.webp")


def kit_colors_from_id(club_id: int) -> tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]:
    """Deterministické barvy dresu z ID (v datapacku nejsou)."""
    r = 40 + (club_id * 37) % 200
    g = 40 + (club_id * 17) % 200
    b = 40 + (club_id * 59) % 200
    primary = (r, g, b)
    secondary = (255 - r // 4, 255 - g // 4, 255 - b // 4)
    number = (255, 255, 255) if (r + g + b) < 400 else (20, 20, 20)
    return primary, secondary, number


def _candidate_roster_files(project_root: Path) -> list[Path]:
    out: list[Path] = []
    env = os.environ.get("WSC_PLAYERS_CSV", "").strip()
    if env:
        out.append(Path(env).expanduser())
    out.extend(
        [
            project_root / "data" / "wsc_players" / "male_players.csv",
            project_root / "male_players.csv",
            Path.home() / "Downloads" / "archive" / "male_players.csv",
            Path.home() / "Downloads" / "archive" / "players.csv",
        ]
    )
    return out


def find_roster_file(project_root: Path) -> Path | None:
    for p in _candidate_roster_files(project_root):
        if p.is_file():
            return p.resolve()
    return None


def _position_roles(position: str) -> set[str]:
    p = (position or "").strip().upper()
    if not p:
        return set()
    if p == "GK":
        return {"GK"}
    roles: set[str] = set()
    if p in {"CB", "LB", "RB", "LWB", "RWB", "LCB", "RCB"}:
        roles.add("DF")
    if p in {"CDM", "CM", "CAM", "LCM", "RCM", "LDM", "RDM", "LAM", "RAM"}:
        roles.add("MID")
    if p in {"LW", "RW", "LM", "RM", "LF", "RF", "LWB", "RWB"}:
        roles.add("WNG")
    if p in {"ST", "CF", "LF", "RF"}:
        roles.add("FW")
    return roles


def _normalize_name(value: str) -> str:
    value = (value or "").strip().lower()
    if not value:
        return ""
    value = unicodedata.normalize("NFKD", value)
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    keep = []
    for ch in value:
        if ch.isalnum() or ch.isspace():
            keep.append(ch)
        else:
            keep.append(" ")
    return " ".join("".join(keep).split())


def _canonical_club_name(value: str) -> str:
    norm = _normalize_name(value)
    if not norm:
        return ""
    token_map = {
        "munchen": "munich",
        "muenchen": "munich",
        "saint": "st",
    }
    stopwords = {
        "fc",
        "cf",
        "sc",
        "ac",
        "afc",
        "fk",
        "kf",
        "cfc",
        "club",
        "de",
        "ud",
        "cd",
        "ca",
    }
    tokens = []
    for token in norm.split():
        mapped = token_map.get(token, token)
        if mapped in stopwords:
            continue
        tokens.append(mapped)
    return " ".join(tokens)


def _club_name_keys(value: str) -> set[str]:
    keys: set[str] = set()
    n = _normalize_name(value)
    c = _canonical_club_name(value)
    if n:
        keys.add(n)
    if c:
        keys.add(c)
    # Common shorthand aliases.
    if c == "paris st germain":
        keys.add("psg")
    if c == "psg":
        keys.add("paris st germain")
    if c == "internazionale":
        keys.add("inter")
    if c == "inter":
        keys.add("internazionale")
    return keys


def _player_roles(player_positions: str, club_position: str) -> set[str]:
    roles = set()
    for token in (player_positions or "").split(","):
        roles.update(_position_roles(token))
    roles.update(_position_roles(club_position))
    if not roles:
        roles = {"MID"}
    return roles


def _role_score(target_role: str, club_position: str, roles: set[str], overall: int) -> int:
    score = overall
    cp = (club_position or "").strip().upper()
    if cp not in {"SUB", "RES", ""}:
        score += 100
    if target_role in roles:
        score += 25
    cp_roles = _position_roles(cp)
    if target_role in cp_roles:
        score += 20
    return score


def _pick_best_for_roles(
    candidates: list[dict], target_roles: list[str]
) -> list[dict]:
    picked: list[dict] = []
    used_ids: set[int] = set()
    for role in target_roles:
        best = None
        best_score = -10**9
        for p in candidates:
            pid = p["player_id"]
            if pid in used_ids:
                continue
            score = _role_score(role, p["club_position"], p["roles"], p["overall"])
            if score > best_score:
                best = p
                best_score = score
        if best is None:
            continue
        used_ids.add(best["player_id"])
        picked.append(best)
    return picked


def _lineup_11(candidates: list[dict]) -> list[dict]:
    # 4-3-3: GK, 4x DF, 3x MID, 2x WNG, 1x FW(ST)
    target_roles = ["GK", "DF", "DF", "DF", "DF", "MID", "MID", "MID", "WNG", "WNG", "FW"]
    picked = _pick_best_for_roles(candidates, target_roles)
    if len(picked) < 11:
        extras = [p for p in sorted(candidates, key=lambda x: x["overall"], reverse=True) if p not in picked]
        picked.extend(extras[: 11 - len(picked)])
    return picked[:11]


def _lineup_to_role_map(lineup: list[dict]) -> dict[str, dict[str, int | str]]:
    # Kompatibilita se starším 5v5 fallbackem.
    by_role: dict[str, dict[str, int | str]] = {}
    role_order = [("GK", "GK"), ("DF", "DF"), ("MID", "MID"), ("WNG", "WNG"), ("FW", "FW")]
    for target, key in role_order:
        match = next((p for p in lineup if target in p["roles"]), None)
        if match is None and lineup:
            match = lineup[0]
        if match is not None:
            by_role[key] = {"name": match["name"], "number": match["number"]}
    return by_role


def _payload_from_candidates(candidates: list[dict]) -> dict | None:
    if not candidates:
        return None
    sorted_squad = sorted(candidates, key=lambda x: x["overall"], reverse=True)
    lineup = _lineup_11(sorted_squad)
    if not lineup:
        return None
    lineup_ids = {p["player_id"] for p in lineup}
    bench = [p for p in sorted_squad if p["player_id"] not in lineup_ids][:12]
    return {
        "players": _lineup_to_role_map(lineup),
        "lineup_11": [
            {"name": p["name"], "number": p["number"], "overall": p["overall"], "roles": sorted(p["roles"])}
            for p in lineup
        ],
        "bench": [
            {"name": p["name"], "number": p["number"], "overall": p["overall"], "roles": sorted(p["roles"])}
            for p in bench
        ],
        "squad": [
            {"name": p["name"], "number": p["number"], "overall": p["overall"], "roles": sorted(p["roles"])}
            for p in sorted_squad
        ],
    }


def build_club_rosters(project_root: Path, clubs: list[tuple[int, str]]) -> dict[int, dict]:
    """
    Vrátí mapu:
      club_id -> {
        "players": {"GK": {...}, "DF": {...}, "MID": {...}, "WNG": {...}, "FW": {...}},
        "lineup_11": [ {"name","number","overall","roles"}, ... ],
        "bench": [ ... ],
        "squad": [ ... ]
      }
    Zdroj: male_players.csv (např. Downloads/archive/male_players.csv).
    """
    roster_file = find_roster_file(project_root)
    if roster_file is None:
        return {}

    target_ids = {club_id for club_id, _ in clubs}
    target_name_to_ids: dict[str, set[int]] = {}
    for club_id, club_name in clubs:
        for key in _club_name_keys(club_name):
            target_name_to_ids.setdefault(key, set()).add(club_id)

    clubs_by_id: dict[int, dict[int, dict]] = {}
    clubs_by_name: dict[str, dict[int, dict]] = {}
    with roster_file.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw_club_id = (row.get("club_team_id") or "").strip()
            if not raw_club_id:
                continue
            try:
                club_id = int(float(raw_club_id))
            except ValueError:
                continue

            club_name_raw = (row.get("club_name") or "").strip()
            row_keys = _club_name_keys(club_name_raw)
            id_match = club_id in target_ids
            matched_ids_from_name: set[int] = set()
            for key in row_keys:
                matched_ids_from_name.update(target_name_to_ids.get(key, set()))
            name_match = bool(matched_ids_from_name)
            if not (id_match or name_match):
                continue

            name = (row.get("long_name") or row.get("short_name") or "").strip()
            if not name:
                continue

            raw_num = (row.get("club_jersey_number") or "").strip()
            try:
                number = int(float(raw_num)) if raw_num else 0
            except ValueError:
                number = 0

            raw_overall = (row.get("overall") or "").strip()
            try:
                overall = int(float(raw_overall)) if raw_overall else 0
            except ValueError:
                overall = 0

            raw_pid = (row.get("player_id") or "").strip()
            try:
                player_id = int(float(raw_pid)) if raw_pid else hash((club_id, name))
            except ValueError:
                player_id = hash((club_id, name))

            club_position = (row.get("club_position") or "").strip()
            roles = _player_roles(row.get("player_positions", ""), club_position)

            entry = {
                "player_id": player_id,
                "name": name,
                "number": number if number > 0 else 99,
                "overall": overall,
                "club_position": club_position,
                "roles": roles,
            }
            if id_match:
                club_map_id = clubs_by_id.setdefault(club_id, {})
                existing = club_map_id.get(player_id)
                if existing is None or entry["overall"] > existing["overall"]:
                    club_map_id[player_id] = entry
            if name_match:
                for matched_id in matched_ids_from_name:
                    club_map_name = clubs_by_id.setdefault(matched_id, {})
                    existing = club_map_name.get(player_id)
                    if existing is None or entry["overall"] > existing["overall"]:
                        club_map_name[player_id] = entry
                for key in row_keys:
                    club_map_name = clubs_by_name.setdefault(key, {})
                    existing = club_map_name.get(player_id)
                    if existing is None or entry["overall"] > existing["overall"]:
                        club_map_name[player_id] = entry

    result: dict[int, dict] = {}
    for wsc_id, wsc_name in clubs:
        candidates = list(clubs_by_id.get(wsc_id, {}).values())
        if not candidates:
            for key in _club_name_keys(wsc_name):
                bucket = clubs_by_name.get(key, {})
                if len(bucket) > len(candidates):
                    candidates = list(bucket.values())
        payload = _payload_from_candidates(candidates)
        if payload is not None:
            result[wsc_id] = payload
    return result
