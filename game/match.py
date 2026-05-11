import math

import pygame

from .config import FPS, GOAL_LEFT, GOAL_RIGHT, HEIGHT, PITCH_MARGIN, WIDTH
from .enemies import DestroyerType, ENEMY_TYPE_NAMES, ENEMY_TYPES_BY_ROLE, EnemyTypeBase
from .entities import Ball, Player
from .levels import LEVELS
from .options import DIFFICULTIES, SKINS
from .resources import DEFAULT_PLAYERS


class Match:
    def __init__(self, teams_data, fonts, t1_idx, t2_idx, level_idx=0, skin_idx=0, difficulty_idx=1):
        self.teams_data = teams_data
        self.fonts = fonts
        self.t1 = teams_data[t1_idx]
        self.t2 = teams_data[t2_idx]

        self.level_idx = level_idx
        self.skin_idx = skin_idx
        self.difficulty_idx = difficulty_idx

        self.level = LEVELS[level_idx]
        self.skin = SKINS[skin_idx]
        self.difficulty = DIFFICULTIES[difficulty_idx]

        self.ball = Ball()
        self.ball.friction = self.level.ball_friction

        self.players, self.my_players, self.opp_players = self._create_lineups()
        self.enemy_type_names = ENEMY_TYPE_NAMES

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
            player.draw(surface, self.fonts)
        self.ball.draw(surface)

        if self.drag and self.ball.owner and self.ball.owner.is_my and self.show_aim_line:
            start = (int(self.ball.x), int(self.ball.y))
            pygame.draw.line(surface, accent_color, start, pygame.mouse.get_pos(), 2)

        score_txt = f"{self.t1['name']} {self.score_my} - {self.score_opp} {self.t2['name']}"
        score_surface = self.fonts.name.render(score_txt, True, text_color)
        surface.blit(score_surface, (WIDTH // 2 - score_surface.get_width() // 2, 24))

        sec = int(self.time_left)
        timer_surface = self.fonts.name.render(f"{sec // 60}:{sec % 60:02d}", True, accent_color)
        surface.blit(timer_surface, (WIDTH // 2 - timer_surface.get_width() // 2, 48))

        meta = f"Level: {self.level.name} | Skin: {self.skin['name']} | Difficulty: {self.difficulty['name']}"
        meta_surface = self.fonts.sub.render(meta, True, text_color)
        surface.blit(meta_surface, (WIDTH // 2 - meta_surface.get_width() // 2, 70))

        if self.show_hint:
            hint = "LMB hold/release: pass-shoot | P or ESC: pause | M: menu (from pause)"
            hint_surface = self.fonts.sub.render(hint, True, (230, 230, 230))
            surface.blit(hint_surface, (WIDTH // 2 - hint_surface.get_width() // 2, HEIGHT - 30))

        if self.paused and not self.finished:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            surface.blit(overlay, (0, 0))

            paused_title = self.fonts.title.render("PAUSED", True, accent_color)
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
                line_surface = self.fonts.sub.render(line, True, text_color)
                surface.blit(line_surface, (WIDTH // 2 - line_surface.get_width() // 2, HEIGHT // 2 - 75 + idx * 22))

        if self.finished:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            surface.blit(overlay, (0, 0))

            result_surface = self.fonts.title.render(self.finish_text, True, accent_color)
            restart_surface = self.fonts.sub.render("R = rematch | ESC = menu", True, text_color)

            surface.blit(result_surface, (WIDTH // 2 - result_surface.get_width() // 2, HEIGHT // 2 - 18))
            surface.blit(restart_surface, (WIDTH // 2 - restart_surface.get_width() // 2, HEIGHT // 2 + 20))

            if self.can_unlock_next_level():
                next_level_surface = self.fonts.sub.render("N = unlock next level", True, text_color)
                surface.blit(next_level_surface, (WIDTH // 2 - next_level_surface.get_width() // 2, HEIGHT // 2 + 42))
