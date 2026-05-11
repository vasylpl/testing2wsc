from .config import HEIGHT, WIDTH, GOAL_LEFT, GOAL_RIGHT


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

ENEMY_TYPE_NAMES = [ENEMY_TYPES_BY_ROLE[role].name for role in ("GK", "DEF", "MID", "WNG", "ST")]
