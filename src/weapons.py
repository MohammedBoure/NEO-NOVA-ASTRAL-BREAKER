"""
Weapons, Bullets, Missiles & Projectile Systems 2.0
Implements Player Plasma, Tachyon Lasers, Vulcan Shells, Wave Lasers, Drone Blasters,
Homing Missiles, Enemy Danmaku Bullets, and Screen-Clearing Nova Bombs.
"""
import math
import random
import pygame
from src.config import (
    PLAY_AREA_WIDTH, PLAY_AREA_HEIGHT, COLOR_CYAN, COLOR_NEON_PINK,
    COLOR_YELLOW, COLOR_RED, COLOR_PURPLE, COLOR_WHITE, COLOR_GREEN,
    COLOR_ORANGE, COLOR_GOLD, COLOR_EMERALD
)
from src.vfx import GlowCache

class PlayerBullet:
    def __init__(self, x, y, vx, vy, damage=10, bullet_type="plasma", color=COLOR_CYAN, pierce=1, is_hyper=False):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.damage = damage * (1.5 if is_hyper else 1.0)
        self.bullet_type = bullet_type  # "plasma", "laser", "vulcan", "wave", "drone"
        self.color = color if not is_hyper else COLOR_GOLD
        self.pierce = pierce + (1 if is_hyper else 0)
        self.is_hyper = is_hyper
        self.radius = 5 if bullet_type != "laser" else 3
        self.active = True
        self.trail = []

    def update(self, dt):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 6:
            self.trail.pop(0)

        self.x += self.vx * (dt * 60)
        self.y += self.vy * (dt * 60)

        if (self.y < -40 or self.y > PLAY_AREA_HEIGHT + 40 or
            self.x < -40 or self.x > PLAY_AREA_WIDTH + 40):
            self.active = False

    def draw(self, surface):
        if not self.active:
            return

        # Draw Glow / Trail
        for i, (tx, ty) in enumerate(self.trail):
            alpha = int(140 * (i + 1) / len(self.trail))
            t_rad = max(1, int(self.radius * (i + 1) / len(self.trail)))
            glow_surf = GlowCache.get_glow_surf(t_rad * 2, self.color, alpha=alpha)
            surface.blit(glow_surf, (int(tx - t_rad * 2), int(ty - t_rad * 2)), special_flags=pygame.BLEND_ADD)

        # Bullet Body
        if self.bullet_type == "laser":
            length = 32 if self.is_hyper else 24
            pygame.draw.line(surface, self.color, (int(self.x), int(self.y)), (int(self.x), int(self.y + length)), 5 if self.is_hyper else 4)
            pygame.draw.line(surface, COLOR_WHITE, (int(self.x), int(self.y)), (int(self.x), int(self.y + length)), 2)

        elif self.bullet_type == "wave":
            w_surf = pygame.Surface((20, 10), pygame.SRCALPHA)
            pygame.draw.ellipse(w_surf, self.color, (0, 0, 20, 10))
            pygame.draw.ellipse(w_surf, COLOR_WHITE, (4, 2, 12, 6))
            surface.blit(w_surf, (int(self.x - 10), int(self.y - 5)), special_flags=pygame.BLEND_ADD)

        elif self.bullet_type == "vulcan":
            pygame.draw.rect(surface, self.color, (int(self.x - 3), int(self.y - 7), 6, 14), border_radius=2)
            pygame.draw.rect(surface, COLOR_WHITE, (int(self.x - 1), int(self.y - 5), 2, 10), border_radius=1)

        else:  # "plasma" / "drone"
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius + 2)
            pygame.draw.circle(surface, COLOR_WHITE, (int(self.x), int(self.y)), max(1, self.radius - 1))

class HomingMissile:
    def __init__(self, x, y, target_enemy=None, damage=28, color=COLOR_YELLOW):
        self.x = x
        self.y = y
        self.angle = -math.pi / 2 + random.uniform(-0.6, 0.6)
        self.speed = 4.5
        self.max_speed = 13.5
        self.damage = damage
        self.target = target_enemy
        self.color = color
        self.radius = 4
        self.active = True
        self.lifetime = 2.6
        self.trail = []

    def update(self, dt, enemies):
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.active = False
            return

        if not self.target or not getattr(self.target, 'active', True):
            closest_dist = 999999
            self.target = None
            for e in enemies:
                if e.active and e.y > 0:
                    d = math.hypot(e.x - self.x, e.y - self.y)
                    if d < closest_dist:
                        closest_dist = d
                        self.target = e

        if self.target and self.target.active:
            target_angle = math.atan2(self.target.y - self.y, self.target.x - self.x)
            angle_diff = (target_angle - self.angle + math.pi) % (2 * math.pi) - math.pi
            turn_rate = 7.5 * dt
            self.angle += max(-turn_rate, min(turn_rate, angle_diff))

        self.speed = min(self.max_speed, self.speed + 14.0 * dt)
        self.x += math.cos(self.angle) * self.speed * (dt * 60)
        self.y += math.sin(self.angle) * self.speed * (dt * 60)

        self.trail.append((self.x, self.y))
        if len(self.trail) > 10:
            self.trail.pop(0)

        if self.y < -60 or self.y > PLAY_AREA_HEIGHT + 60 or self.x < -60 or self.x > PLAY_AREA_WIDTH + 60:
            self.active = False

    def draw(self, surface):
        if not self.active:
            return

        for i, (tx, ty) in enumerate(self.trail):
            alpha = int(190 * (i + 1) / len(self.trail))
            t_surf = pygame.Surface((8, 8), pygame.SRCALPHA)
            pygame.draw.circle(t_surf, (255, 140, 20, alpha), (4, 4), 3)
            pygame.draw.circle(t_surf, (255, 240, 100, int(alpha * 0.8)), (4, 4), 1)
            surface.blit(t_surf, (int(tx - 4), int(ty - 4)), special_flags=pygame.BLEND_ADD)

        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), 5)
        pygame.draw.circle(surface, COLOR_WHITE, (int(self.x), int(self.y)), 2)

