"""
Enemy Entities & Squad Formations 2.0
Implements multiple distinct enemy archetypes: Drone Scouts, Assault Cruisers, Laser Snipers,
Danmaku Orbs, Elite Interceptors, and Goliath Barrier Destroyers with crisp sprite assets,
telegraphed attack patterns, and difficulty scaling.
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
from src.assets import AssetManager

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
        self.asset_key = None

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
        if not self.active:
            return
        cx, cy = int(self.x), int(self.y)
        am = AssetManager.get_instance()
        sprite = am.get(self.asset_key) if self.asset_key else None

        # Glow halo
        glow = GlowCache.get_glow_surf(self.radius * 1.5, self.color, alpha=90)
        surface.blit(glow, (cx - int(self.radius * 1.5), cy - int(self.radius * 1.5)), special_flags=pygame.BLEND_ADD)

        if sprite:
            if self.hit_flash_timer > 0:
                # White hit flash
                flash_surf = sprite.copy()
                flash_surf.fill((255, 255, 255, 190), special_flags=pygame.BLEND_RGB_ADD)
                surface.blit(flash_surf, (cx - sprite.get_width() // 2, cy - sprite.get_height() // 2))
            else:
                surface.blit(sprite, (cx - sprite.get_width() // 2, cy - sprite.get_height() // 2))
        else:
            col = COLOR_WHITE if self.hit_flash_timer > 0 else self.color
            pygame.draw.circle(surface, col, (cx, cy), self.radius, 2)

class DroneScout(BaseEnemy):
    """Fast agile recon drone swooping in sine waves and firing high-velocity aimed needles."""
    def __init__(self, x, y, direction=1):
        super().__init__(x, y, max_health=28, score_val=150)
        self.color = COLOR_YELLOW
        self.direction = direction
        self.speed = 3.6
        self.freq = random.uniform(2.4, 3.4)
        self.fire_cooldown = random.uniform(0.6, 1.2)
        self.radius = 16
        self.asset_key = "enemies/drone_scout"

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
                color=COLOR_YELLOW, bullet_style="needle", color_name="yellow"
            ))
            sound_manager.play('enemy_shoot')

        if self.y > PLAY_AREA_HEIGHT + 30 or self.x < -40 or self.x > PLAY_AREA_WIDTH + 40:
            self.active = False

class AssaultCruiser(BaseEnemy):
    """Armored mid-size warship firing 5-way spreading fan salvos."""
    def __init__(self, x, y):
        super().__init__(x, y, max_health=120, score_val=480)
        self.color = COLOR_NEON_PINK
        self.radius = 24
        self.target_y = random.uniform(90, 220)
        self.fire_timer = 0.9
        self.asset_key = "enemies/assault_cruiser"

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
                    self.x, self.y + 14,
                    math.cos(ang) * spd, math.sin(ang) * spd,
                    color=COLOR_NEON_PINK, radius=5, bullet_style="orb", color_name="pink"
                ))
            sound_manager.play('enemy_shoot')

        if self.elapsed > 22.0:
            self.y += 2.8 * (dt * 60)
            if self.y > PLAY_AREA_HEIGHT + 40:
                self.active = False

class LaserSniper(BaseEnemy):
    """Telegraphs a charging laser beam with warning sights, then fires high-velocity piercing bursts."""
    def __init__(self, x, y):
        super().__init__(x, y, max_health=70, score_val=380)
        self.color = COLOR_ORANGE
        self.radius = 20
        self.charge_time = 0.0
        self.charge_duration = 1.4
        self.laser_aim_x = x
        self.laser_aim_y = PLAY_AREA_HEIGHT
        self.asset_key = "enemies/laser_sniper"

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
                    self.x, self.y + 10,
                    math.cos(angle) * spd, math.sin(angle) * spd,
                    color=COLOR_ORANGE, radius=5, bullet_style="needle", color_name="orange"
                ))
            sound_manager.play('enemy_shoot')

        if self.elapsed > 24.0:
            self.y -= 2.0 * (dt * 60)
            if self.y < -40:
                self.active = False

    def draw(self, surface):
        if not self.active:
            return
        cx, cy = int(self.x), int(self.y)

        # Telegraph laser line with charging intensity
        if self.charge_time < self.charge_duration:
            prog = self.charge_time / self.charge_duration
            t_alpha = int(210 * prog)
            line_surf = pygame.Surface((PLAY_AREA_WIDTH, PLAY_AREA_HEIGHT), pygame.SRCALPHA)
            line_col = (255, 60, 40, t_alpha) if prog > 0.75 else (255, 140, 40, t_alpha)
            pygame.draw.line(line_surf, line_col, (cx, cy), (int(self.laser_aim_x), int(self.laser_aim_y)), 2 if prog > 0.75 else 1)
            surface.blit(line_surf, (0, 0), special_flags=pygame.BLEND_ADD)

        super().draw(surface)

class DanmakuOrb(BaseEnemy):
    """Spins in space emitting rotating flower spiral Danmaku patterns."""
    def __init__(self, x, y):
        super().__init__(x, y, max_health=95, score_val=420)
        self.color = COLOR_PURPLE
        self.radius = 22
        self.spiral_angle = 0.0
        self.fire_timer = 0.0
        self.asset_key = "enemies/danmaku_orb"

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
                    color=COLOR_PURPLE, radius=4, bullet_style="orb", color_name="purple"
                ))

        if self.y > PLAY_AREA_HEIGHT + 40:
            self.active = False

class EliteInterceptor(BaseEnemy):
    """High-threat command gunship that hovers, fires sweeping spread salvos, and drops high-tier repair nanites."""
    def __init__(self, x, y):
        super().__init__(x, y, max_health=220, score_val=1200)
        self.color = COLOR_EMERALD
        self.radius = 28
        self.target_y = random.uniform(80, 160)
        self.spread_timer = 0.0
        self.asset_key = "enemies/elite_interceptor"

    def spawn_drops(self, drops_list):
        drops_list.append(DropItem(self.x, self.y, item_type="heal", value=40))
        drops_list.append(DropItem(self.x - 18, self.y, item_type="hyper", value=1))
        drops_list.append(DropItem(self.x + 18, self.y, item_type="score", value=3500))

    def update(self, dt, player, enemy_bullets, sound_manager, bullet_speed_scale=1.0, fire_rate_scale=1.0):
        super().update(dt, player, enemy_bullets, sound_manager, bullet_speed_scale, fire_rate_scale)
        if self.y < self.target_y:
            self.y += 2.0 * (dt * 60)
        else:
            self.x = PLAY_AREA_WIDTH / 2 + math.sin(self.elapsed * 1.8) * 160

        self.spread_timer += dt * fire_rate_scale
        if self.spread_timer >= 1.1:
            self.spread_timer = 0.0
            sound_manager.play('enemy_shoot')
            base_ang = math.atan2(player.y - self.y, player.x - self.x)
            for i in range(-2, 3):
                ang = base_ang + i * 0.22
                spd = 4.2 * bullet_speed_scale
                enemy_bullets.append(EnemyBullet(
                    self.x, self.y + 16,
                    math.cos(ang) * spd, math.sin(ang) * spd,
                    color=COLOR_EMERALD, radius=5, bullet_style="orb", color_name="emerald"
                ))

        if self.elapsed > 26.0:
            self.y += 2.5 * (dt * 60)
            if self.y > PLAY_AREA_HEIGHT + 50:
                self.active = False

class BarrierDestroyer(BaseEnemy):
    """Heavy mechanoid fortress mid-boss with twin gatling flak cannons and rotating kinetic shield plates."""
    def __init__(self, x, y):
        super().__init__(x, y, max_health=450, score_val=3000)
        self.color = COLOR_RED
        self.radius = 32
        self.target_y = 120
        self.flak_timer = 0.0
        self.ring_timer = 0.0
        self.barrier_angle = 0.0
        self.asset_key = "enemies/barrier_destroyer"

    def spawn_drops(self, drops_list):
        drops_list.append(DropItem(self.x - 25, self.y, item_type="heal", value=50))
        drops_list.append(DropItem(self.x, self.y, item_type="power", value=1))
        drops_list.append(DropItem(self.x + 25, self.y, item_type="bomb", value=1))
        for _ in range(6):
            drops_list.append(DropItem(self.x + random.uniform(-30, 30), self.y + random.uniform(-20, 20), item_type="score", value=1500))

    def on_death(self, vfx_manager, sound_manager):
        sound_manager.play('big_boom')
        vfx_manager.spawn_explosion(self.x, self.y, size=1.8, color=COLOR_RED)
        vfx_manager.add_trauma(0.5)

    def update(self, dt, player, enemy_bullets, sound_manager, bullet_speed_scale=1.0, fire_rate_scale=1.0):
        super().update(dt, player, enemy_bullets, sound_manager, bullet_speed_scale, fire_rate_scale)
        self.barrier_angle += 2.5 * dt

        if self.y < self.target_y:
            self.y += 1.6 * (dt * 60)
        else:
            self.x = PLAY_AREA_WIDTH / 2 + math.sin(self.elapsed * 1.1) * 120

        # Pattern 1: Rapid Twin Gatling Flak
        self.flak_timer += dt * fire_rate_scale
        if self.flak_timer >= 0.28 and self.y >= self.target_y:
            self.flak_timer = 0.0
            for side in [-20, 20]:
                aim_angle = math.atan2(player.y - (self.y + 16), player.x - (self.x + side))
                spd = 4.8 * bullet_speed_scale
                enemy_bullets.append(EnemyBullet(
                    self.x + side, self.y + 16,
                    math.cos(aim_angle) * spd, math.sin(aim_angle) * spd,
                    color=COLOR_GOLD, radius=4, bullet_style="needle", color_name="gold"
                ))

        # Pattern 2: 12-way Expanding Kinetic Ring
        self.ring_timer += dt * fire_rate_scale
        if self.ring_timer >= 2.2 and self.y >= self.target_y:
            self.ring_timer = 0.0
            sound_manager.play('enemy_shoot')
            for i in range(12):
                ang = self.barrier_angle + i * (math.pi / 6)
                spd = 3.6 * bullet_speed_scale
                enemy_bullets.append(EnemyBullet(
                    self.x, self.y + 10,
                    math.cos(ang) * spd, math.sin(ang) * spd,
                    color=COLOR_RED, radius=5, bullet_style="orb", color_name="red"
                ))

    def draw(self, surface):
        if not self.active:
            return
        cx, cy = int(self.x), int(self.y)

        # Draw Rotating Kinetic Barrier Plates
        for i in range(3):
            b_ang = self.barrier_angle + i * (2 * math.pi / 3)
            px = cx + math.cos(b_ang) * 44
            py = cy + math.sin(b_ang) * 36
            pygame.draw.circle(surface, COLOR_RED, (int(px), int(py)), 6)
            pygame.draw.circle(surface, COLOR_WHITE, (int(px), int(py)), 2)

        super().draw(surface)
