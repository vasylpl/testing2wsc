import pygame

from .config import COLOR_PLAYER, PROJECT_ROOT


LOGOS_FILENAMES = {
    "Real Madrid": "spain_real-madrid_256x256.football-logos.cc.png",
    "Barcelona": "spain_barcelona_256x256.football-logos.cc.png",
    "Manchester City": "england_manchester-city_256x256.football-logos.cc.png",
    "Arsenal": "england_arsenal_64x64.football-logos.cc.png",
    "Inter Milan": "italy_inter_256x256.football-logos.cc.png",
    "Bayern Munich": "germany_bayern-munchen_256x256.football-logos.cc.png",
    "Borussia Dortmund": "germany_borussia-dortmund_256x256.football-logos.cc.png",
    "PSG": "france_paris-saint-germain_256x256.football-logos.cc.png",
    "Marseille": "france_marseille_256x256.football-logos.cc.png",
}


TEAM_PROFILES = {
    "Real Madrid": {
        "kit_primary": (242, 242, 242),
        "kit_secondary": (27, 47, 109),
        "number_color": (20, 20, 20),
        "players": {
            "GK": {"name": "Thibaut Courtois", "number": 1},
            "DF": {"name": "Antonio Rudiger", "number": 22},
            "MID": {"name": "Jude Bellingham", "number": 5},
            "WNG": {"name": "Rodrygo", "number": 11},
            "FW": {"name": "Vinicius Junior", "number": 7},
        },
    },
    "Barcelona": {
        "kit_primary": (139, 29, 61),
        "kit_secondary": (19, 68, 138),
        "number_color": (255, 255, 255),
        "players": {
            "GK": {"name": "Marc-Andre ter Stegen", "number": 1},
            "DF": {"name": "Ronald Araujo", "number": 4},
            "MID": {"name": "Pedri", "number": 8},
            "WNG": {"name": "Lamine Yamal", "number": 19},
            "FW": {"name": "Robert Lewandowski", "number": 9},
        },
    },
    "Manchester City": {
        "kit_primary": (122, 190, 236),
        "kit_secondary": (33, 60, 88),
        "number_color": (12, 31, 47),
        "players": {
            "GK": {"name": "Ederson", "number": 31},
            "DF": {"name": "Ruben Dias", "number": 3},
            "MID": {"name": "Kevin De Bruyne", "number": 17},
            "WNG": {"name": "Phil Foden", "number": 47},
            "FW": {"name": "Erling Haaland", "number": 9},
        },
    },
    "Arsenal": {
        "kit_primary": (201, 34, 54),
        "kit_secondary": (245, 245, 245),
        "number_color": (255, 255, 255),
        "players": {
            "GK": {"name": "David Raya", "number": 22},
            "DF": {"name": "William Saliba", "number": 2},
            "MID": {"name": "Martin Odegaard", "number": 8},
            "WNG": {"name": "Bukayo Saka", "number": 7},
            "FW": {"name": "Kai Havertz", "number": 29},
        },
    },
    "Inter Milan": {
        "kit_primary": (16, 28, 71),
        "kit_secondary": (51, 132, 235),
        "number_color": (255, 255, 255),
        "players": {
            "GK": {"name": "Yann Sommer", "number": 1},
            "DF": {"name": "Alessandro Bastoni", "number": 95},
            "MID": {"name": "Nicolo Barella", "number": 23},
            "WNG": {"name": "Marcus Thuram", "number": 9},
            "FW": {"name": "Lautaro Martinez", "number": 10},
        },
    },
    "Bayern Munich": {
        "kit_primary": (198, 27, 48),
        "kit_secondary": (255, 255, 255),
        "number_color": (255, 255, 255),
        "players": {
            "GK": {"name": "Manuel Neuer", "number": 1},
            "DF": {"name": "Dayot Upamecano", "number": 2},
            "MID": {"name": "Jamal Musiala", "number": 42},
            "WNG": {"name": "Michael Olise", "number": 17},
            "FW": {"name": "Harry Kane", "number": 9},
        },
    },
    "Borussia Dortmund": {
        "kit_primary": (239, 205, 0),
        "kit_secondary": (33, 33, 33),
        "number_color": (15, 15, 15),
        "players": {
            "GK": {"name": "Gregor Kobel", "number": 1},
            "DF": {"name": "Nico Schlotterbeck", "number": 4},
            "MID": {"name": "Julian Brandt", "number": 10},
            "WNG": {"name": "Karim Adeyemi", "number": 27},
            "FW": {"name": "Serhou Guirassy", "number": 9},
        },
    },
    "PSG": {
        "kit_primary": (20, 38, 94),
        "kit_secondary": (214, 33, 58),
        "number_color": (255, 255, 255),
        "players": {
            "GK": {"name": "Gianluigi Donnarumma", "number": 99},
            "DF": {"name": "Marquinhos", "number": 5},
            "MID": {"name": "Vitinha", "number": 17},
            "WNG": {"name": "Ousmane Dembele", "number": 10},
            "FW": {"name": "Goncalo Ramos", "number": 9},
        },
    },
    "Marseille": {
        "kit_primary": (164, 216, 243),
        "kit_secondary": (34, 71, 122),
        "number_color": (21, 40, 68),
        "players": {
            "GK": {"name": "Geronimo Rulli", "number": 1},
            "DF": {"name": "Leonardo Balerdi", "number": 5},
            "MID": {"name": "Amine Harit", "number": 11},
            "WNG": {"name": "Mason Greenwood", "number": 10},
            "FW": {"name": "Elye Wahi", "number": 9},
        },
    },
}

