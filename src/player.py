"""
Player Entity System 2.0
Implements player ships (Valkyrie, Phantom, Titan, Solaris), satellite wingmen drones,
Hyper Drive Overdrive, Focus Mode precision hitbox, Grazing, Auto-Bomb Rescue,
Hexagonal kinetic forcefields, and Afterimage Dashing with crisp sprite rendering.
"""
import math
import random
import pygame
from src.config import (
    PLAY_AREA_WIDTH, PLAY_AREA_HEIGHT, SHIP_TYPES,
    COLOR_CYAN, COLOR_CYAN_GLOW, COLOR_NEON_PINK, COLOR_YELLOW, COLOR_WHITE,
    COLOR_BLUE, COLOR_GREEN, COLOR_PURPLE, COLOR_ORANGE, COLOR_GOLD, COLOR_EMERALD
)
from src.weapons import PlayerBullet, HomingMissile, NovaBomb
from src.vfx import HexForceField, GlowCache
from src.assets import AssetManager

class WingmanDrone:
    """Escort combat drone that flanks the player ship and fires in synchrony."""
    def __init__(self, index, total):
        self.index = index
        self.total = total
        self.x = 0
        self.y = 0
        self.angle = (index / max(1, total)) * math.pi * 2
        self.radius = 5

    def update(self, dt, player_x, player_y, is_focusing):
        self.angle += 3.5 * dt
        if is_focusing:
            # Snap close to ship in forward firing column
            spread = 18 if self.total <= 2 else 24
            offset_x = (self.index - (self.total - 1) / 2) * spread
            target_x = player_x + offset_x
            target_y = player_y - 18
        else:
            # Orbiting or wide flank
            orbit_r = 34
            target_x = player_x + math.cos(self.angle + self.index * 1.5) * orbit_r
            target_y = player_y + math.sin(self.angle + self.index * 1.5) * (orbit_r * 0.6)

        self.x += (target_x - self.x) * 12.0 * dt
        self.y += (target_y - self.y) * 12.0 * dt

    def draw(self, surface, color):
        cx, cy = int(self.x), int(self.y)
        am = AssetManager.get_instance()
        sprite = am.get("ships/drone")

        glow_surf = GlowCache.get_glow_surf(10, color, alpha=100)
        surface.blit(glow_surf, (cx - 10, cy - 10), special_flags=pygame.BLEND_ADD)

        if sprite:
            surface.blit(sprite, (cx - sprite.get_width() // 2, cy - sprite.get_height() // 2))
        else:
            pygame.draw.circle(surface, color, (cx, cy), self.radius)
            pygame.draw.circle(surface, COLOR_WHITE, (cx, cy), max(1, self.radius - 2))

class Player:
    def __init__(self, ship_key="VALKYRIE", difficulty_config=None):
        self.ship_key = ship_key
        self.config = SHIP_TYPES.get(ship_key, SHIP_TYPES["VALKYRIE"])
        self.diff_cfg = difficulty_config or {}

        self.x = PLAY_AREA_WIDTH / 2
        self.y = PLAY_AREA_HEIGHT - 120
        self.base_speed = self.config["speed"]
        self.focus_speed = self.config["focus_speed"]

        # Health & Shields
        hp_mult = self.diff_cfg.get("player_hp_mult", 1.0)
        self.max_health = int(self.config["health"] * hp_mult)
        self.health = self.max_health

        self.max_shields = self.config["shields"]
        self.shields = self.max_shields
        self.shield_regen_delay = self.diff_cfg.get("shield_delay", 3.0)
        self.shield_regen_rate = self.diff_cfg.get("shield_regen_rate", 15.0)
        self.shield_regen_timer = 0.0
        self.shield_impact_timer = 0.0

        # Bombs
        self.bombs = self.config["bombs"]
        self.max_bombs = 6
        self.auto_bomb_rescue = self.diff_cfg.get("auto_bomb_rescue", False)

        # Hitbox radii
        self.hitbox_radius = 4.0
        graze_mult = self.diff_cfg.get("graze_radius_mult", 1.0)
        self.graze_radius = 26.0 * graze_mult

        # Power & Weapon Systems
        self.power_level = 1
        self.max_power_level = 5
        self.fire_timer = 0.0
        self.missile_timer = 0.0
        self.drone_fire_timer = 0.0

        # Hyper Drive Meter (0.0 to 100.0)
        self.hyper_gauge = 0.0
        self.max_hyper_gauge = 100.0
        self.hyper_timer = 0.0

        # Invulnerability & Dash
        self.invulnerable_timer = 2.0
        self.dash_timer = 0.0
        self.dash_cooldown = 0.0
        self.dash_vx = 0.0
        self.dash_vy = 0.0

        # Visuals & Drones
        self.tilt = 0.0
        self.primary_color = self.config["primary_color"]
        self.accent_color = self.config["accent_color"]
        self.afterimages = []

        # Initialize Wingmen Drones
        num_drones = self.config.get("drones", 2)
        self.drones = [WingmanDrone(i, num_drones) for i in range(num_drones)]

        # Titan Aegis Orbit Drone
        self.aegis_angle = 0.0

        # Training Assist Toggles
        self.god_mode = False
        self.infinite_bombs = False
        self.infinite_hyper = False

    @property
    def is_focusing(self):
        keys = pygame.key.get_pressed()
        return keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]

    @property
    def is_invulnerable(self):
        return self.god_mode or self.invulnerable_timer > 0 or self.dash_timer > 0

    @property
    def is_hyper(self):
        return self.infinite_hyper or self.hyper_timer > 0

    def add_hyper_energy(self, amount):
        if not self.is_hyper:
            self.hyper_gauge = min(self.max_hyper_gauge, self.hyper_gauge + amount)

    def activate_hyper_drive(self, sound_manager, vfx_manager):
        if self.hyper_gauge >= 100.0 or self.infinite_hyper:
            self.hyper_gauge = 0.0
            self.hyper_timer = 8.5
            self.invulnerable_timer = 1.5
            sound_manager.play('hyper')
            vfx_manager.spawn_hyper_burst(self.x, self.y)
            vfx_manager.trigger_flash(COLOR_GOLD, 210)
            vfx_manager.add_trauma(0.5)
            vfx_manager.add_floating_text("★ HYPER DRIVE OVERLOAD! ★", self.x - 100, self.y - 40, color=COLOR_GOLD, is_crit=True)
            return True
        return False

    def trigger_dash(self, dir_x, dir_y, sound_manager, vfx_manager):
        if self.dash_cooldown <= 0 and (dir_x != 0 or dir_y != 0):
            mag = math.hypot(dir_x, dir_y)
            if mag > 0:
                self.dash_vx = (dir_x / mag) * 17.5
                self.dash_vy = (dir_y / mag) * 17.5
                self.dash_timer = 0.24
                self.dash_cooldown = 1.0
                sound_manager.play('dash')
                vfx_manager.spawn_graze_burst(self.x, self.y)

    def trigger_bomb(self, sound_manager, vfx_manager):
        if self.bombs > 0 or self.infinite_bombs:
            if not self.infinite_bombs:
                self.bombs -= 1
            self.invulnerable_timer = 3.2
            sound_manager.play('bomb')
            vfx_manager.trigger_flash((200, 245, 255), 230)
            vfx_manager.add_trauma(0.65)
            vfx_manager.add_floating_text("NOVA SUPER BOMB!", self.x - 70, self.y - 30, color=COLOR_CYAN, is_crit=True)
            return NovaBomb(self.x, self.y)
        return None

    def take_damage(self, amount, sound_manager, vfx_manager):
        if self.is_invulnerable:
            return False, None

        # Check Auto-Bomb Rescue if health would be fatal or low in Cadet mode
        if self.auto_bomb_rescue and (self.bombs > 0 or self.infinite_bombs) and (self.health <= amount * 1.5):
            bomb = self.trigger_bomb(sound_manager, vfx_manager)
            vfx_manager.add_floating_text("AUTO-BOMB RESCUE!", self.x - 70, self.y - 50, color=COLOR_GREEN, is_crit=True)
            return False, bomb

        vfx_manager.trigger_hitstop(6)
        vfx_manager.add_trauma(0.45)
        sound_manager.play('hit')
        self.shield_impact_timer = 0.35

        # Shield absorbs damage first
        if self.shields > 0:
            self.shields -= amount
            if self.shields < 0:
                self.health += self.shields
                self.shields = 0
        else:
            self.health -= amount

        self.shield_regen_timer = self.shield_regen_delay
        self.invulnerable_timer = 1.8

        if self.power_level > 1 and random.random() < 0.35:
            self.power_level = max(1, self.power_level - 1)

        return self.health <= 0, None

    def add_power(self, amount=1):
        self.power_level = min(self.max_power_level, self.power_level + amount)

    def add_shield(self, amount=25):
        self.shields = min(self.max_shields, self.shields + amount)

    def add_health(self, amount=30):
        self.health = min(self.max_health, self.health + amount)

    def add_bomb(self):
        self.bombs = min(self.max_bombs, self.bombs + 1)

    def update(self, dt, keys, sound_manager, vfx_manager, bullets, missiles, enemies):
        if self.invulnerable_timer > 0:
            self.invulnerable_timer -= dt
        if self.dash_timer > 0:
            self.dash_timer -= dt
        if self.dash_cooldown > 0:
            self.dash_cooldown -= dt
        if self.hyper_timer > 0:
            self.hyper_timer -= dt
        if self.shield_impact_timer > 0:
            self.shield_impact_timer -= dt

        # Passive shield recharge
        if self.shield_regen_timer > 0:
            self.shield_regen_timer -= dt
        else:
            if self.shields < self.max_shields:
                self.shields = min(self.max_shields, self.shields + self.shield_regen_rate * dt)

        # Movement Input
        dx, dy = 0.0, 0.0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= 1.0
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += 1.0
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= 1.0
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += 1.0

        # Dash Input
        if (keys[pygame.K_c] or keys[pygame.K_LCTRL]) and self.dash_cooldown <= 0 and (dx != 0 or dy != 0):
            self.trigger_dash(dx, dy, sound_manager, vfx_manager)

        # Hyper Drive Activation Input
        if keys[pygame.K_v] and self.hyper_gauge >= 100.0 and not self.is_hyper:
            self.activate_hyper_drive(sound_manager, vfx_manager)

        # Apply Speed
        if self.dash_timer > 0:
            self.x += self.dash_vx * (dt * 60)
            self.y += self.dash_vy * (dt * 60)
        else:
            current_speed = self.focus_speed if self.is_focusing else self.base_speed
            if self.is_hyper:
                current_speed *= 1.25

            if dx != 0 and dy != 0:
                dx *= 0.7071
                dy *= 0.7071

            self.x += dx * current_speed * (dt * 60)
            self.y += dy * current_speed * (dt * 60)

        # Banking tilt
        target_tilt = dx * 18.0
        self.tilt += (target_tilt - self.tilt) * 11.0 * dt

        # Screen bounds
        margin = 20
        self.x = max(margin, min(PLAY_AREA_WIDTH - margin, self.x))
        self.y = max(margin, min(PLAY_AREA_HEIGHT - margin, self.y))

        # Afterimages
        if self.dash_timer > 0 or self.is_hyper:
            self.afterimages.append({
                'x': self.x, 'y': self.y, 'tilt': self.tilt,
                'life': 0.20, 'max_life': 0.20,
                'color': COLOR_GOLD if self.is_hyper else self.primary_color
            })

        for img in self.afterimages:
            img['life'] -= dt
        self.afterimages = [img for img in self.afterimages if img['life'] > 0]

        # Update Wingmen Drones
        for drone in self.drones:
            drone.update(dt, self.x, self.y, self.is_focusing)

        # Titan Aegis Drone rotation
        if self.ship_key == "TITAN":
            self.aegis_angle += 3.8 * dt

        # Firing Logic
        is_firing = keys[pygame.K_z] or keys[pygame.K_j] or pygame.mouse.get_pressed()[0] or keys[pygame.K_SPACE]
        fire_rate = 0.07 if not self.is_hyper else 0.032
        if self.ship_key == "PHANTOM":
            fire_rate = 0.055 if not self.is_hyper else 0.026
        elif self.ship_key == "TITAN":
            fire_rate = 0.065 if not self.is_hyper else 0.030

        self.fire_timer += dt
        if is_firing and self.fire_timer >= fire_rate:
            self.fire_timer = 0.0
            self._shoot_primary(bullets, sound_manager)

        # Drones Auto-Fire
        self.drone_fire_timer += dt
        if is_firing and self.drone_fire_timer >= (0.16 if not self.is_hyper else 0.08) and len(self.drones) > 0:
            self.drone_fire_timer = 0.0
            self._shoot_drones(bullets, sound_manager)

        # Homing Missiles
        self.missile_timer += dt
        missile_interval = 0.40 if self.ship_key == "VALKYRIE" else 0.70
        if is_firing and self.missile_timer >= missile_interval and self.power_level >= 2:
            self.missile_timer = 0.0
            self._shoot_missiles(missiles, enemies)

    def _shoot_primary(self, bullets, sound_manager):
        lvl = self.power_level
        is_h = self.is_hyper

        if self.ship_key == "VALKYRIE":
            sound_manager.play('shoot')
            if lvl == 1:
                bullets.append(PlayerBullet(self.x, self.y - 16, 0, -19, damage=15, color=COLOR_CYAN, is_hyper=is_h))
            elif lvl == 2:
                bullets.append(PlayerBullet(self.x - 9, self.y - 14, -0.8, -19, damage=13, color=COLOR_CYAN, is_hyper=is_h))
                bullets.append(PlayerBullet(self.x + 9, self.y - 14, 0.8, -19, damage=13, color=COLOR_CYAN, is_hyper=is_h))
            elif lvl == 3:
                bullets.append(PlayerBullet(self.x, self.y - 16, 0, -19, damage=15, color=COLOR_CYAN, is_hyper=is_h))
                bullets.append(PlayerBullet(self.x - 14, self.y - 10, -2.4, -18, damage=12, color=COLOR_BLUE, is_hyper=is_h))
                bullets.append(PlayerBullet(self.x + 14, self.y - 10, 2.4, -18, damage=12, color=COLOR_BLUE, is_hyper=is_h))
            elif lvl >= 4:
                spread = 3.6 if not self.is_focusing else 1.2
                bullets.append(PlayerBullet(self.x - 7, self.y - 16, 0, -20, damage=16, color=COLOR_CYAN, is_hyper=is_h))
                bullets.append(PlayerBullet(self.x + 7, self.y - 16, 0, -20, damage=16, color=COLOR_CYAN, is_hyper=is_h))
                bullets.append(PlayerBullet(self.x - 18, self.y - 10, -spread, -18, damage=13, color=COLOR_BLUE, is_hyper=is_h))
                bullets.append(PlayerBullet(self.x + 18, self.y - 10, spread, -18, damage=13, color=COLOR_BLUE, is_hyper=is_h))
                if lvl >= 5:
                    bullets.append(PlayerBullet(self.x - 24, self.y - 6, -spread * 1.8, -17, damage=11, color=COLOR_CYAN_GLOW, is_hyper=is_h))
                    bullets.append(PlayerBullet(self.x + 24, self.y - 6, spread * 1.8, -17, damage=11, color=COLOR_CYAN_GLOW, is_hyper=is_h))

        elif self.ship_key == "PHANTOM":
            sound_manager.play('shoot')
            laser_dmg = 20 + lvl * 6
            if lvl < 3:
                bullets.append(PlayerBullet(self.x, self.y - 20, 0, -24, damage=laser_dmg, bullet_type="laser", color=COLOR_NEON_PINK, pierce=2, is_hyper=is_h))
            else:
                bullets.append(PlayerBullet(self.x - 9, self.y - 20, 0, -25, damage=laser_dmg, bullet_type="laser", color=COLOR_NEON_PINK, pierce=3, is_hyper=is_h))
                bullets.append(PlayerBullet(self.x + 9, self.y - 20, 0, -25, damage=laser_dmg, bullet_type="laser", color=COLOR_NEON_PINK, pierce=3, is_hyper=is_h))
                if lvl >= 4:
                    bullets.append(PlayerBullet(self.x - 20, self.y - 14, -1.8, -21, damage=14, bullet_type="plasma", color=COLOR_PURPLE, is_hyper=is_h))
                    bullets.append(PlayerBullet(self.x + 20, self.y - 14, 1.8, -21, damage=14, bullet_type="plasma", color=COLOR_PURPLE, is_hyper=is_h))

        elif self.ship_key == "TITAN":
            sound_manager.play('heavy_shoot')
            dmg = 17 + lvl * 4
            bullets.append(PlayerBullet(self.x - 11, self.y - 16, 0, -18, damage=dmg, bullet_type="vulcan", color=COLOR_YELLOW, is_hyper=is_h))
            bullets.append(PlayerBullet(self.x + 11, self.y - 16, 0, -18, damage=dmg, bullet_type="vulcan", color=COLOR_YELLOW, is_hyper=is_h))
            if lvl >= 3:
                bullets.append(PlayerBullet(self.x - 22, self.y - 10, -2.0, -17, damage=dmg * 0.85, bullet_type="vulcan", color=COLOR_ORANGE, is_hyper=is_h))
                bullets.append(PlayerBullet(self.x + 22, self.y - 10, 2.0, -17, damage=dmg * 0.85, bullet_type="vulcan", color=COLOR_ORANGE, is_hyper=is_h))

        elif self.ship_key == "SOLARIS":
            sound_manager.play('wave_laser')
            dmg = 16 + lvl * 5
            bullets.append(PlayerBullet(self.x, self.y - 18, 0, -20, damage=dmg, bullet_type="wave", color=COLOR_GREEN, is_hyper=is_h))
            if lvl >= 2:
                bullets.append(PlayerBullet(self.x - 15, self.y - 12, -1.5, -19, damage=dmg * 0.7, bullet_type="wave", color=COLOR_EMERALD, is_hyper=is_h))
                bullets.append(PlayerBullet(self.x + 15, self.y - 12, 1.5, -19, damage=dmg * 0.7, bullet_type="wave", color=COLOR_EMERALD, is_hyper=is_h))

    def _shoot_drones(self, bullets, sound_manager):
        sound_manager.play('drone_shoot')
        for drone in self.drones:
            bullets.append(PlayerBullet(drone.x, drone.y - 8, 0, -20, damage=10, bullet_type="drone", color=self.accent_color, is_hyper=self.is_hyper))

    def _shoot_missiles(self, missiles, enemies):
        missiles.append(HomingMissile(self.x - 18, self.y - 6, color=COLOR_YELLOW))
        missiles.append(HomingMissile(self.x + 18, self.y - 6, color=COLOR_YELLOW))

    def draw(self, surface):
        # Draw Afterimages
        for img in self.afterimages:
            alpha = int(140 * (img['life'] / img['max_life']))
            self._draw_ship_shape(surface, img['x'], img['y'], img['tilt'], img['color'], alpha=alpha)

        # Draw Wingmen Drones
        for drone in self.drones:
            drone.draw(surface, COLOR_GOLD if self.is_hyper else self.accent_color)

        # Draw Ship if not blinking on hit
        if self.invulnerable_timer > 0 and int(self.invulnerable_timer * 18) % 2 == 0:
            pass
        else:
            self._draw_ship_shape(surface, self.x, self.y, self.tilt, COLOR_GOLD if self.is_hyper else self.primary_color, alpha=255)

        # Titan Aegis Shield Drone
        if self.ship_key == "TITAN":
            d_x = self.x + math.cos(self.aegis_angle) * 36
            d_y = self.y + math.sin(self.aegis_angle) * 28
            am = AssetManager.get_instance()
            aegis_sprite = am.get("ships/aegis")
            glow_surf = GlowCache.get_glow_surf(12, COLOR_YELLOW, alpha=130)
            surface.blit(glow_surf, (int(d_x - 12), int(d_y - 12)), special_flags=pygame.BLEND_ADD)
            if aegis_sprite:
                surface.blit(aegis_sprite, (int(d_x - aegis_sprite.get_width() // 2), int(d_y - aegis_sprite.get_height() // 2)))
            else:
                pygame.draw.circle(surface, COLOR_YELLOW, (int(d_x), int(d_y)), 6)
                pygame.draw.circle(surface, COLOR_WHITE, (int(d_x), int(d_y)), 3)

        # Draw Hexagonal Energy Forcefield Barrier
        if self.shields > 0:
            HexForceField.draw_shield(
                surface, self.x, self.y, radius=32,
                color=COLOR_CYAN,
                health_ratio=self.shields / self.max_shields,
                impact_timer=self.shield_impact_timer
            )

        # Focus Mode Visual: Precision glowing core & Graze Ring
        if self.is_focusing:
            h_surf = pygame.Surface((64, 64), pygame.SRCALPHA)
            pygame.draw.circle(h_surf, (255, 40, 130, 160), (32, 32), int(self.graze_radius), 1)
            pygame.draw.circle(h_surf, (255, 255, 255, 240), (32, 32), int(self.hitbox_radius))
            pygame.draw.circle(h_surf, (255, 40, 70, 255), (32, 32), int(self.hitbox_radius - 1))
            surface.blit(h_surf, (int(self.x - 32), int(self.y - 32)))

    def _draw_ship_shape(self, surface, x, y, tilt, primary_color, alpha=255):
        cx, cy = int(x), int(y)

        # Animated Thruster Plume
        plume_h = random.randint(12, 22) if not self.is_hyper else random.randint(22, 36)
        plume_surf = pygame.Surface((20, plume_h + 6), pygame.SRCALPHA)
        p_col = (0, 240, 255, min(255, alpha)) if not self.is_hyper else (255, 160, 30, min(255, alpha))
        pygame.draw.polygon(plume_surf, p_col, [(4, 0), (16, 0), (10, plume_h)])
        surface.blit(plume_surf, (cx - 10, cy + 14), special_flags=pygame.BLEND_ADD)

        # Render Ship Sprite
        am = AssetManager.get_instance()
        sprite_key = f"ships/{self.ship_key.lower()}"
        sprite = am.get(sprite_key)

        if sprite:
            if alpha < 255:
                s_copy = sprite.copy()
                s_copy.set_alpha(alpha)
                surface.blit(s_copy, (cx - s_copy.get_width() // 2, cy - s_copy.get_height() // 2))
            else:
                surface.blit(sprite, (cx - sprite.get_width() // 2, cy - sprite.get_height() // 2))
        else:
            # Procedural Hull Fallback
            bank = tilt * 0.4
            pts = [
                (cx, cy - 22), (cx + 20 + bank, cy + 14), (cx + 12, cy + 18),
                (cx + 6, cy + 11), (cx - 6, cy + 11), (cx - 12, cy + 18),
                (cx - 20 + bank, cy + 14),
            ]
            ship_surf = pygame.Surface((64, 64), pygame.SRCALPHA)
            local_pts = [(p[0] - cx + 32, p[1] - cy + 32) for p in pts]
            r, g, b = primary_color[:3]
            pygame.draw.polygon(ship_surf, (16, 20, 34, alpha), local_pts)
            pygame.draw.polygon(ship_surf, (r, g, b, alpha), local_pts, 2)
            pygame.draw.ellipse(ship_surf, (245, 252, 255, alpha), (29, 21, 6, 14))
            surface.blit(ship_surf, (cx - 32, cy - 32))
