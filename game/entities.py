import math

import pygame

from .config import (
    COLOR_TEXT,
    GOAL_LEFT,
    GOAL_RIGHT,
    HEIGHT,
    PITCH_MARGIN,
    WIDTH,
)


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

    def draw(self, surface, fonts):
        cx, cy = int(self.x), int(self.y)
        pygame.draw.circle(surface, self.kit_primary, (cx, cy), 14)

        ring = self.kit_secondary if self.role != "GK" else (255, 220, 130)
        pygame.draw.circle(surface, ring, (cx, cy), 14, 2)

        num_surface = fonts.number.render(str(self.number), True, self.number_color)
        surface.blit(num_surface, (cx - num_surface.get_width() // 2, cy - num_surface.get_height() // 2))

        label_surface = fonts.tag.render(self.short_name, True, COLOR_TEXT)
        label_rect = label_surface.get_rect(center=(cx, cy - 22))
        label_bg = pygame.Surface((label_rect.width + 6, label_rect.height + 2), pygame.SRCALPHA)
        label_bg.fill((0, 0, 0, 120))
        surface.blit(label_bg, (label_rect.x - 3, label_rect.y - 1))
        surface.blit(label_surface, label_rect)
