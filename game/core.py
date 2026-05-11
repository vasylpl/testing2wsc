import pygame

from .config import FPS, HEIGHT, WIDTH
from .fonts import FontBook
from .levels import LEVELS
from .match import Match
from .menu import Menu
from .resources import AssetLoader, TeamRepository


class GameApplication:
    """Owns pygame setup and switches between menu and match states."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Soccer OOP Project")

        self.clock = pygame.time.Clock()
        self.fonts = FontBook()
        self.asset_loader = AssetLoader()
        self.teams_data = TeamRepository(self.asset_loader).build_all()
        self.menu = Menu(self.teams_data, self.fonts)
        self.match = None
        self.state = "MENU"

    def create_match(self):
        self.match = Match(
            self.teams_data,
            self.fonts,
            self.menu.my_idx,
            self.menu.opp_idx,
            level_idx=self.menu.level_idx,
            skin_idx=self.menu.skin_idx,
            difficulty_idx=self.menu.difficulty_idx,
        )

    def handle_menu_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.menu.handle_click(event.pos)

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and self.menu.my_idx is not None and self.menu.opp_idx is not None:
                self.create_match()
                self.state = "MATCH"
            else:
                self.menu.handle_key(event.key)

    def handle_match_event(self, event):
        match = self.match

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if match.finished:
                    self.state = "MENU"
                else:
                    match.toggle_pause()

            elif event.key == pygame.K_p and not match.finished:
                match.toggle_pause()

            elif event.key == pygame.K_m and match.paused:
                match.paused = False
                self.state = "MENU"

            elif event.key == pygame.K_r and (match.finished or match.paused):
                self.create_match()

            elif event.key == pygame.K_n and match.can_unlock_next_level():
                self.menu.level_idx = min(self.menu.level_idx + 1, len(LEVELS) - 1)
                self.create_match()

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

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and match.drag and not match.paused:
            match.user_kick(*event.pos)
            match.drag = False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if self.state == "MENU":
                self.handle_menu_event(event)
            elif self.state == "MATCH":
                self.handle_match_event(event)

        return True

    def draw(self):
        if self.state == "MENU":
            self.menu.draw(self.screen)
        else:
            self.match.update()
            self.match.draw(self.screen)

        pygame.display.flip()
        self.clock.tick(FPS)

    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.draw()

        pygame.quit()


def main():
    GameApplication().run()


if __name__ == "__main__":
    main()
