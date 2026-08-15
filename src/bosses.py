"""
Multi-Phase Boss Battles & Complex Danmaku Choreography 2.0
Features the ASTRAL DREADNOUGHT // AETHEL-01 with multi-stage phase transitions,
crisp multi-part sprite rendering, animated quantum reactor core, tracking flak turrets,
and difficulty-scaled bullet patterns.
"""
import math
import random
import pygame
from src.config import (
    PLAY_AREA_WIDTH, PLAY_AREA_HEIGHT, COLOR_CYAN, COLOR_NEON_PINK,
    COLOR_YELLOW, COLOR_RED, COLOR_PURPLE, COLOR_WHITE, COLOR_ORANGE, COLOR_GOLD, COLOR_GREEN
)
from src.weapons import EnemyBullet
from src.drops import DropItem
from src.vfx import GlowCache
from src.assets import AssetManager

class AstralDreadnought:
    def __init__(self, x=PLAY_AREA_WIDTH / 2, y=-140, start_phase=1):
        self.name = "ASTRAL DREADNOUGHT // AETHEL-01"
        self.x = x
        self.y = y
        self.target_y = 140
        self.radius = 64
        self.active = True
        self.is_boss = True

        # Multi-Phase Health System
        self.max_phases = 3
        self.current_phase = start_phase
        self.phase_max_health = 1600
        self.phase_health = self.phase_max_health
        self.total_max_health = self.phase_max_health * self.max_phases

        # States & Timers
        self.elapsed = 0.0
        self.phase_timer = 0.0
        self.attack_timer = 0.0
        self.sub_attack_timer = 0.0
        self.hit_flash_timer = 0.0
        self.is_invulnerable = True
        self.transition_timer = 2.4
        self.core_rotation = 0.0

        # Patterns
        self.spiral_angle = 0.0

    @property
    def total_health(self):
        return (self.max_phases - self.current_phase) * self.phase_max_health + self.phase_health

    @property
    def health_percentage(self):
        return max(0.0, min(1.0, self.phase_health / self.phase_max_health))

    def take_damage(self, amount, vfx_manager, sound_manager):
        if self.is_invulnerable or not self.active:
            return False

        self.phase_health -= amount
        self.hit_flash_timer = 0.06
        vfx_manager.spawn_laser_sparks(
            self.x + random.uniform(-40, 40),
            self.y + random.uniform(-20, 20),
            random.uniform(0, math.pi * 2),
            color=COLOR_RED
        )

        if self.phase_health <= 0:
            return self._advance_phase(vfx_manager, sound_manager)

        return False

    def _advance_phase(self, vfx_manager, sound_manager):
        vfx_manager.trigger_hitstop(12)
        vfx_manager.spawn_explosion(self.x, self.y, size=2.6, color=COLOR_RED)
        vfx_manager.trigger_flash((255, 110, 110), 220)
        sound_manager.play('big_boom')

        if self.current_phase < self.max_phases:
            self.current_phase += 1
            self.phase_health = self.phase_max_health
            self.is_invulnerable = True
            self.transition_timer = 2.0
            self.phase_timer = 0.0
            sound_manager.play('alarm')
            vfx_manager.add_floating_text(f"PHASE {self.current_phase} ENGAGED!", self.x - 90, self.y - 70, color=COLOR_RED, is_crit=True)
            return False
        else:
            self.active = False
            self.on_death(vfx_manager, sound_manager)
            return True

    def on_death(self, vfx_manager, sound_manager):
        sound_manager.play('big_boom')
        vfx_manager.trigger_flash((255, 255, 255), 255)
        vfx_manager.add_trauma(1.0)
        for _ in range(12):
            ox = random.uniform(-75, 75)
            oy = random.uniform(-45, 45)
            vfx_manager.spawn_explosion(self.x + ox, self.y + oy, size=2.4, color=COLOR_GOLD)

    def spawn_drops(self, drops_list):
        for _ in range(16):
            drops_list.append(DropItem(self.x + random.uniform(-60, 60), self.y + random.uniform(-30, 30), item_type="score", value=2500))
        drops_list.append(DropItem(self.x - 30, self.y, item_type="heal", value=50))
        drops_list.append(DropItem(self.x, self.y, item_type="power", value=1))
        drops_list.append(DropItem(self.x + 30, self.y, item_type="bomb", value=1))
        drops_list.append(DropItem(self.x, self.y - 20, item_type="hyper", value=1))

    def update(self, dt, player, enemy_bullets, sound_manager, vfx_manager, bullet_speed_scale=1.0, fire_rate_scale=1.0):
        self.elapsed += dt
        self.phase_timer += dt
        self.core_rotation += 3.2 * dt

        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= dt

        # Intro descent
        if self.y < self.target_y:
            self.y += 1.8 * (dt * 60)
            return

        # Phase transition invulnerability
        if self.transition_timer > 0:
            self.transition_timer -= dt
            if self.transition_timer <= 0:
                self.is_invulnerable = False
            return

        # Hover swaying motion
        self.x = PLAY_AREA_WIDTH / 2 + math.sin(self.elapsed * 0.85) * 140
        self.y = self.target_y + math.cos(self.elapsed * 1.2) * 20

        if self.current_phase == 1:
            self._update_phase_1(dt, player, enemy_bullets, sound_manager, bullet_speed_scale, fire_rate_scale)
        elif self.current_phase == 2:
            self._update_phase_2(dt, player, enemy_bullets, sound_manager, bullet_speed_scale, fire_rate_scale)
        elif self.current_phase == 3:
            self._update_phase_3(dt, player, enemy_bullets, sound_manager, vfx_manager, bullet_speed_scale, fire_rate_scale)

    def _update_phase_1(self, dt, player, enemy_bullets, sound_manager, bullet_speed_scale, fire_rate_scale):
        # Pattern 1: 16-way expanding rings + aimed flank salvos
        self.attack_timer += dt * fire_rate_scale
        if self.attack_timer >= 1.4:
            self.attack_timer = 0.0
            sound_manager.play('enemy_shoot')
            num_bullets = 16
            offset = self.spiral_angle
            self.spiral_angle += 0.26
            for i in range(num_bullets):
                ang = offset + (i * 2 * math.pi / num_bullets)
                spd = 3.5 * bullet_speed_scale
                enemy_bullets.append(EnemyBullet(
                    self.x, self.y + 20,
                    math.cos(ang) * spd, math.sin(ang) * spd,
                    color=COLOR_CYAN, radius=5, bullet_style="orb", color_name="cyan"
                ))

        self.sub_attack_timer += dt * fire_rate_scale
        if self.sub_attack_timer >= 0.32:
            self.sub_attack_timer = 0.0
            for side in [-50, 50]:
                aim_angle = math.atan2(player.y - (self.y + 10), player.x - (self.x + side))
                spd = 4.8 * bullet_speed_scale
                enemy_bullets.append(EnemyBullet(
                    self.x + side, self.y + 10,
                    math.cos(aim_angle) * spd, math.sin(aim_angle) * spd,
                    color=COLOR_YELLOW, radius=4, bullet_style="needle", color_name="yellow"
                ))

    def _update_phase_2(self, dt, player, enemy_bullets, sound_manager, bullet_speed_scale, fire_rate_scale):
        # Pattern 2: Quad-arm blossom flower vortex + heavy plasma orbs
        self.attack_timer += dt * fire_rate_scale
        self.spiral_angle += 3.4 * dt
        if self.attack_timer >= 0.09:
            self.attack_timer = 0.0
            for arm in range(4):
                ang = self.spiral_angle + arm * (math.pi / 2)
                spd = 3.6 * bullet_speed_scale
                enemy_bullets.append(EnemyBullet(
                    self.x, self.y + 12,
                    math.cos(ang) * spd, math.sin(ang) * spd,
                    color=COLOR_NEON_PINK, radius=4, bullet_style="orb", color_name="pink"
                ))

        self.sub_attack_timer += dt * fire_rate_scale
        if self.sub_attack_timer >= 1.7:
            self.sub_attack_timer = 0.0
            sound_manager.play('enemy_shoot')
            base_ang = math.atan2(player.y - self.y, player.x - self.x)
            for spread in [-0.28, 0.0, 0.28]:
                ang = base_ang + spread
                spd = 5.2 * bullet_speed_scale
                enemy_bullets.append(EnemyBullet(
                    self.x, self.y + 25,
                    math.cos(ang) * spd, math.sin(ang) * spd,
                    color=COLOR_PURPLE, radius=8, bullet_style="large_orb"
                ))

    def _update_phase_3(self, dt, player, enemy_bullets, sound_manager, vfx_manager, bullet_speed_scale, fire_rate_scale):
        # Pattern 3: Apocalypse Overdrive 6-arm counter-rotating vortex + curtain needles
        self.attack_timer += dt * fire_rate_scale
        self.spiral_angle += 4.2 * dt
        if self.attack_timer >= 0.065:
            self.attack_timer = 0.0
            for arm in range(3):
                ang = self.spiral_angle + arm * (2 * math.pi / 3)
                spd = 4.0 * bullet_speed_scale
                enemy_bullets.append(EnemyBullet(
                    self.x - 22, self.y + 15,
                    math.cos(ang) * spd, math.sin(ang) * spd,
                    color=COLOR_RED, radius=4, bullet_style="orb", color_name="red"
                ))
            for arm in range(3):
                ang = -self.spiral_angle + arm * (2 * math.pi / 3)
                spd = 3.5 * bullet_speed_scale
                enemy_bullets.append(EnemyBullet(
                    self.x + 22, self.y + 15,
                    math.cos(ang) * spd, math.sin(ang) * spd,
                    color=COLOR_ORANGE, radius=4, bullet_style="orb", color_name="orange"
                ))

        self.sub_attack_timer += dt * fire_rate_scale
        if self.sub_attack_timer >= 0.75:
            self.sub_attack_timer = 0.0
            sound_manager.play('enemy_shoot')
            vfx_manager.add_trauma(0.10)
            base_ang = math.atan2(player.y - self.y, player.x - self.x)
            for i in range(-3, 4):
                ang = base_ang + i * 0.12
                spd = 6.0 * bullet_speed_scale
                enemy_bullets.append(EnemyBullet(
                    self.x, self.y + 30,
                    math.cos(ang) * spd, math.sin(ang) * spd,
                    color=COLOR_GOLD, radius=4, bullet_style="needle", color_name="gold"
                ))

    def draw(self, surface):
        cx, cy = int(self.x), int(self.y)
        am = AssetManager.get_instance()
        hull_sprite = am.get("bosses/dreadnought_hull")
        core_sprite = am.get("bosses/dreadnought_core")

        # Hull Sprite Rendering
        if hull_sprite:
            if self.hit_flash_timer > 0:
                flash_surf = hull_sprite.copy()
                flash_surf.fill((255, 255, 255, 210), special_flags=pygame.BLEND_RGB_ADD)
                surface.blit(flash_surf, (cx - hull_sprite.get_width() // 2, cy - hull_sprite.get_height() // 2))
            else:
                surface.blit(hull_sprite, (cx - hull_sprite.get_width() // 2, cy - hull_sprite.get_height() // 2))
        else:
            body_col = COLOR_WHITE if self.hit_flash_timer > 0 else COLOR_CYAN
            pygame.draw.circle(surface, body_col, (cx, cy), self.radius, 3)

        # Rotating Quantum Reactor Core
        if core_sprite:
            deg = math.degrees(self.core_rotation)
            rot_core = pygame.transform.rotate(core_sprite, deg)
            surface.blit(rot_core, (cx - rot_core.get_width() // 2, cy - rot_core.get_height() // 2), special_flags=pygame.BLEND_ADD)
        else:
            pygame.draw.circle(surface, COLOR_RED, (cx, cy), 18, 2)

        # Phase Transition Invulnerability Shield
        if self.is_invulnerable:
            shield_surf = pygame.Surface((200, 160), pygame.SRCALPHA)
            alpha = int(110 + 60 * math.sin(pygame.time.get_ticks() * 0.01))
            pygame.draw.ellipse(shield_surf, (0, 240, 255, alpha), (10, 10, 180, 140), 3)
            surface.blit(shield_surf, (cx - 100, cy - 80), special_flags=pygame.BLEND_ADD)
