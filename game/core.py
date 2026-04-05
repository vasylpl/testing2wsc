import math
from pathlib import Path

import pygame


# --- INITIALIZATION ---
pygame.init()
WIDTH, HEIGHT = 600, 900
FPS = 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Soccer OOP Project")
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# --- FIELD ---
PITCH_MARGIN = 15
GOAL_WIDTH = 90
GOAL_LEFT = WIDTH // 2 - GOAL_WIDTH // 2
GOAL_RIGHT = WIDTH // 2 + GOAL_WIDTH // 2

# --- COLORS ---
COLOR_BG = (10, 15, 20)
COLOR_CARD = (30, 40, 50, 220)
COLOR_TEXT = (255, 255, 255)
COLOR_ACCENT = (255, 204, 0)
COLOR_PLAYER = (0, 150, 255)
COLOR_ENEMY = (255, 50, 50)

# --- FONTS ---
font_title = pygame.font.SysFont("Arial", 28, bold=True)
font_name = pygame.font.SysFont("Arial", 18, bold=True)
font_sub = pygame.font.SysFont("Arial", 14)
font_number = pygame.font.SysFont("Arial", 13, bold=True)
font_tag = pygame.font.SysFont("Arial", 12, bold=True)


class LevelBase:
    name = "Classic Stadium"
    description = "Standard football rules with clean pitch conditions."
    match_seconds = 120
    ball_friction = 0.97
    enemy_speed_mult = 1.0
    enemy_pass_cooldown = 44
    last_push_enemy_mult = 1.04
    keeper_catch_penalty = 0

    def apply_ball_effects(self, ball):
        return

    def movement_modifier(self, player):
        return 1.0


class ClassicLevel(LevelBase):
    pass


class StormLevel(LevelBase):
    name = "Storm Arena"
    description = "Wet midfield slows players, plus side wind bends loose balls."
    match_seconds = 110
    ball_friction = 0.955
    enemy_speed_mult = 1.08
    enemy_pass_cooldown = 34
    last_push_enemy_mult = 1.12
    keeper_catch_penalty = 2
    mud_zone_min = HEIGHT // 2 - 90
    mud_zone_max = HEIGHT // 2 + 90

    def apply_ball_effects(self, ball):
        wind = 0.028 if ball.y < HEIGHT // 2 else -0.028
        ball.vel_x += wind

    def movement_modifier(self, player):
        if player.role == "GK":
            return 1.0

        if self.mud_zone_min <= player.y <= self.mud_zone_max:
            if player.role == "WNG":
                return 0.9
            return 0.82

        return 1.0


LEVELS = [ClassicLevel(), StormLevel()]


class EnemyTypeBase:
    name = "Generic Enemy"
    speed_mult = 1.0
    pass_pressure = 72
    pass_hold_frames = 18
    shoot_y_line = HEIGHT - 190
    shoot_power = 21

    def should_shoot(self, match, carrier, lane_is_good):
        return carrier.y > self.shoot_y_line and lane_is_good and match.owner_hold_frames > 12

    def dribble_target(self, carrier):
        tx = WIDTH // 2 + carrier.lane * 65
        ty = min(HEIGHT - 80, carrier.y + 65)
        return tx, ty


class SweeperKeeperType(EnemyTypeBase):
    name = "Sweeper Keeper"
    speed_mult = 1.03
    pass_pressure = 88
    pass_hold_frames = 24
    shoot_y_line = HEIGHT - 120
    shoot_power = 18

    def dribble_target(self, carrier):
        tx = WIDTH // 2
        ty = min(HEIGHT - 180, carrier.y + 35)
        return tx, ty


class DestroyerType(EnemyTypeBase):
    name = "Destroyer"
    speed_mult = 1.12
    pass_pressure = 58
    pass_hold_frames = 22
    shoot_y_line = HEIGHT - 170


class PlaymakerType(EnemyTypeBase):
    name = "Playmaker"
    speed_mult = 1.05
    pass_pressure = 96
    pass_hold_frames = 10
    shoot_y_line = HEIGHT - 180


class SprinterType(EnemyTypeBase):
    name = "Sprinter"
    speed_mult = 1.18
    pass_pressure = 55
    pass_hold_frames = 20
    shoot_y_line = HEIGHT - 210

    def dribble_target(self, carrier):
        tx = WIDTH // 2 + carrier.lane * 140
        ty = min(HEIGHT - 80, carrier.y + 78)
        return tx, ty


