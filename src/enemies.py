"""
Enemy Entities & Squad Formations 2.0
Implements multiple enemy archetypes: Drone Scouts, Assault Cruisers, Laser Snipers,
Danmaku Orbs, and Elite Interceptors with telegraphed patterns and difficulty scaling.
"""
import math
import random
import pygame
from src.config import (
    PLAY_AREA_WIDTH, PLAY_AREA_HEIGHT, COLOR_CYAN, COLOR_NEON_PINK,
    COLOR_YELLOW, COLOR_RED, COLOR_PURPLE, COLOR_ORANGE, COLOR_WHITE,
    COLOR_GREEN, COLOR_EMERALD, COLOR_GOLD
)
from src.weapons import EnemyBullet
from src.drops import DropItem
from src.vfx import GlowCache

class BaseEnemy:
    def __init__(self, x, y, max_health=30, score_val=200):
        self.x = x
        self.y = y
        self.max_health = max_health
        self.health = max_health
        self.score_val = score_val
        self.radius = 16
        self.active = True
        self.elapsed = 0.0
        self.hit_flash_timer = 0.0
        self.color = COLOR_NEON_PINK

    def take_damage(self, amount, vfx_manager, sound_manager):
        self.health -= amount
        self.hit_flash_timer = 0.08
        sound_manager.play('enemy_shoot')
        vfx_manager.spawn_laser_sparks(self.x, self.y, random.uniform(0, math.pi * 2), color=self.color)
        if self.health <= 0:
            self.active = False
            self.on_death(vfx_manager, sound_manager)
            return True
        return False

    def on_death(self, vfx_manager, sound_manager):
        sound_manager.play('small_boom')
        vfx_manager.spawn_explosion(self.x, self.y, size=1.1, color=self.color)

    def spawn_drops(self, drops_list):
        roll = random.random()
        if roll < 0.35:
            drops_list.append(DropItem(self.x, self.y, item_type="score", value=self.score_val))
        elif roll < 0.52:
            drops_list.append(DropItem(self.x, self.y, item_type="power", value=1))
        elif roll < 0.65:
            drops_list.append(DropItem(self.x, self.y, item_type="heal", value=25))
        elif roll < 0.78:
            drops_list.append(DropItem(self.x, self.y, item_type="hyper", value=1))
        elif roll < 0.84:
            drops_list.append(DropItem(self.x, self.y, item_type="bomb", value=1))

    def update(self, dt, player, enemy_bullets, sound_manager, bullet_speed_scale=1.0, fire_rate_scale=1.0):
        self.elapsed += dt
        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= dt

    def draw(self, surface):
        pass

class DroneScout(BaseEnemy):
    """Fast agile drone that swoops down in sine waves and fires aimed needles."""
    def __init__(self, x, y, direction=1):
        super().__init__(x, y, max_health=28, score_val=150)
        self.color = COLOR_YELLOW
        self.direction = direction
        self.speed = 3.6
        self.freq = random.uniform(2.4, 3.4)
        self.fire_cooldown = random.uniform(0.6, 1.2)

    def update(self, dt, player, enemy_bullets, sound_manager, bullet_speed_scale=1.0, fire_rate_scale=1.0):
        super().update(dt, player, enemy_bullets, sound_manager, bullet_speed_scale, fire_rate_scale)
        self.y += self.speed * (dt * 60)
        self.x += math.sin(self.elapsed * self.freq) * 4.2 * self.direction * (dt * 60)

        self.fire_cooldown -= dt * fire_rate_scale
        if self.fire_cooldown <= 0 and 40 < self.y < PLAY_AREA_HEIGHT - 100:
            self.fire_cooldown = 1.6
            angle = math.atan2(player.y - self.y, player.x - self.x)
            spd = 4.6 * bullet_speed_scale
            enemy_bullets.append(EnemyBullet(
                self.x, self.y,
                math.cos(angle) * spd, math.sin(angle) * spd,
                color=COLOR_YELLOW, bullet_style="needle"
            ))
            sound_manager.play('enemy_shoot')

        if self.y > PLAY_AREA_HEIGHT + 30 or self.x < -40 or self.x > PLAY_AREA_WIDTH + 40:
            self.active = False

    def draw(self, surface):
        cx, cy = int(self.x), int(self.y)
        col = COLOR_WHITE if self.hit_flash_timer > 0 else self.color
        glow = GlowCache.get_glow_surf(18, col, alpha=100)
        surface.blit(glow, (cx - 18, cy - 18), special_flags=pygame.BLEND_ADD)

        pts = [(cx, cy + 12), (cx + 14, cy - 8), (cx, cy - 4), (cx - 14, cy - 8)]
        pygame.draw.polygon(surface, (28, 22, 18), pts)
        pygame.draw.polygon(surface, col, pts, 2)