class EnemyBullet:
    def __init__(self, x, y, vx, vy, color=COLOR_NEON_PINK, radius=4, bullet_style="orb", graze_value=1):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.radius = radius
        self.bullet_style = bullet_style  # "orb", "needle", "large_orb", "ring"
        self.graze_value = graze_value
        self.grazed = False
        self.active = True

    def update(self, dt, speed_scale=1.0):
        self.x += self.vx * speed_scale * (dt * 60)
        self.y += self.vy * speed_scale * (dt * 60)

        if (self.y < -40 or self.y > PLAY_AREA_HEIGHT + 40 or
            self.x < -40 or self.x > PLAY_AREA_WIDTH + 40):
            self.active = False

    def draw(self, surface, show_hitbox=False):
        if not self.active:
            return

        if self.bullet_style == "orb":
            glow_surf = GlowCache.get_glow_surf(self.radius * 2.5, self.color, alpha=90)
            surface.blit(glow_surf, (int(self.x - self.radius * 2.5), int(self.y - self.radius * 2.5)), special_flags=pygame.BLEND_ADD)
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
            pygame.draw.circle(surface, COLOR_WHITE, (int(self.x), int(self.y)), max(1, self.radius - 2))

        elif self.bullet_style == "needle":
            speed = math.hypot(self.vx, self.vy)
            if speed > 0.01:
                angle = math.atan2(self.vy, self.vx)
                length = 12
                ex = self.x + math.cos(angle) * length
                ey = self.y + math.sin(angle) * length
                pygame.draw.line(surface, self.color, (int(self.x), int(self.y)), (int(ex), int(ey)), 4)
                pygame.draw.line(surface, COLOR_WHITE, (int(self.x), int(self.y)), (int(ex), int(ey)), 2)

        elif self.bullet_style == "large_orb":
            glow_surf = GlowCache.get_glow_surf(self.radius * 3.0, self.color, alpha=130)
            surface.blit(glow_surf, (int(self.x - self.radius * 3.0), int(self.y - self.radius * 3.0)), special_flags=pygame.BLEND_ADD)
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
            pygame.draw.circle(surface, COLOR_WHITE, (int(self.x), int(self.y)), max(2, self.radius - 4))

        # Training Mode Debug Visualizer
        if show_hitbox:
            pygame.draw.circle(surface, COLOR_GREEN, (int(self.x), int(self.y)), int(self.radius), 1)
            # Velocity vector
            pygame.draw.line(surface, (100, 255, 100), (int(self.x), int(self.y)), (int(self.x + self.vx * 4), int(self.y + self.vy * 4)), 1)

class NovaBomb:
    """Screen-clearing super weapon with shockwave ring and score transmutation."""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 12.0
        self.max_radius = 580.0
        self.damage_per_sec = 2000.0
        self.duration = 2.4
        self.elapsed = 0.0
        self.active = True

    def update(self, dt):
        self.elapsed += dt
        progress = self.elapsed / self.duration
        self.radius = 12.0 + (self.max_radius - 12.0) * (1.0 - (1.0 - progress) ** 3)
        if self.elapsed >= self.duration:
            self.active = False

    def draw(self, surface):
        if not self.active:
            return
        rad = int(self.radius)
        if rad <= 4:
            return
        progress = self.elapsed / self.duration
        alpha = int(240 * (1.0 - progress))

        ring_surf = pygame.Surface((rad * 2 + 12, rad * 2 + 12), pygame.SRCALPHA)
        pygame.draw.circle(ring_surf, (0, 240, 255, alpha), (rad + 6, rad + 6), rad, max(2, int(10 * (1.0 - progress))))
        pygame.draw.circle(ring_surf, (255, 255, 255, min(255, int(alpha * 1.3))), (rad + 6, rad + 6), max(1, rad - 4), 2)
        surface.blit(ring_surf, (int(self.x - rad - 6), int(self.y - rad - 6)), special_flags=pygame.BLEND_ADD)