DEFAULT_PLAYERS = {
    "GK": {"name": "Goalkeeper", "number": 1},
    "DF": {"name": "Defender", "number": 4},
    "MID": {"name": "Midfielder", "number": 8},
    "WNG": {"name": "Winger", "number": 11},
    "FW": {"name": "Forward", "number": 9},
}


class AssetLoader:
    """Loads images for the game and creates a visible fallback if an asset is missing."""

    def __init__(self, project_root=PROJECT_ROOT):
        self.project_root = project_root

    def load_image(self, filename, size=None):
        try:
            img_path = self.project_root / filename
            img = pygame.image.load(str(img_path)).convert_alpha()
            if size:
                return pygame.transform.smoothscale(img, size)
            return img
        except Exception:
            return self._fallback_surface(size)

    def _fallback_surface(self, size=None):
        surf = pygame.Surface(size if size else (50, 50), pygame.SRCALPHA)
        center = (size[0] // 2, size[1] // 2) if size else (25, 25)
        radius = min(size[0], size[1]) // 2 - 2 if size else 20
        pygame.draw.circle(surf, (200, 0, 0), center, radius)
        return surf


class TeamRepository:
    """Builds team data objects used by the menu and match."""

    def __init__(self, asset_loader):
        self.asset_loader = asset_loader

    def build_all(self):
        teams = []
        for name, file_name in LOGOS_FILENAMES.items():
            teams.append(self._build_team(name, file_name))
        return teams

    def _build_team(self, name, file_name):
        profile = TEAM_PROFILES.get(name, {})
        players = self._build_players(profile)
        return {
            "name": name,
            "league": "ELITE LEAGUE",
            "logo_menu": self.asset_loader.load_image(file_name, (40, 40)),
            "logo_field": self.asset_loader.load_image(file_name, (25, 25)),
            "kit_primary": profile.get("kit_primary", COLOR_PLAYER),
            "kit_secondary": profile.get("kit_secondary", (255, 255, 255)),
            "number_color": profile.get("number_color", (255, 255, 255)),
            "players": players,
        }

    def _build_players(self, profile):
        players = {}
        for role in ("GK", "DF", "MID", "WNG", "FW"):
            source = profile.get("players", {}).get(role, DEFAULT_PLAYERS[role])
            players[role] = {"name": source["name"], "number": source["number"]}
        return players
