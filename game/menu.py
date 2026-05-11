import pygame

from .config import COLOR_ACCENT, COLOR_BG, COLOR_CARD, COLOR_ENEMY, COLOR_PLAYER, COLOR_TEXT, WIDTH
from .levels import LEVELS
from .options import DIFFICULTIES, SKINS


class TeamCard:
    def __init__(self, data, index):
        self.data = data
        self.index = index
        self.rect = pygame.Rect(100, 80 + index * 60, 400, 50)

    def draw(self, surface, fonts, is_selected, mode):
        bg = COLOR_PLAYER if is_selected and mode == "MY" else COLOR_ENEMY if is_selected else COLOR_CARD
        pygame.draw.rect(surface, bg, self.rect, border_radius=8)
        surface.blit(self.data["logo_menu"], (self.rect.x + 10, self.rect.y + 5))
        surface.blit(fonts.name.render(self.data["name"], True, COLOR_TEXT), (self.rect.x + 60, self.rect.y + 5))
        surface.blit(fonts.sub.render(self.data["league"], True, (170, 170, 170)), (self.rect.x + 60, self.rect.y + 25))

        strip_x = self.rect.right - 32
        pygame.draw.rect(surface, self.data["kit_secondary"], (strip_x, self.rect.y + 8, 14, 34), border_radius=3)
        pygame.draw.rect(surface, self.data["kit_primary"], (strip_x + 3, self.rect.y + 11, 8, 28), border_radius=2)


class Menu:
    def __init__(self, teams_data, fonts):
        self.teams_data = teams_data
        self.fonts = fonts
        self.cards = [TeamCard(data, idx) for idx, data in enumerate(teams_data)]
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

        title_surf = self.fonts.title.render(self.state, True, COLOR_TEXT)
        surface.blit(title_surf, (WIDTH // 2 - title_surf.get_width() // 2, 25))

        for card in self.cards:
            mode = "MY" if card.index == self.my_idx else "OPP"
            card.draw(surface, self.fonts, card.index in (self.my_idx, self.opp_idx), mode)

        level = LEVELS[self.level_idx]
        skin = SKINS[self.skin_idx]
        difficulty = DIFFICULTIES[self.difficulty_idx]

        settings = [
            f"L - Level: {level.name}",
            f"S - Skin: {skin['name']}",
            f"D - Difficulty: {difficulty['name']}",
        ]
        for idx, line in enumerate(settings):
            info = self.fonts.sub.render(line, True, (215, 215, 215))
            surface.blit(info, (40, 670 + idx * 20))

        desc = self.fonts.sub.render(level.description, True, (180, 180, 180))
        surface.blit(desc, (40, 735))

        enemy_line = "Enemy types: Sweeper Keeper, Destroyer, Playmaker, Sprinter, Sniper"
        enemy_surface = self.fonts.sub.render(enemy_line, True, (188, 188, 188))
        surface.blit(enemy_surface, (WIDTH // 2 - enemy_surface.get_width() // 2, 760))

        if self.my_idx is not None and self.opp_idx is not None:
            txt = self.fonts.title.render("PRESS SPACE TO KICK OFF", True, COLOR_ACCENT)
            surface.blit(txt, (WIDTH // 2 - txt.get_width() // 2, 800))
