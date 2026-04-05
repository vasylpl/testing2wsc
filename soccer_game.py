import pygame
import math
import random

# --- INITIALIZATION ---
pygame.init()
WIDTH, HEIGHT = 600, 900
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("World Soccer Champs")

# --- COLORS ---
COLOR_BG = (10, 15, 20)
COLOR_CARD = (30, 40, 50, 220)
COLOR_TEXT = (255, 255, 255)
COLOR_ACCENT = (255, 204, 0)
COLOR_PLAYER = (0, 150, 255)
COLOR_ENEMY = (255, 50, 50)
COLOR_PITCH = (34, 139, 34)
COLOR_LINES = (255, 255, 255)

# --- FONTS ---
font_title = pygame.font.SysFont("Arial", 28, bold=True)
font_name = pygame.font.SysFont("Arial", 18, bold=True)
font_sub = pygame.font.SysFont("Arial", 14)

# --- VISUALS LOADER ---
def safe_load(filename, size=None):
    try:
        img = pygame.image.load(filename).convert_alpha()
        if size: return pygame.transform.smoothscale(img, size)
        return img
    except:
        surf = pygame.Surface(size if size else (50, 50), pygame.SRCALPHA)
        pygame.draw.circle(surf, (200, 0, 0), (size[0]//2, size[1]//2) if size else (25, 25), 20)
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
    "Marseille": "france_marseille_256x256.football-logos.cc.png"
}

TEAMS_DATA = []
for name, file in logos_filenames.items():
    TEAMS_DATA.append({
        "name": name,
        "league": "ELITE LEAGUE",
        "logo_menu": safe_load(file, (40, 40)),
        "logo_field": safe_load(file, (25, 25))
    })

# --- CLASSES ---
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

class Menu:
    def __init__(self):
        self.cards = [TeamCard(d, i) for i, d in enumerate(TEAMS_DATA)]
        self.my_idx, self.opp_idx = None, None
        self.state = "SELECT YOUR TEAM"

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

    def draw(self, surface):
        surface.fill(COLOR_BG)
        title_surf = font_title.render(self.state, True, COLOR_TEXT)
        surface.blit(title_surf, (WIDTH//2 - title_surf.get_width()//2, 25))
        for card in self.cards:
            mode = "MY" if card.index == self.my_idx else "OPP"
            card.draw(surface, card.index in (self.my_idx, self.opp_idx), mode)
        if self.my_idx is not None and self.opp_idx is not None:
            txt = font_title.render("PRESS SPACE TO KICK OFF", True, COLOR_ACCENT)
            surface.blit(txt, (WIDTH//2 - txt.get_width()//2, 750))

class Ball:
    def __init__(self):
        self.reset()
        self.friction = 0.96

    def reset(self):
        self.x, self.y = WIDTH // 2, HEIGHT // 2
        self.vel_x, self.vel_y = 0, 0
        self.owner = None

    def kick(self, tx, ty):
        if self.owner: self.owner = None
        angle = math.atan2(ty - self.y, tx - self.x)
        power = min(math.hypot(tx - self.x, ty - self.y) / 7, 20)
        self.vel_x, self.vel_y = math.cos(angle) * power, math.sin(angle) * power

    def update(self):
        if self.owner:
            self.x = self.owner.x
            self.y = self.owner.y - 12 if self.owner.is_my else self.owner.y + 12
        else:
            self.x += self.vel_x
            self.y += self.vel_y
            self.vel_x *= self.friction
            self.vel_y *= self.friction
            
            if self.x < 15 or self.x > WIDTH - 15: 
                self.vel_x *= -1
            if self.y < 15 or self.y > HEIGHT - 15:
                if WIDTH//2 - 45 < self.x < WIDTH//2 + 45:
                    self.reset()
                else:
                    self.vel_y *= -1

    def draw(self, surface):
        pygame.draw.circle(surface, (255, 255, 255), (int(self.x), int(self.y)), 6)
        pygame.draw.circle(surface, (0, 0, 0), (int(self.x), int(self.y)), 6, 1)

class Player:
    def __init__(self, x, y, color, is_my):
        self.sx, self.sy = x, y
        self.x, self.y = x, y
        self.color = color
        self.is_my = is_my
        self.speed = 3.5

    def update(self, ball, active):
        if ball.owner == self:
            if self.is_my:
                self.y -= 1.5 
            else:
                self.y += 2.0
                if self.y > HEIGHT - 250 and random.random() < 0.03:
                    ball.kick(WIDTH//2, HEIGHT)
        elif active:
            angle = math.atan2(ball.y - self.y, ball.x - self.x)
            self.x += math.cos(angle) * self.speed
            self.y += math.sin(angle) * self.speed
            if math.hypot(ball.x - self.x, ball.y - self.y) < 15:
                ball.owner = self
        else:
            dist = math.hypot(self.sx - self.x, self.sy - self.y)
            if dist > 5:
                angle = math.atan2(self.sy - self.y, self.sx - self.x)
                self.x += math.cos(angle) * 2.0
        
        self.x = max(15, min(self.x, WIDTH - 15))
        self.y = max(15, min(self.y, HEIGHT - 15))

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), 14)
        pygame.draw.circle(surface, (255, 255, 255), (int(self.x), int(self.y)), 14, 2)

class Match:
    def __init__(self, t1_idx, t2_idx):
        self.t1, self.t2 = TEAMS_DATA[t1_idx], TEAMS_DATA[t2_idx]
        self.ball = Ball()
        self.players = [
            Player(WIDTH//2, HEIGHT - 150, COLOR_PLAYER, True),
            Player(WIDTH//2 - 120, HEIGHT - 250, COLOR_PLAYER, True),
            Player(WIDTH//2 + 120, HEIGHT - 250, COLOR_PLAYER, True),
            Player(WIDTH//2, 150, COLOR_ENEMY, False),
            Player(WIDTH//2 - 120, 250, COLOR_ENEMY, False),
            Player(WIDTH//2 + 120, 250, COLOR_ENEMY, False)
        ]
        self.drag = False

    def update(self):
        self.ball.update()
        mine = min([p for p in self.players if p.is_my], key=lambda p: math.hypot(p.x-self.ball.x, p.y-self.ball.y))
        opps = min([p for p in self.players if not p.is_my], key=lambda p: math.hypot(p.x-self.ball.x, p.y-self.ball.y))
        for p in self.players:
            p.update(self.ball, p in (mine, opps))

    def draw(self, surface):
        surface.fill(COLOR_PITCH)
        pygame.draw.rect(surface, COLOR_LINES, (15, 15, WIDTH - 30, HEIGHT - 30), 2)
        pygame.draw.line(surface, COLOR_LINES, (15, HEIGHT // 2), (WIDTH - 15, HEIGHT // 2), 2)
        pygame.draw.circle(surface, COLOR_LINES, (WIDTH // 2, HEIGHT // 2), 60, 2)
        pygame.draw.rect(surface, COLOR_LINES, (WIDTH // 2 - 120, 15, 240, 120), 2)
        pygame.draw.rect(surface, COLOR_LINES, (WIDTH // 2 - 120, HEIGHT - 135, 240, 120), 2)
        pygame.draw.rect(surface, (200, 200, 200), (WIDTH // 2 - 45, 0, 90, 15))
        pygame.draw.rect(surface, (200, 200, 200), (WIDTH // 2 - 45, HEIGHT - 15, 90, 15))
        
        for p in self.players: p.draw(surface)
        self.ball.draw(surface)
        
        if self.drag and self.ball.owner and self.ball.owner.is_my:
            pygame.draw.line(surface, COLOR_ACCENT, (self.ball.x, self.ball.y), pygame.mouse.get_pos(), 2)

        score_txt = font_name.render(f"{self.t1['name']} 0 - 0 {self.t2['name']}", True, COLOR_TEXT)
        surface.blit(score_txt, (WIDTH // 2 - score_txt.get_width() // 2, 30))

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
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and menu.opp_idx is not None:
                    match = Match(menu.my_idx, menu.opp_idx)
                    state = "MATCH"
            
            elif state == "MATCH":
                if event.type == pygame.MOUSEBUTTONDOWN and match.ball.owner and match.ball.owner.is_my: 
                    match.drag = True
                if event.type == pygame.MOUSEBUTTONUP and match.drag:
                    match.ball.kick(*event.pos)
                    match.drag = False
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: 
                    state = "MENU"

        if state == "MENU": 
            menu.draw(screen)
        elif state == "MATCH": 
            match.update()
            match.draw(screen)
        
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()