import pygame


class FontBook:
    """Central place for fonts used by menu, match HUD and player labels."""

    def __init__(self):
        self.title = pygame.font.SysFont("Arial", 28, bold=True)
        self.name = pygame.font.SysFont("Arial", 18, bold=True)
        self.sub = pygame.font.SysFont("Arial", 14)
        self.number = pygame.font.SysFont("Arial", 13, bold=True)
        self.tag = pygame.font.SysFont("Arial", 12, bold=True)