class AssaultCruiser(BaseEnemy):
    """Armored mid-size warship firing 5-way spread salvos."""
    def __init__(self, x, y):
        super().__init__(x, y, max_health=120, score_val=480)
        self.color = COLOR_NEON_PINK
        self.radius = 24
        self.target_y = random.uniform(90, 220)
        self.fire_timer = 0.9

    def update(self, dt, player, enemy_bullets, sound_manager, bullet_speed_scale=1.0, fire_rate_scale=1.0):
        super().update(dt, player, enemy_bullets, sound_manager, bullet_speed_scale, fire_rate_scale)
        if self.y < self.target_y:
            self.y += 1.8 * (dt * 60)
        else:
            self.x += math.sin(self.elapsed * 1.4) * 1.6 * (dt * 60)

        self.fire_timer -= dt * fire_rate_scale
        if self.fire_timer <= 0:
            self.fire_timer = 1.9
            base_angle = math.atan2(player.y - self.y, player.x - self.x)
            for offset in [-0.36, -0.18, 0.0, 0.18, 0.36]:
                ang = base_angle + offset
                spd = 4.0 * bullet_speed_scale
                enemy_bullets.append(EnemyBullet(
                    self.x, self.y + 12,
                    math.cos(ang) * spd, math.sin(ang) * spd,
                    color=COLOR_NEON_PINK, radius=5, bullet_style="orb"
                ))
            sound_manager.play('enemy_shoot')

        if self.elapsed > 20.0:
            self.y += 2.8 * (dt * 60)
            if self.y > PLAY_AREA_HEIGHT + 40:
                self.active = False

    def draw(self, surface):
        cx, cy = int(self.x), int(self.y)
        col = COLOR_WHITE if self.hit_flash_timer > 0 else self.color
        glow = GlowCache.get_glow_surf(28, col, alpha=110)
        surface.blit(glow, (cx - 28, cy - 28), special_flags=pygame.BLEND_ADD)

        pts = [
            (cx, cy + 22), (cx + 24, cy), (cx + 18, cy - 20),
            (cx - 18, cy - 20), (cx - 24, cy)
        ]
        pygame.draw.polygon(surface, (32, 14, 28), pts)
        pygame.draw.polygon(surface, col, pts, 2)
        pygame.draw.circle(surface, col, (cx, cy), 6)

class LaserSniper(BaseEnemy):
    """Telegraphs a charging beam with warning sights, then fires rapid piercing shots."""
    def __init__(self, x, y):
        super().__init__(x, y, max_health=70, score_val=380)
        self.color = COLOR_ORANGE
        self.radius = 18
        self.charge_time = 0.0
        self.charge_duration = 1.4
        self.laser_aim_x = x
        self.laser_aim_y = PLAY_AREA_HEIGHT

    def update(self, dt, player, enemy_bullets, sound_manager, bullet_speed_scale=1.0, fire_rate_scale=1.0):
        super().update(dt, player, enemy_bullets, sound_manager, bullet_speed_scale, fire_rate_scale)
        if self.y < 85:
            self.y += 1.4 * (dt * 60)

        self.charge_time += dt * fire_rate_scale
        if self.charge_time < self.charge_duration:
            self.laser_aim_x += (player.x - self.laser_aim_x) * 6.5 * dt
            self.laser_aim_y = player.y
        else:
            self.charge_time = 0.0
            angle = math.atan2(self.laser_aim_y - self.y, self.laser_aim_x - self.x)
            for i in range(4):
                spd = (7.5 + i * 1.4) * bullet_speed_scale
                enemy_bullets.append(EnemyBullet(
                    self.x, self.y,
                    math.cos(angle) * spd, math.sin(angle) * spd,
                    color=COLOR_ORANGE, radius=5, bullet_style="needle"
                ))
            sound_manager.play('enemy_shoot')

        if self.elapsed > 22.0:
            self.y -= 2.0 * (dt * 60)
            if self.y < -40:
                self.active = False

    def draw(self, surface):
        cx, cy = int(self.x), int(self.y)
        col = COLOR_WHITE if self.hit_flash_timer > 0 else self.color

        # Telegraph laser line
        if self.charge_time < self.charge_duration:
            prog = self.charge_time / self.charge_duration
            t_alpha = int(210 * prog)
            line_surf = pygame.Surface((PLAY_AREA_WIDTH, PLAY_AREA_HEIGHT), pygame.SRCALPHA)
            line_col = (255, 60, 40, t_alpha) if prog > 0.75 else (255, 140, 40, t_alpha)
            pygame.draw.line(line_surf, line_col, (cx, cy), (int(self.laser_aim_x), int(self.laser_aim_y)), 2 if prog > 0.75 else 1)
            surface.blit(line_surf, (0, 0), special_flags=pygame.BLEND_ADD)

        pts = [(cx, cy + 18), (cx + 18, cy - 14), (cx, cy - 6), (cx - 18, cy - 14)]
        pygame.draw.polygon(surface, (36, 20, 14), pts)
        pygame.draw.polygon(surface, col, pts, 2)

