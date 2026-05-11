from .config import HEIGHT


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