class SniperType(EnemyTypeBase):
    name = "Sniper"
    speed_mult = 1.1
    pass_pressure = 66
    pass_hold_frames = 14
    shoot_y_line = HEIGHT - 235
    shoot_power = 23

    def should_shoot(self, match, carrier, lane_is_good):
        central_lane = abs(carrier.x - WIDTH // 2) < 120
        return carrier.y > self.shoot_y_line and (lane_is_good or central_lane) and match.owner_hold_frames > 9


ENEMY_TYPES_BY_ROLE = {
    "GK": SweeperKeeperType(),
    "DEF": DestroyerType(),
    "MID": PlaymakerType(),
    "WNG": SprinterType(),
    "ST": SniperType(),
}


SKINS = [
    {
        "name": "Classic Grass",
        "pitch": (34, 139, 34),
        "lines": (255, 255, 255),
        "goal": (200, 200, 200),
        "accent": (255, 204, 0),
        "text": (255, 255, 255),
    },
    {
        "name": "Neon Night",
        "pitch": (19, 57, 46),
        "lines": (120, 255, 232),
        "goal": (246, 126, 40),
        "accent": (255, 148, 63),
        "text": (240, 255, 247),
    },
]


DIFFICULTIES = [
    {
        "name": "Casual",
        "enemy_speed_mult": 0.9,
        "my_speed_mult": 1.06,
        "enemy_pass_adjust": 8,
        "my_shot_power_bonus": 3,
        "my_hold_bonus": -2,
    },
    {
        "name": "Balanced",
        "enemy_speed_mult": 1.0,
        "my_speed_mult": 1.0,
        "enemy_pass_adjust": 0,
        "my_shot_power_bonus": 0,
        "my_hold_bonus": 0,
    },
    {
        "name": "Legend",
        "enemy_speed_mult": 1.14,
        "my_speed_mult": 0.96,
        "enemy_pass_adjust": -8,
        "my_shot_power_bonus": -1,
        "my_hold_bonus": 3,
    },
]


# --- VISUALS LOADER ---
def safe_load(filename, size=None):
    try:
        img_path = PROJECT_ROOT / filename
        img = pygame.image.load(str(img_path)).convert_alpha()
        if size:
            return pygame.transform.smoothscale(img, size)
        return img
    except Exception:
        surf = pygame.Surface(size if size else (50, 50), pygame.SRCALPHA)
        center = (size[0] // 2, size[1] // 2) if size else (25, 25)
        radius = min(size[0], size[1]) // 2 - 2 if size else 20
        pygame.draw.circle(surf, (200, 0, 0), center, radius)
        return surf


logos_filenames = {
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


def build_teams_data():
    teams = []
    for name, file_name in logos_filenames.items():
        profile = TEAM_PROFILES.get(name, {})
        players = {}
        for role in ("GK", "DF", "MID", "WNG", "FW"):
            source = profile.get("players", {}).get(role, DEFAULT_PLAYERS[role])
            players[role] = {"name": source["name"], "number": source["number"]}

        teams.append(
            {
                "name": name,
                "league": "ELITE LEAGUE",
                "logo_menu": safe_load(file_name, (40, 40)),
                "logo_field": safe_load(file_name, (25, 25)),
                "kit_primary": profile.get("kit_primary", COLOR_PLAYER),
                "kit_secondary": profile.get("kit_secondary", (255, 255, 255)),
                "number_color": profile.get("number_color", (255, 255, 255)),
                "players": players,
            }
        )

    return teams


TEAMS_DATA = build_teams_data()


class TeamCard:
    def __init__(self, data, index):
        self.data = data
        self.index = index
        self.rect = pygame.Rect(100, 80 + index * 60, 400, 50)

    def draw(self, surface, is_selected, mode):
        bg = COLOR_PLAYER if is_selected and mode == "MY" else COLOR_ENEMY if is_selected else COLOR_CARD
        pygame.draw.rect(surface, bg, self.rect, border_radius=8)
        surface.blit(self.data["logo_menu"], (self.rect.x + 10, self.rect.y + 5))
        surface.blit(font_name.render(self.data["name"], True, COLOR_TEXT), (self.rect.x + 60, self.rect.y + 5))
        surface.blit(font_sub.render(self.data["league"], True, (170, 170, 170)), (self.rect.x + 60, self.rect.y + 25))

        strip_x = self.rect.right - 32
        pygame.draw.rect(surface, self.data["kit_secondary"], (strip_x, self.rect.y + 8, 14, 34), border_radius=3)
        pygame.draw.rect(surface, self.data["kit_primary"], (strip_x + 3, self.rect.y + 11, 8, 28), border_radius=2)


class Menu:
    def __init__(self):
        self.cards = [TeamCard(data, idx) for idx, data in enumerate(TEAMS_DATA)]
        self.my_idx = None
        self.opp_idx = None
        self.state = "SELECT YOUR TEAM"

        self.level_idx = 0
        self.skin_idx = 0
        self.difficulty_idx = 1

    def handle_click(self, pos):
        for card in self.cards:
            if card.rect.collidepoint(pos):
                if self.my_idx == card.index:
                    self.my_idx, self.opp_idx, self.state = None, None, "SELECT YOUR TEAM"
                elif self.opp_idx == card.index:
                    self.opp_idx, self.state = None, "SELECT OPPONENT"
                elif self.my_idx is None:
                    self.my_idx, self.state = card.index, "SELECT OPPONENT"
                elif self.opp_idx is None:
                    self.opp_idx, self.state = card.index, "READY?"

    def handle_key(self, key):
        if key == pygame.K_l:
            self.level_idx = (self.level_idx + 1) % len(LEVELS)
            return

        if key == pygame.K_s:
            self.skin_idx = (self.skin_idx + 1) % len(SKINS)
            return

        if key == pygame.K_d:
            self.difficulty_idx = (self.difficulty_idx + 1) % len(DIFFICULTIES)
            return

    def draw(self, surface):
        surface.fill(COLOR_BG)

        title_surf = font_title.render(self.state, True, COLOR_TEXT)
        surface.blit(title_surf, (WIDTH // 2 - title_surf.get_width() // 2, 25))

        for card in self.cards:
            mode = "MY" if card.index == self.my_idx else "OPP"
            card.draw(surface, card.index in (self.my_idx, self.opp_idx), mode)

        level = LEVELS[self.level_idx]
        skin = SKINS[self.skin_idx]
        difficulty = DIFFICULTIES[self.difficulty_idx]

        settings = [
            f"L - Level: {level.name}",
            f"S - Skin: {skin['name']}",
            f"D - Difficulty: {difficulty['name']}",
        ]
        for idx, line in enumerate(settings):
            info = font_sub.render(line, True, (215, 215, 215))
            surface.blit(info, (40, 670 + idx * 20))

        desc = font_sub.render(level.description, True, (180, 180, 180))
        surface.blit(desc, (40, 735))

        enemy_line = "Enemy types: Sweeper Keeper, Destroyer, Playmaker, Sprinter, Sniper"
        enemy_surface = font_sub.render(enemy_line, True, (188, 188, 188))
        surface.blit(enemy_surface, (WIDTH // 2 - enemy_surface.get_width() // 2, 760))

        if self.my_idx is not None and self.opp_idx is not None:
            txt = font_title.render("PRESS SPACE TO KICK OFF", True, COLOR_ACCENT)
            surface.blit(txt, (WIDTH // 2 - txt.get_width() // 2, 800))


class Ball:
    def __init__(self):
        self.radius = 6
        self.friction = 0.97
        self.reset()

    def reset(self):
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.owner = None

    def kick(self, tx, ty, max_power=20):
        if self.owner is not None:
            self.owner = None

        angle = math.atan2(ty - self.y, tx - self.x)
        power = min(math.hypot(tx - self.x, ty - self.y) / 7, max_power)
        self.vel_x = math.cos(angle) * power
        self.vel_y = math.sin(angle) * power

    def update(self):
        if self.owner is not None:
            self.x = self.owner.x
            self.y = self.owner.y - 12 if self.owner.is_my else self.owner.y + 12
            self.vel_x = 0.0
            self.vel_y = 0.0
            return None

        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_x *= self.friction
        self.vel_y *= self.friction

        if abs(self.vel_x) < 0.02:
            self.vel_x = 0.0
        if abs(self.vel_y) < 0.02:
            self.vel_y = 0.0

        if GOAL_LEFT <= self.x <= GOAL_RIGHT:
            if self.y < -self.radius:
                return "MY"
            if self.y > HEIGHT + self.radius:
                return "OPP"

        left_limit = PITCH_MARGIN + self.radius
        right_limit = WIDTH - PITCH_MARGIN - self.radius
        top_limit = PITCH_MARGIN + self.radius
        bottom_limit = HEIGHT - PITCH_MARGIN - self.radius

        if self.x < left_limit:
            self.x = left_limit
            self.vel_x *= -1
        elif self.x > right_limit:
            self.x = right_limit
            self.vel_x *= -1

        in_goal_x = GOAL_LEFT <= self.x <= GOAL_RIGHT
        if not in_goal_x:
            if self.y < top_limit:
                self.y = top_limit
                self.vel_y *= -1
            elif self.y > bottom_limit:
                self.y = bottom_limit
                self.vel_y *= -1

        return None

    def draw(self, surface):
        pygame.draw.circle(surface, (255, 255, 255), (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, (0, 0, 0), (int(self.x), int(self.y)), self.radius, 1)


class Player:
    def __init__(
        self,
        x,
        y,
        kit_primary,
        kit_secondary,
        number_color,
        is_my,
        role,
        lane,
        name,
        number,
        enemy_type=None,
    ):
        self.home_x = x
        self.home_y = y
        self.x = x
        self.y = y

        self.kit_primary = kit_primary
        self.kit_secondary = kit_secondary
        self.number_color = number_color

        self.is_my = is_my
        self.role = role
        self.lane = lane
        self.name = name
        self.number = number
        self.short_name = name.split(" ")[-1] if " " in name else name
        self.enemy_type = enemy_type

        role_speed = {
            "GK": 2.6,
            "DEF": 3.05,
            "MID": 3.35,
            "WNG": 3.75,
            "ST": 3.65,
        }
        self.speed = role_speed[role]

        self.tackle_block = 0
        self.duel_immunity = 0

    def reset(self):
        self.x = self.home_x
        self.y = self.home_y
        self.tackle_block = 0
        self.duel_immunity = 0

    def distance_to(self, tx, ty):
        return math.hypot(tx - self.x, ty - self.y)

    def move_towards(self, tx, ty, speed_mult=1.0):
        dx = tx - self.x
        dy = ty - self.y
        dist = math.hypot(dx, dy)

        if dist > 0.1:
            step = min(self.speed * speed_mult, dist)
            self.x += dx / dist * step
            self.y += dy / dist * step

        self.x = max(PITCH_MARGIN + 12, min(self.x, WIDTH - PITCH_MARGIN - 12))
        self.y = max(PITCH_MARGIN + 12, min(self.y, HEIGHT - PITCH_MARGIN - 12))

    def draw(self, surface):
        cx, cy = int(self.x), int(self.y)
        pygame.draw.circle(surface, self.kit_primary, (cx, cy), 14)

        ring = self.kit_secondary if self.role != "GK" else (255, 220, 130)
        pygame.draw.circle(surface, ring, (cx, cy), 14, 2)

        num_surface = font_number.render(str(self.number), True, self.number_color)
        surface.blit(num_surface, (cx - num_surface.get_width() // 2, cy - num_surface.get_height() // 2))

        label_surface = font_tag.render(self.short_name, True, COLOR_TEXT)
        label_rect = label_surface.get_rect(center=(cx, cy - 22))
        label_bg = pygame.Surface((label_rect.width + 6, label_rect.height + 2), pygame.SRCALPHA)
        label_bg.fill((0, 0, 0, 120))
        surface.blit(label_bg, (label_rect.x - 3, label_rect.y - 1))
        surface.blit(label_surface, label_rect)


class Match:
    def __init__(self, t1_idx, t2_idx, level_idx=0, skin_idx=0, difficulty_idx=1):
        self.t1 = TEAMS_DATA[t1_idx]
        self.t2 = TEAMS_DATA[t2_idx]

        self.level_idx = level_idx
        self.skin_idx = skin_idx
        self.difficulty_idx = difficulty_idx

        self.level = LEVELS[level_idx]
        self.skin = SKINS[skin_idx]
        self.difficulty = DIFFICULTIES[difficulty_idx]

        self.ball = Ball()
        self.ball.friction = self.level.ball_friction

        self.players, self.my_players, self.opp_players = self._create_lineups()
        self.enemy_type_names = [ENEMY_TYPES_BY_ROLE[role].name for role in ("GK", "DEF", "MID", "WNG", "ST")]

        self.score_my = 0
        self.score_opp = 0
        self.match_seconds = self.level.match_seconds
        self.time_left = float(self.match_seconds)
        self.finished = False
        self.finish_text = ""

        self.drag = False
        self.paused = False
        self.show_aim_line = True
        self.show_hint = True

        self.ai_cooldown = 0
        self.possession_lock = 0
        self.steal_cooldown = 0
        self.enemy_pass_cooldown = 0
        self.enemy_last_passer = None
        self.enemy_last_receiver = None
        self.last_owner = None
        self.owner_hold_frames = 0

        self.kickoff(my_team_starts=True)

    def _create_lineups(self):
        my_roster = self.t1["players"]
        opp_roster = self.t2["players"]

        my_layout = [
            ("GK", "GK", WIDTH // 2, HEIGHT - 88, 0),
            ("DEF", "DF", WIDTH // 2 - 120, HEIGHT - 255, -1),
            ("MID", "MID", WIDTH // 2 + 110, HEIGHT - 360, 1),
            ("WNG", "WNG", WIDTH // 2 - 165, HEIGHT - 455, -2),
            ("ST", "FW", WIDTH // 2, HEIGHT - 545, 0),
        ]
        opp_layout = [
            ("GK", "GK", WIDTH // 2, 88, 0),
            ("DEF", "DF", WIDTH // 2 + 120, 255, 1),
            ("MID", "MID", WIDTH // 2 - 110, 360, -1),
            ("WNG", "WNG", WIDTH // 2 + 165, 455, 2),
            ("ST", "FW", WIDTH // 2, 545, 0),
        ]

        my_players = []
        for role, roster_key, x, y, lane in my_layout:
            player_data = my_roster.get(roster_key, DEFAULT_PLAYERS[roster_key])
            my_players.append(
                Player(
                    x,
                    y,
                    self.t1["kit_primary"],
                    self.t1["kit_secondary"],
                    self.t1["number_color"],
                    True,
                    role,
                    lane,
                    player_data["name"],
                    player_data["number"],
                    enemy_type=None,
                )
            )

        opp_players = []
        for role, roster_key, x, y, lane in opp_layout:
            player_data = opp_roster.get(roster_key, DEFAULT_PLAYERS[roster_key])
            opp_players.append(
                Player(
                    x,
                    y,
                    self.t2["kit_primary"],
                    self.t2["kit_secondary"],
                    self.t2["number_color"],
                    False,
                    role,
                    lane,
                    player_data["name"],
                    player_data["number"],
                    enemy_type=ENEMY_TYPES_BY_ROLE[role],
                )
            )

        return my_players + opp_players, my_players, opp_players

    def _find_role(self, team, role):
        for player in team:
            if player.role == role:
                return player
        return team[0]

    def _nearest(self, team, tx, ty):
        return min(team, key=lambda p: p.distance_to(tx, ty))

    def _role_span(self, role):
        return {
            "GK": 45,
            "DEF": 125,
            "MID": 175,
            "WNG": 210,
            "ST": 220,
        }[role]

    def _goalkeeper_of(self, team):
        return self._find_role(team, "GK")

    def _clamp_player(self, player):
        player.x = max(PITCH_MARGIN + 12, min(player.x, WIDTH - PITCH_MARGIN - 12))
        player.y = max(PITCH_MARGIN + 12, min(player.y, HEIGHT - PITCH_MARGIN - 12))

    def movement_modifier(self, player):
        modifier = self.level.movement_modifier(player)

        if player.is_my:
            modifier *= self.difficulty["my_speed_mult"]
        else:
            modifier *= self.level.enemy_speed_mult
            modifier *= self.difficulty["enemy_speed_mult"]
            if player.enemy_type is not None:
                modifier *= player.enemy_type.speed_mult

        if self.time_left <= 30 and not player.is_my:
            modifier *= self.level.last_push_enemy_mult

        return modifier

    def resolve_player_overlaps(self):
        min_dist = 19.0
        for i, first in enumerate(self.players):
            for j in range(i + 1, len(self.players)):
                second = self.players[j]
                dx = second.x - first.x
                dy = second.y - first.y
                dist = math.hypot(dx, dy)

                if dist == 0:
                    nx = 1.0 if (i + j) % 2 == 0 else -1.0
                    ny = 0.0
                    dist = 0.001
                else:
                    nx = dx / dist
                    ny = dy / dist

                if dist < min_dist:
                    push = (min_dist - dist) * 0.5
                    first.x -= nx * push
                    first.y -= ny * push
                    second.x += nx * push
                    second.y += ny * push
                    self._clamp_player(first)
                    self._clamp_player(second)

    def handle_tackle_win(self, tackler, carrier):
        dx = tackler.x - carrier.x
        dy = tackler.y - carrier.y
        dist = math.hypot(dx, dy)
        if dist < 0.1:
            direction = -1.0 if carrier.is_my else 1.0
            dx, dy = 0.35, direction
            dist = math.hypot(dx, dy)

        nx = dx / dist
        ny = dy / dist

        tackler.x += nx * 14
        tackler.y += ny * 14
        carrier.x -= nx * 16
        carrier.y -= ny * 16
        self._clamp_player(tackler)
        self._clamp_player(carrier)

        self.give_ball_to(tackler, lock_frames=26)
        self.steal_cooldown = 28
        carrier.tackle_block = 36
        tackler.duel_immunity = 28

        if not tackler.is_my:
            self.enemy_pass_cooldown = max(self.enemy_pass_cooldown, 26)
        self.ai_cooldown = max(self.ai_cooldown, 12)

    def kickoff(self, my_team_starts):
        for player in self.players:
            player.reset()

        self.ball.reset()
        self.drag = False
        self.steal_cooldown = 0
        self.enemy_pass_cooldown = 0
        self.enemy_last_passer = None
        self.enemy_last_receiver = None
        self.last_owner = None
        self.owner_hold_frames = 0

        team = self.my_players if my_team_starts else self.opp_players
        striker = self._find_role(team, "ST")
        striker.x = WIDTH // 2
        striker.y = HEIGHT // 2 + 40 if striker.is_my else HEIGHT // 2 - 40
        self.give_ball_to(striker, lock_frames=70)

    def give_ball_to(self, player, lock_frames=8):
        self.ball.owner = player
        self.ball.vel_x = 0.0
        self.ball.vel_y = 0.0
        self.possession_lock = max(self.possession_lock, lock_frames)
        self.last_owner = player
        self.owner_hold_frames = 0

    def kick_ball(self, tx, ty, max_power=20):
        self.ball.kick(tx, ty, max_power=max_power)
        self.possession_lock = max(self.possession_lock, 8)

    def user_kick(self, tx, ty):
        max_power = max(15, 22 + self.difficulty["my_shot_power_bonus"])
        self.kick_ball(tx, ty, max_power=max_power)

    def toggle_pause(self):
        if not self.finished:
            self.paused = not self.paused

    def handle_pause_setting(self, key):
        if key == pygame.K_a:
            self.show_aim_line = not self.show_aim_line
        elif key == pygame.K_h:
            self.show_hint = not self.show_hint

    def can_unlock_next_level(self):
        return self.finished and self.score_my > self.score_opp and self.level_idx < len(LEVELS) - 1

    def select_chaser(self, team, team_has_ball):
        if team_has_ball:
            return None

        if self.ball.owner is not None:
            target_x, target_y = self.ball.owner.x, self.ball.owner.y
        else:
            target_x, target_y = self.ball.x, self.ball.y

        candidates = [p for p in team if p.role != "GK" and p.tackle_block <= 0]
        if not candidates:
            candidates = [p for p in team if p.role != "GK"]

        is_my_team = team[0].is_my
        in_danger_zone = target_y > HEIGHT - 220 if is_my_team else target_y < 220
        if in_danger_zone:
            danger_candidates = [p for p in team if p.tackle_block <= 0]
            candidates = danger_candidates if danger_candidates else team

        if not is_my_team:
            destroyers = [p for p in candidates if isinstance(p.enemy_type, DestroyerType)]
            if destroyers:
                destroyer = self._nearest(destroyers, target_x, target_y)
                if destroyer.distance_to(target_x, target_y) < 180:
                    return destroyer

        return self._nearest(candidates, target_x, target_y)

    def select_support_chaser(self, team, team_has_ball, primary_chaser):
        if team_has_ball or primary_chaser is None:
            return None

        if self.ball.owner is not None:
            target_x, target_y = self.ball.owner.x, self.ball.owner.y
        else:
            target_x, target_y = self.ball.x, self.ball.y

        is_my_team = team[0].is_my
        in_own_half = target_y > HEIGHT // 2 if is_my_team else target_y < HEIGHT // 2
        if not in_own_half:
            return None

        candidates = [
            p for p in team if p is not primary_chaser and p.role != "GK" and p.tackle_block <= 0
        ]
        if not candidates:
            return None

        return self._nearest(candidates, target_x, target_y)

    def best_pass_target(self, owner, teammates, opponents, avoid_player=None):
        direction = -1 if owner.is_my else 1
        candidates = [
            player
            for player in teammates
            if player is not owner and player is not avoid_player and (player.y - owner.y) * direction > -40
        ]
        if not candidates:
            return None

        best_player = None
        best_score = -10**9
        for player in candidates:
            advance = (owner.y - player.y) if owner.is_my else (player.y - owner.y)
            open_space = min(op.distance_to(player.x, player.y) for op in opponents)
            lane_bonus = 45 - abs(player.x - WIDTH // 2) * 0.2
            score = advance * 1.3 + open_space * 0.65 + lane_bonus

            if player.role == "WNG":
                score += 15

            if advance < 12:
                score -= 70
            if player is self.enemy_last_passer:
                score -= 140

            if score > best_score:
                best_score = score
                best_player = player

        if best_score < 55:
            return None

        return best_player

    def shape_target(self, player, team_has_ball, team_owner):
        attack_dir = -1 if player.is_my else 1
        ball_x, ball_y = self.ball.x, self.ball.y

        if player.role == "GK":
            tx = max(GOAL_LEFT + 12, min(ball_x, GOAL_RIGHT - 12))
            ty = player.home_y
            threatened = ball_y > HEIGHT - 250 if player.is_my else ball_y < 250
            if threatened and not team_has_ball:
                ty += -30 if player.is_my else 30
            return tx, ty

        if team_has_ball:
            if player.role == "DEF":
                tx = player.home_x + (ball_x - WIDTH // 2) * 0.2
                ty = player.home_y + attack_dir * 40
            elif player.role == "MID":
                anchor_x = team_owner.x if team_owner else ball_x
                anchor_y = team_owner.y if team_owner else ball_y
                tx = anchor_x + player.lane * 95
                ty = anchor_y - attack_dir * 70
            elif player.role == "WNG":
                anchor_x = team_owner.x if team_owner else ball_x
                anchor_y = team_owner.y if team_owner else ball_y
                tx = anchor_x + player.lane * 145
                ty = anchor_y + attack_dir * 90
            else:
                anchor_x = team_owner.x if team_owner else ball_x
                anchor_y = team_owner.y if team_owner else ball_y
                tx = anchor_x + player.lane * 110
                ty = anchor_y + attack_dir * 120
        else:
            if player.role == "DEF":
                in_own_half = ball_y > HEIGHT // 2 if player.is_my else ball_y < HEIGHT // 2
                factor = 0.55 if in_own_half else 0.25
                tx = player.home_x + (ball_x - player.home_x) * 0.35
                ty = player.home_y + (ball_y - player.home_y) * factor
            elif player.role == "MID":
                tx = player.home_x + (ball_x - player.home_x) * 0.45
                ty = player.home_y + (ball_y - player.home_y) * 0.4
            elif player.role == "WNG":
                tx = player.home_x + (ball_x - player.home_x) * 0.42
                ty = player.home_y + (ball_y - player.home_y) * 0.34
            else:
                tx = player.home_x + (ball_x - player.home_x) * 0.2
                ty = player.home_y + (ball_y - player.home_y) * 0.22

        span = self._role_span(player.role)
        tx = max(PITCH_MARGIN + 20, min(tx, WIDTH - PITCH_MARGIN - 20))
        ty = max(player.home_y - span, min(ty, player.home_y + span))
        return tx, ty

    def update_team(self, team, enemies, chaser, support_chaser, team_has_ball):
        team_owner = self.ball.owner if self.ball.owner in team else None

        for player in team:
            movement_bonus = self.movement_modifier(player)

            if player is team_owner:
                continue

            if player.tackle_block > 0:
                tx, ty = self.shape_target(player, team_has_ball, team_owner)
                player.move_towards(tx, ty, speed_mult=0.62 * movement_bonus)
                continue

            if chaser is not None and player is chaser:
                if self.ball.owner is not None and self.ball.owner in enemies:
                    target_x, target_y = self.ball.owner.x, self.ball.owner.y
                else:
                    target_x, target_y = self.ball.x, self.ball.y

                chase_speed = 1.08 if self.ball.owner is None else 1.02
                if self.ball.owner is not None:
                    dist = player.distance_to(target_x, target_y)
                    if dist < 70:
                        chase_speed = 0.96

                player.move_towards(target_x, target_y, speed_mult=chase_speed * movement_bonus)
                continue

            if support_chaser is not None and player is support_chaser:
                if self.ball.owner is not None and self.ball.owner in enemies:
                    anchor_x, anchor_y = self.ball.owner.x, self.ball.owner.y
                else:
                    anchor_x, anchor_y = self.ball.x, self.ball.y

                side_offset = 24 if player.x <= anchor_x else -24
                depth_offset = -12 if player.is_my else 12
                player.move_towards(
                    anchor_x + side_offset,
                    anchor_y + depth_offset,
                    speed_mult=1.1 * movement_bonus,
                )
                continue

            tx, ty = self.shape_target(player, team_has_ball, team_owner)
            speed = 0.9 if team_has_ball else 1.0
            if not team_has_ball:
                in_own_half = self.ball.y > HEIGHT // 2 if player.is_my else self.ball.y < HEIGHT // 2
                if in_own_half and player.role in ("DEF", "MID"):
                    speed = 1.18
            player.move_towards(tx, ty, speed_mult=speed * movement_bonus)

    def goalkeeper_actions(self):
        if self.ball.owner is not None:
            return

        speed = math.hypot(self.ball.vel_x, self.ball.vel_y)
        if speed < 0.35:
            return

        for keeper in (self._goalkeeper_of(self.my_players), self._goalkeeper_of(self.opp_players)):
            defending_bottom = keeper.is_my
            moving_toward_goal = self.ball.vel_y > 0 if defending_bottom else self.ball.vel_y < 0
            if not moving_toward_goal:
                continue

            in_box_y = self.ball.y > HEIGHT - 185 if defending_bottom else self.ball.y < 185
            in_box_x = abs(self.ball.x - WIDTH // 2) < 190
            if not (in_box_x and in_box_y):
                continue

            dist = keeper.distance_to(self.ball.x, self.ball.y)
            catch_radius = (18 if speed < 10.5 else 11) - self.level.keeper_catch_penalty
            parry_radius = (28 if speed < 13.5 else 22) - self.level.keeper_catch_penalty

            if dist <= max(8, catch_radius):
                self.give_ball_to(keeper, lock_frames=28)
                keeper.duel_immunity = max(keeper.duel_immunity, 36)
                keeper.tackle_block = 0
                return

            if dist <= max(12, parry_radius):
                away = 1 if defending_bottom else -1
                self.ball.vel_y = -self.ball.vel_y * 0.7
                self.ball.vel_x += (self.ball.x - keeper.x) * 0.09
                self.ball.x = keeper.x + (self.ball.x - keeper.x) * 1.05
                self.ball.y = keeper.y - away * 20
                self.possession_lock = max(self.possession_lock, 7)
                self.steal_cooldown = max(self.steal_cooldown, 10)
                return

    def enemy_carrier_ai(self, carrier):
        if self.ai_cooldown > 0:
            return

        enemy_type = carrier.enemy_type if carrier.enemy_type is not None else EnemyTypeBase()

        pressure = min(p.distance_to(carrier.x, carrier.y) for p in self.my_players if p.role != "GK")
        lane_is_good = GOAL_LEFT - 30 <= carrier.x <= GOAL_RIGHT + 30

        if enemy_type.should_shoot(self, carrier, lane_is_good):
            target_x = WIDTH // 2 + carrier.lane * 18
            self.kick_ball(target_x, HEIGHT + 60, max_power=enemy_type.shoot_power)
            self.ai_cooldown = 22
            return

        avoid_player = self.enemy_last_passer if carrier is self.enemy_last_receiver else None
        can_pass = (
            self.enemy_pass_cooldown <= 0
            and self.owner_hold_frames > enemy_type.pass_hold_frames
            and pressure < enemy_type.pass_pressure
        )
        if can_pass:
            pass_target = self.best_pass_target(
                carrier,
                self.opp_players,
                self.my_players,
                avoid_player=avoid_player,
            )
            if pass_target is not None:
                self.kick_ball(pass_target.x, pass_target.y, max_power=18)
                self.enemy_last_passer = carrier
                self.enemy_last_receiver = pass_target
                cooldown_base = self.level.enemy_pass_cooldown + self.difficulty["enemy_pass_adjust"]
                self.enemy_pass_cooldown = max(18, cooldown_base)
                self.ai_cooldown = 20
                return

        dribble_x, dribble_y = enemy_type.dribble_target(carrier)
        carrier.move_towards(dribble_x, dribble_y, speed_mult=0.9 * self.movement_modifier(carrier))
        self.ai_cooldown = 8

    def score_goal(self, side):
        if side == "MY":
            self.score_my += 1
            self.kickoff(my_team_starts=False)
        else:
            self.score_opp += 1
            self.kickoff(my_team_starts=True)
        self.ai_cooldown = 0

    def update(self):
        if self.finished or self.paused:
            return

        self.time_left = max(0.0, self.time_left - 1.0 / FPS)
        if self.time_left <= 0:
            self.finished = True
            self.ball.owner = None
            if self.score_my > self.score_opp:
                self.finish_text = f"{self.t1['name']} WIN!"
            elif self.score_opp > self.score_my:
                self.finish_text = f"{self.t2['name']} WIN!"
            else:
                self.finish_text = "DRAW!"
            return

        if self.ai_cooldown > 0:
            self.ai_cooldown -= 1
        if self.possession_lock > 0:
            self.possession_lock -= 1
        if self.steal_cooldown > 0:
            self.steal_cooldown -= 1
        if self.enemy_pass_cooldown > 0:
            self.enemy_pass_cooldown -= 1

        for player in self.players:
            if player.tackle_block > 0:
                player.tackle_block -= 1
            if player.duel_immunity > 0:
                player.duel_immunity -= 1

        self.goalkeeper_actions()

        if self.ball.owner is None:
            self.level.apply_ball_effects(self.ball)

        goal_side = self.ball.update()
        if goal_side:
            self.score_goal(goal_side)
            return

        self.goalkeeper_actions()

        owner = self.ball.owner
        if owner is None:
            self.last_owner = None
            self.owner_hold_frames = 0
        elif owner is self.last_owner:
            self.owner_hold_frames += 1
        else:
            self.last_owner = owner
            self.owner_hold_frames = 0

        my_has_ball = owner in self.my_players if owner else False
        opp_has_ball = owner in self.opp_players if owner else False

        my_chaser = self.select_chaser(self.my_players, my_has_ball)
        opp_chaser = self.select_chaser(self.opp_players, opp_has_ball)
        my_support = self.select_support_chaser(self.my_players, my_has_ball, my_chaser)
        opp_support = self.select_support_chaser(self.opp_players, opp_has_ball, opp_chaser)

        self.update_team(self.my_players, self.opp_players, my_chaser, my_support, my_has_ball)
        self.update_team(self.opp_players, self.my_players, opp_chaser, opp_support, opp_has_ball)

        owner = self.ball.owner
        if owner and owner.is_my and not self.drag:
            dribble_x = WIDTH // 2 + owner.lane * 52
            dribble_y = max(70, owner.y - 55)
            owner.move_towards(dribble_x, dribble_y, speed_mult=0.68 * self.movement_modifier(owner))
        elif owner and not owner.is_my:
            self.enemy_carrier_ai(owner)

        self.resolve_player_overlaps()

        if self.ball.owner is None and self.possession_lock <= 0:
            contenders = []
            for player in (my_chaser, opp_chaser):
                if player is None:
                    continue
                dist = player.distance_to(self.ball.x, self.ball.y)
                if dist < 14:
                    contenders.append((dist, player))
            if contenders:
                contenders.sort(key=lambda item: item[0])
                self.give_ball_to(contenders[0][1], lock_frames=16)

        if self.ball.owner and self.possession_lock <= 0 and self.steal_cooldown <= 0:
            carrier = self.ball.owner
            opponents = self.opp_players if carrier.is_my else self.my_players
            eligible_opponents = [player for player in opponents if player.tackle_block <= 0]
            if eligible_opponents:
                tackler = self._nearest(eligible_opponents, carrier.x, carrier.y)

                if carrier.is_my:
                    required_hold = 18 + self.difficulty["my_hold_bonus"]
                else:
                    required_hold = 14
                required_hold = max(8, required_hold)

                close_enough = tackler.distance_to(carrier.x, carrier.y) < 19
                same_lane = abs(tackler.x - carrier.x) < 38
                can_lose_ball = carrier.duel_immunity <= 0 and carrier.tackle_block <= 0

                if self.owner_hold_frames >= required_hold and close_enough and same_lane and can_lose_ball:
                    self.handle_tackle_win(tackler, carrier)

        if self.ball.owner:
            self.ball.x = self.ball.owner.x
            self.ball.y = self.ball.owner.y - 12 if self.ball.owner.is_my else self.ball.owner.y + 12

    def draw(self, surface):
        pitch_color = self.skin["pitch"]
        line_color = self.skin["lines"]
        goal_color = self.skin["goal"]
        text_color = self.skin["text"]
        accent_color = self.skin["accent"]

        surface.fill(pitch_color)
        pygame.draw.rect(surface, line_color, (15, 15, WIDTH - 30, HEIGHT - 30), 2)
        pygame.draw.line(surface, line_color, (15, HEIGHT // 2), (WIDTH - 15, HEIGHT // 2), 2)
        pygame.draw.circle(surface, line_color, (WIDTH // 2, HEIGHT // 2), 60, 2)
        pygame.draw.rect(surface, line_color, (WIDTH // 2 - 120, 15, 240, 120), 2)
        pygame.draw.rect(surface, line_color, (WIDTH // 2 - 120, HEIGHT - 135, 240, 120), 2)
        pygame.draw.rect(surface, goal_color, (WIDTH // 2 - 45, 0, 90, 15))
        pygame.draw.rect(surface, goal_color, (WIDTH // 2 - 45, HEIGHT - 15, 90, 15))

        for player in self.players:
            player.draw(surface)
        self.ball.draw(surface)

        if self.drag and self.ball.owner and self.ball.owner.is_my and self.show_aim_line:
            start = (int(self.ball.x), int(self.ball.y))
            pygame.draw.line(surface, accent_color, start, pygame.mouse.get_pos(), 2)

        score_txt = f"{self.t1['name']} {self.score_my} - {self.score_opp} {self.t2['name']}"
        score_surface = font_name.render(score_txt, True, text_color)
        surface.blit(score_surface, (WIDTH // 2 - score_surface.get_width() // 2, 24))

        sec = int(self.time_left)
        timer_surface = font_name.render(f"{sec // 60}:{sec % 60:02d}", True, accent_color)
        surface.blit(timer_surface, (WIDTH // 2 - timer_surface.get_width() // 2, 48))

        meta = f"Level: {self.level.name} | Skin: {self.skin['name']} | Difficulty: {self.difficulty['name']}"
        meta_surface = font_sub.render(meta, True, text_color)
        surface.blit(meta_surface, (WIDTH // 2 - meta_surface.get_width() // 2, 70))

        if self.show_hint:
            hint = "LMB hold/release: pass-shoot | P or ESC: pause | M: menu (from pause)"
            hint_surface = font_sub.render(hint, True, (230, 230, 230))
            surface.blit(hint_surface, (WIDTH // 2 - hint_surface.get_width() // 2, HEIGHT - 30))

        if self.paused and not self.finished:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            surface.blit(overlay, (0, 0))

            paused_title = font_title.render("PAUSED", True, accent_color)
            surface.blit(paused_title, (WIDTH // 2 - paused_title.get_width() // 2, HEIGHT // 2 - 120))

            lines = [
                "P / ESC - resume",
                "M - main menu",
                "R - restart match",
                f"A - aim line: {'ON' if self.show_aim_line else 'OFF'}",
                f"H - hints: {'ON' if self.show_hint else 'OFF'}",
                "Enemy archetypes:",
                ", ".join(self.enemy_type_names),
            ]
            for idx, line in enumerate(lines):
                line_surface = font_sub.render(line, True, text_color)
                surface.blit(line_surface, (WIDTH // 2 - line_surface.get_width() // 2, HEIGHT // 2 - 75 + idx * 22))

        if self.finished:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            surface.blit(overlay, (0, 0))

            result_surface = font_title.render(self.finish_text, True, accent_color)
            restart_surface = font_sub.render("R = rematch | ESC = menu", True, text_color)

            surface.blit(result_surface, (WIDTH // 2 - result_surface.get_width() // 2, HEIGHT // 2 - 18))
            surface.blit(restart_surface, (WIDTH // 2 - restart_surface.get_width() // 2, HEIGHT // 2 + 20))

            if self.can_unlock_next_level():
                next_level_surface = font_sub.render("N = unlock next level", True, text_color)
                surface.blit(next_level_surface, (WIDTH // 2 - next_level_surface.get_width() // 2, HEIGHT // 2 + 42))


# --- MAIN LOOP ---
def main():
    clock = pygame.time.Clock()
    menu = Menu()
    match = None
    state = "MENU"

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return

            if state == "MENU":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    menu.handle_click(event.pos)

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE and menu.my_idx is not None and menu.opp_idx is not None:
                        match = Match(
                            menu.my_idx,
                            menu.opp_idx,
                            level_idx=menu.level_idx,
                            skin_idx=menu.skin_idx,
                            difficulty_idx=menu.difficulty_idx,
                        )
                        state = "MATCH"
                    else:
                        menu.handle_key(event.key)

            elif state == "MATCH":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if match.finished:
                            state = "MENU"
                        else:
                            match.toggle_pause()

                    elif event.key == pygame.K_p and not match.finished:
                        match.toggle_pause()

                    elif event.key == pygame.K_m and match.paused:
                        match.paused = False
                        state = "MENU"

                    elif event.key == pygame.K_r and (match.finished or match.paused):
                        match = Match(
                            menu.my_idx,
                            menu.opp_idx,
                            level_idx=menu.level_idx,
                            skin_idx=menu.skin_idx,
                            difficulty_idx=menu.difficulty_idx,
                        )

                    elif event.key == pygame.K_n and match.can_unlock_next_level():
                        menu.level_idx = min(menu.level_idx + 1, len(LEVELS) - 1)
                        match = Match(
                            menu.my_idx,
                            menu.opp_idx,
                            level_idx=menu.level_idx,
                            skin_idx=menu.skin_idx,
                            difficulty_idx=menu.difficulty_idx,
                        )

                    elif match.paused and event.key in (pygame.K_a, pygame.K_h):
                        match.handle_pause_setting(event.key)

                if (
                    event.type == pygame.MOUSEBUTTONDOWN
                    and event.button == 1
                    and not match.finished
                    and not match.paused
                    and match.ball.owner
                    and match.ball.owner.is_my
                ):
                    match.drag = True

                if (
                    event.type == pygame.MOUSEBUTTONUP
                    and event.button == 1
                    and match.drag
                    and not match.paused
                ):
                    match.user_kick(*event.pos)
                    match.drag = False

        if state == "MENU":
            menu.draw(screen)
        else:
            match.update()
            match.draw(screen)

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