class DanmakuOrb(BaseEnemy):
    """Spins in circular orbit emitting flower spiral bullet streams."""
    def __init__(self, x, y):
        super().__init__(x, y, max_health=95, score_val=420)
        self.color = COLOR_PURPLE
        self.radius = 22
        self.spiral_angle = 0.0
        self.fire_timer = 0.0

    def update(self, dt, player, enemy_bullets, sound_manager, bullet_speed_scale=1.0, fire_rate_scale=1.0):
        super().update(dt, player, enemy_bullets, sound_manager, bullet_speed_scale, fire_rate_scale)
        self.y += 0.75 * (dt * 60)
        self.spiral_angle += 3.2 * dt
        self.fire_timer += dt * fire_rate_scale

        if self.fire_timer >= 0.13 and self.y > 55:
            self.fire_timer = 0.0
            for arm in range(2):
                ang = self.spiral_angle + arm * math.pi
                spd = 3.0 * bullet_speed_scale
                enemy_bullets.append(EnemyBullet(
                    self.x, self.y,
                    math.cos(ang) * spd, math.sin(ang) * spd,
                    color=COLOR_PURPLE, radius=4, bullet_style="orb"
                ))

        if self.y > PLAY_AREA_HEIGHT + 40:
            self.active = False

    def draw(self, surface):
        cx, cy = int(self.x), int(self.y)
        col = COLOR_WHITE if self.hit_flash_timer > 0 else self.color
        glow = GlowCache.get_glow_surf(28, col, alpha=110)
        surface.blit(glow, (cx - 28, cy - 28), special_flags=pygame.BLEND_ADD)

        pygame.draw.circle(surface, (26, 12, 36), (cx, cy), self.radius)
        pygame.draw.circle(surface, col, (cx, cy), self.radius, 2)
        pygame.draw.circle(surface, COLOR_WHITE, (cx, cy), 6)

class EliteInterceptor(BaseEnemy):
    """High-threat elite that hovers, fires sweeping laser spirals and drops high-tier repair nanites."""
    def __init__(self, x, y):
        super().__init__(x, y, max_health=200, score_val=1200)
        self.color = COLOR_EMERALD
        self.radius = 28
        self.target_y = random.uniform(80, 160)
        self.fire_timer = 0.0
        self.spread_timer = 0.0

    def spawn_drops(self, drops_list):
        # Guaranteed valuable drop pack
        drops_list.append(DropItem(self.x, self.y, item_type="heal", value=40))
        drops_list.append(DropItem(self.x - 15, self.y, item_type="hyper", value=1))
        drops_list.append(DropItem(self.x + 15, self.y, item_type="score", value=3000))

    def update(self, dt, player, enemy_bullets, sound_manager, bullet_speed_scale=1.0, fire_rate_scale=1.0):
        super().update(dt, player, enemy_bullets, sound_manager, bullet_speed_scale, fire_rate_scale)
        if self.y < self.target_y:
            self.y += 2.0 * (dt * 60)
        else:
            self.x = PLAY_AREA_WIDTH / 2 + math.sin(self.elapsed * 1.8) * 160

        self.spread_timer += dt * fire_rate_scale
        if self.spread_timer >= 1.2:
            self.spread_timer = 0.0
            sound_manager.play('enemy_shoot')
            base_ang = math.atan2(player.y - self.y, player.x - self.x)
            for i in range(-2, 3):
                ang = base_ang + i * 0.22
                spd = 4.2 * bullet_speed_scale
                enemy_bullets.append(EnemyBullet(
                    self.x, self.y + 14,
                    math.cos(ang) * spd, math.sin(ang) * spd,
                    color=COLOR_EMERALD, radius=5, bullet_style="orb"
                ))

        if self.elapsed > 24.0:
            self.y += 2.5 * (dt * 60)
            if self.y > PLAY_AREA_HEIGHT + 50:
                self.active = False

    def draw(self, surface):
        cx, cy = int(self.x), int(self.y)
        col = COLOR_WHITE if self.hit_flash_timer > 0 else self.color
        glow = GlowCache.get_glow_surf(34, col, alpha=120)
        surface.blit(glow, (cx - 34, cy - 34), special_flags=pygame.BLEND_ADD)

        pts = [
            (cx, cy + 26), (cx + 30, cy + 6), (cx + 20, cy - 22),
            (cx, cy - 10), (cx - 20, cy - 22), (cx - 30, cy + 6)
        ]
        pygame.draw.polygon(surface, (14, 32, 24), pts)
        pygame.draw.polygon(surface, col, pts, 2)
        pygame.draw.circle(surface, COLOR_WHITE, (cx, cy), 7)
