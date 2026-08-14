"""
Core Game Engine & Wave Choreographer 2.0
Coordinates gameplay loops, training academy, wave choreography, boss staging,
hit detection, and state transitions.
"""
import math
import random
import pygame
from src.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, PLAY_AREA_WIDTH, PLAY_AREA_HEIGHT,
    PLAY_AREA_X, PLAY_AREA_Y, HUD_X, HUD_WIDTH, SHIP_TYPES, DIFFICULTIES,
    COLOR_BG, COLOR_BG_DARK, COLOR_CYAN, COLOR_CYAN_GLOW, COLOR_GOLD, COLOR_RED,
    COLOR_WHITE, COLOR_YELLOW, COLOR_GREEN, COLOR_PURPLE, COLOR_NEON_PINK,
    COLOR_EMERALD, COLOR_ORANGE, COLOR_BLUE
)
from src.player import Player
from src.weapons import NovaBomb
from src.enemies import DroneScout, AssaultCruiser, LaserSniper, DanmakuOrb, EliteInterceptor
from src.bosses import AstralDreadnought
from src.drops import DropItem
from src.vfx import VFXManager
from src.audio import SoundManager
from src.background import SpaceBackground
from src.ui import HUD, MenuManager, HighScoreManager
from src.training import TrainingDojo

class Game:
    def __init__(self):
        self.state = "MENU"  # "MENU", "PLAYING", "TRAINING", "PAUSED", "GAME_OVER"
        self.vfx = VFXManager()
        self.audio = SoundManager.get_instance()
        self.background = SpaceBackground()
        self.hud = HUD()
        self.menu = MenuManager()
        self.training = TrainingDojo()
        self.high_score = HighScoreManager.load_high_score()
        self.is_new_record = False
        self.player_won = False

        self.current_difficulty = "PILOT"

        # Virtual playfield surface
        self.play_surface = pygame.Surface((PLAY_AREA_WIDTH, PLAY_AREA_HEIGHT))

        # Gameplay Entities
        self.player = None
        self.player_bullets = []
        self.player_missiles = []
        self.enemy_bullets = []
        self.enemies = []
        self.drops = []
        self.active_bombs = []
        self.boss = None

        # Stats & Progression
        self.score = 0
        self.multiplier = 1.0
        self.multiplier_timer = 0.0
        self.graze_count = 0
        self.game_timer = 0.0
        self.wave_timer = 0.0
        self.wave_index = 0
        self.boss_spawned = False

    def start_game(self, ship_key, difficulty="PILOT"):
        self.current_difficulty = difficulty
        diff_cfg = DIFFICULTIES.get(difficulty, DIFFICULTIES["PILOT"])
        self.player = Player(ship_key, difficulty_config=diff_cfg)

        self.player_bullets.clear()
        self.player_missiles.clear()
        self.enemy_bullets.clear()
        self.enemies.clear()
        self.drops.clear()
        self.active_bombs.clear()
        self.boss = None

        self.score = 0
        self.multiplier = 1.0
        self.multiplier_timer = 0.0
        self.graze_count = 0
        self.game_timer = 0.0
        self.wave_timer = 0.0
        self.wave_index = 0
        self.boss_spawned = False
        self.is_new_record = False
        self.player_won = False

        self.state = "PLAYING"
        self.audio.start_track("arcade")

    def start_training(self, ship_key):
        self.current_difficulty = "CADET"
        diff_cfg = DIFFICULTIES["CADET"]
        self.player = Player(ship_key, difficulty_config=diff_cfg)
        self.player.god_mode = self.training.god_mode
        self.player.infinite_bombs = self.training.infinite_bombs

        self.player_bullets.clear()
        self.player_missiles.clear()
        self.enemy_bullets.clear()
        self.enemies.clear()
        self.drops.clear()
        self.active_bombs.clear()
        self.boss = None

        self.score = 0
        self.multiplier = 1.0
        self.multiplier_timer = 0.0
        self.graze_count = 0
        self.game_timer = 0.0
        self.wave_timer = 0.0

        self.state = "TRAINING"
        self.training.reset_drill(self)
        self.audio.start_track("dojo")

    def add_score(self, base_val):
        diff_mult = DIFFICULTIES.get(self.current_difficulty, {}).get("score_mult", 1.0)
        hyper_mult = 2.0 if (self.player and self.player.is_hyper) else 1.0
        earned = int(base_val * self.multiplier * diff_mult * hyper_mult)
        self.score += earned
        return earned

    def update(self, dt):
        hitstop_active = self.vfx.update(dt)

        if self.state == "MENU":
            self.background.update(dt)
            return

        if self.state == "PAUSED":
            return

        if self.state == "GAME_OVER":
            self.background.update(dt)
            return

        if hitstop_active:
            return

        # Training simulation speed scaling
        eff_dt = dt * (self.training.sim_speed if self.state == "TRAINING" else 1.0)

        self.game_timer += eff_dt
        self.wave_timer += eff_dt

        # Multiplier decay
        if self.multiplier > 1.0:
            self.multiplier_timer += eff_dt
            if self.multiplier_timer > 3.5:
                self.multiplier = max(1.0, self.multiplier - 0.4 * eff_dt)

        # Update Background
        is_boss_active = (self.boss is not None and self.boss.active)
        is_hyper_active = (self.player is not None and self.player.is_hyper)
        self.background.update(eff_dt, is_boss=is_boss_active, is_hyper=is_hyper_active)

        # Difficulty speed scales
        diff_cfg = DIFFICULTIES.get(self.current_difficulty, DIFFICULTIES["PILOT"])
        bullet_spd_scale = diff_cfg.get("bullet_speed_mult", 1.0)
        fire_rate_scale = diff_cfg.get("enemy_fire_rate_mult", 1.0)

        # Update Player
        keys = pygame.key.get_pressed()
        self.player.update(eff_dt, keys, self.audio, self.vfx, self.player_bullets, self.player_missiles, self.enemies)

        # Update Active Nova Bombs
        for bomb in self.active_bombs:
            bomb.update(eff_dt)
            for eb in self.enemy_bullets:
                if eb.active:
                    d = math.hypot(eb.x - bomb.x, eb.y - bomb.y)
                    if d < bomb.radius:
                        eb.active = False
                        self.drops.append(DropItem(eb.x, eb.y, item_type="score", value=300))
                        self.vfx.spawn_laser_sparks(eb.x, eb.y, 0, color=COLOR_CYAN)

            for enemy in self.enemies:
                if enemy.active:
                    d = math.hypot(enemy.x - bomb.x, enemy.y - bomb.y)
                    if d < bomb.radius:
                        enemy.take_damage(bomb.damage_per_sec * eff_dt, self.vfx, self.audio)

            if self.boss and self.boss.active:
                d = math.hypot(self.boss.x - bomb.x, self.boss.y - bomb.y)
                if d < bomb.radius:
                    boss_dead = self.boss.take_damage(bomb.damage_per_sec * eff_dt, self.vfx, self.audio)
                    if boss_dead and self.state == "PLAYING":
                        self._on_boss_defeated()

        self.active_bombs = [b for b in self.active_bombs if b.active]

        # Player Bullets update & collision
        for b in self.player_bullets:
            b.update(eff_dt)
            if not b.active:
                continue

            for e in self.enemies:
                if e.active and e.y > 0:
                    dist = math.hypot(e.x - b.x, e.y - b.y)
                    if dist < e.radius + b.radius:
                        is_dead = e.take_damage(b.damage, self.vfx, self.audio)
                        self.vfx.add_floating_text(int(b.damage), b.x, b.y - 10, color=COLOR_WHITE)
                        b.pierce -= 1
                        if b.pierce <= 0:
                            b.active = False
                        if is_dead:
                            pts = self.add_score(e.score_val)
                            self.vfx.add_floating_text(f"+{pts}", e.x, e.y, color=COLOR_GOLD, is_crit=True)
                            self.multiplier = min(8.0, self.multiplier + 0.15)
                            self.multiplier_timer = 0.0
                            self.player.add_hyper_energy(6.0)
                            e.spawn_drops(self.drops)
                        break

            if b.active and self.boss and self.boss.active:
                dist = math.hypot(self.boss.x - b.x, self.boss.y - b.y)
                if dist < self.boss.radius + b.radius:
                    boss_dead = self.boss.take_damage(b.damage, self.vfx, self.audio)
                    self.vfx.add_floating_text(int(b.damage), b.x, b.y - 10, color=COLOR_WHITE)
                    b.pierce -= 1
                    if b.pierce <= 0:
                        b.active = False
                    if boss_dead and self.state == "PLAYING":
                        self._on_boss_defeated()

        self.player_bullets = [b for b in self.player_bullets if b.active]

        # Homing Missiles update & collision
        for m in self.player_missiles:
            m.update(eff_dt, self.enemies)
            if not m.active:
                continue

            for e in self.enemies:
                if e.active and math.hypot(e.x - m.x, e.y - m.y) < e.radius + m.radius:
                    m.active = False
                    self.vfx.spawn_explosion(m.x, m.y, size=0.8, color=COLOR_YELLOW)
                    is_dead = e.take_damage(m.damage, self.vfx, self.audio)
                    if is_dead:
                        pts = self.add_score(e.score_val)
                        self.multiplier = min(8.0, self.multiplier + 0.2)
                        self.multiplier_timer = 0.0
                        self.player.add_hyper_energy(7.0)
                        e.spawn_drops(self.drops)
                    break

            if m.active and self.boss and self.boss.active:
                if math.hypot(self.boss.x - m.x, self.boss.y - m.y) < self.boss.radius + m.radius:
                    m.active = False
                    self.vfx.spawn_explosion(m.x, m.y, size=0.8, color=COLOR_YELLOW)
                    boss_dead = self.boss.take_damage(m.damage, self.vfx, self.audio)
                    if boss_dead and self.state == "PLAYING":
                        self._on_boss_defeated()

        self.player_missiles = [m for m in self.player_missiles if m.active]

        # Enemies update
        for e in self.enemies:
            e.update(eff_dt, self.player, self.enemy_bullets, self.audio, bullet_spd_scale, fire_rate_scale)
        self.enemies = [e for e in self.enemies if e.active]

        # Boss update
        if self.boss:
            if self.boss.active:
                self.boss.update(eff_dt, self.player, self.enemy_bullets, self.audio, self.vfx, bullet_spd_scale, fire_rate_scale)
            else:
                self.boss = None

        # Enemy Bullets, Grazing & Lethal Hit Resolution
        for eb in self.enemy_bullets:
            eb.update(eff_dt)
            if not eb.active:
                continue

            dist_to_player = math.hypot(self.player.x - eb.x, self.player.y - eb.y)

            # Graze Check
            if not eb.grazed and dist_to_player <= self.player.graze_radius + eb.radius:
                eb.grazed = True
                self.graze_count += 1
                self.multiplier = min(8.0, self.multiplier + 0.05)
                self.multiplier_timer = 0.0
                self.player.add_hyper_energy(2.5)
                self.add_score(60)
                self.audio.play('graze')
                self.vfx.spawn_graze_burst(self.player.x, self.player.y)

            # Lethal Hit Check
            if dist_to_player <= self.player.hitbox_radius + eb.radius:
                eb.active = False
                player_dead, rescue_bomb = self.player.take_damage(25, self.audio, self.vfx)
                if rescue_bomb:
                    self.active_bombs.append(rescue_bomb)
                if player_dead and self.state == "PLAYING":
                    self._on_player_game_over(won=False)
                    return

        self.enemy_bullets = [eb for eb in self.enemy_bullets if eb.active]

        # Collectible Drops update & collection
        for item in self.drops:
            mag_range = 240 if (self.player.ship_key == "SOLARIS" or self.player.is_focusing) else 150
            item.update(eff_dt, self.player.x, self.player.y, magnet_range=mag_range)
            if not item.active:
                continue

            if math.hypot(self.player.x - item.x, self.player.y - item.y) < item.radius + 18:
                item.active = False
                if item.item_type == "score":
                    self.audio.play('powerup')
                    pts = self.add_score(item.value)
                    self.vfx.add_floating_text(f"+{pts}", item.x, item.y, color=COLOR_GOLD)
                    self.player.add_hyper_energy(2.0)
                elif item.item_type == "power":
                    self.audio.play('powerup')
                    self.player.add_power(1)
                    self.vfx.add_floating_text("POWER UP!", item.x, item.y, color=COLOR_RED, is_crit=True)
                elif item.item_type == "shield":
                    self.audio.play('repair')
                    self.player.add_shield(30)
                    self.vfx.add_floating_text("SHIELD +30", item.x, item.y, color=COLOR_CYAN)
                elif item.item_type == "heal":
                    self.audio.play('repair')
                    self.player.add_health(30)
                    self.vfx.add_floating_text("HULL REPAIR +30", item.x, item.y, color=COLOR_GREEN, is_crit=True)
                elif item.item_type == "bomb":
                    self.audio.play('powerup')
                    self.player.add_bomb()
                    self.vfx.add_floating_text("BOMB +1", item.x, item.y, color=COLOR_EMERALD, is_crit=True)
                elif item.item_type == "hyper":
                    self.audio.play('powerup')
                    self.player.add_hyper_energy(35.0)
                    self.vfx.add_floating_text("HYPER STAR +35%", item.x, item.y, color=COLOR_GOLD, is_crit=True)

        self.drops = [d for d in self.drops if d.active]

        # Wave Spawning Choreography (Playing state) or Training updates
        if self.state == "PLAYING":
            self._manage_waves()
        elif self.state == "TRAINING":
            self.training.update(eff_dt, self)

    def _manage_waves(self):
        if self.boss_spawned:
            return

        if self.wave_timer >= 2.0 and self.wave_index == 0:
            self.wave_index = 1
            for i in range(5):
                self.enemies.append(DroneScout(80 + i * 130, -30 - i * 40, direction=1 if i % 2 == 0 else -1))

        elif self.wave_timer >= 7.5 and self.wave_index == 1:
            self.wave_index = 2
            self.enemies.append(AssaultCruiser(180, -40))
            self.enemies.append(AssaultCruiser(PLAY_AREA_WIDTH - 180, -60))

        elif self.wave_timer >= 14.0 and self.wave_index == 2:
            self.wave_index = 3
            self.enemies.append(LaserSniper(120, -30))
            self.enemies.append(LaserSniper(PLAY_AREA_WIDTH - 120, -30))
            self.enemies.append(DanmakuOrb(PLAY_AREA_WIDTH / 2, -40))

        elif self.wave_timer >= 21.0 and self.wave_index == 3:
            self.wave_index = 4
            self.enemies.append(EliteInterceptor(PLAY_AREA_WIDTH / 2, -50))
            for i in range(4):
                self.enemies.append(DroneScout(100 + i * 140, -20 - i * 30))

        elif self.wave_timer >= 30.0 and self.wave_index == 4:
            self.wave_index = 5
            self.enemies.append(DanmakuOrb(150, -50))
            self.enemies.append(DanmakuOrb(PLAY_AREA_WIDTH - 150, -50))
            self.enemies.append(AssaultCruiser(PLAY_AREA_WIDTH / 2, -50))

        elif self.wave_timer >= 40.0 and self.wave_index == 5:
            # Boss Encounter Trigger!
            self.wave_index = 6
            self.boss_spawned = True
            self.audio.start_track("boss")
            self.audio.play('alarm')
            self.vfx.trigger_flash((255, 30, 60), 240)
            self.vfx.add_trauma(0.85)
            self.vfx.add_floating_text("WARNING: FLAGSHIP APPROACHING", PLAY_AREA_WIDTH / 2 - 160, 200, color=COLOR_RED, is_crit=True)
            self.boss = AstralDreadnought(PLAY_AREA_WIDTH / 2, -120, start_phase=1)

    def _on_boss_defeated(self):
        pts = self.add_score(150000)
        self.vfx.add_floating_text(f"BOSS DEFEATED! +{pts:,}", PLAY_AREA_WIDTH / 2 - 110, 300, color=COLOR_GOLD, is_crit=True)
        if self.boss:
            self.boss.spawn_drops(self.drops)
        self._on_player_game_over(won=True)

    def _on_player_game_over(self, won=False):
        self.state = "GAME_OVER"
        self.player_won = won
        self.is_new_record = HighScoreManager.save_high_score(self.score)
        self.high_score = HighScoreManager.load_high_score()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.state == "MENU":
                if event.key in (pygame.K_LEFT, pygame.K_a):
                    self.menu.selected_ship_idx = (self.menu.selected_ship_idx - 1) % len(self.menu.ship_keys)
                    self.audio.play('menu_move')
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    self.menu.selected_ship_idx = (self.menu.selected_ship_idx + 1) % len(self.menu.ship_keys)
                    self.audio.play('menu_move')
                elif event.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                    self.menu.selected_option = 1 - self.menu.selected_option
                    self.audio.play('menu_move')
                elif event.key == pygame.K_1:
                    self.menu.selected_diff_idx = 0  # CADET
                    self.audio.play('menu_move')
                elif event.key == pygame.K_2:
                    self.menu.selected_diff_idx = 1  # PILOT
                    self.audio.play('menu_move')
                elif event.key == pygame.K_3:
                    self.menu.selected_diff_idx = 2  # VETERAN
                    self.audio.play('menu_move')
                elif event.key == pygame.K_t:
                    chosen_ship = self.menu.ship_keys[self.menu.selected_ship_idx]
                    self.audio.play('menu_select')
                    self.start_training(chosen_ship)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    chosen_ship = self.menu.ship_keys[self.menu.selected_ship_idx]
                    self.audio.play('menu_select')
                    if self.menu.selected_option == 0:
                        chosen_diff = self.menu.diff_keys[self.menu.selected_diff_idx]
                        self.start_game(chosen_ship, chosen_diff)
                    else:
                        self.start_training(chosen_ship)

            elif self.state == "PLAYING":
                if event.key in (pygame.K_ESCAPE, pygame.K_p):
                    self.state = "PAUSED"
                elif event.key == pygame.K_x:
                    bomb = self.player.trigger_bomb(self.audio, self.vfx)
                    if bomb:
                        self.active_bombs.append(bomb)
                elif event.key == pygame.K_v:
                    self.player.activate_hyper_drive(self.audio, self.vfx)

            elif self.state == "TRAINING":
                if event.key == pygame.K_ESCAPE:
                    self.state = "MENU"
                    self.audio.stop_music()
                elif event.key == pygame.K_TAB:
                    self.training.cycle_speed()
                    self.audio.play('menu_move')
                elif event.key == pygame.K_g:
                    self.training.toggle_god_mode(self.player)
                    self.audio.play('menu_move')
                elif event.key == pygame.K_h:
                    self.training.toggle_hitboxes()
                    self.audio.play('menu_move')
                elif event.key == pygame.K_b:
                    self.training.toggle_infinite_bombs(self.player)
                    self.audio.play('menu_move')
                elif event.key == pygame.K_c:
                    self.enemy_bullets.clear()
                    self.audio.play('graze')
                elif event.key == pygame.K_r:
                    self.training.reset_drill(self)
                    self.audio.play('menu_select')
                elif event.key == pygame.K_n:
                    self.training.next_drill(self)
                    self.audio.play('menu_select')
                elif event.key == pygame.K_p:
                    self.training.prev_drill(self)
                    self.audio.play('menu_select')
                elif pygame.K_1 <= event.key <= pygame.K_7:
                    idx = event.key - pygame.K_1
                    self.training.set_drill(idx, self)
                    self.audio.play('menu_select')
                elif event.key == pygame.K_x:
                    bomb = self.player.trigger_bomb(self.audio, self.vfx)
                    if bomb:
                        self.active_bombs.append(bomb)
                elif event.key == pygame.K_v:
                    self.player.activate_hyper_drive(self.audio, self.vfx)

            elif self.state == "PAUSED":
                if event.key in (pygame.K_ESCAPE, pygame.K_p):
                    self.state = "PLAYING"
                elif event.key == pygame.K_t:
                    chosen_ship = self.menu.ship_keys[self.menu.selected_ship_idx]
                    self.start_training(chosen_ship)
                elif event.key == pygame.K_q:
                    self.state = "MENU"
                    self.audio.stop_music()

            elif self.state == "GAME_OVER":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    chosen_ship = self.menu.ship_keys[self.menu.selected_ship_idx]
                    chosen_diff = self.menu.diff_keys[self.menu.selected_diff_idx]
                    self.start_game(chosen_ship, chosen_diff)
                elif event.key == pygame.K_t:
                    chosen_ship = self.menu.ship_keys[self.menu.selected_ship_idx]
                    self.start_training(chosen_ship)
                elif event.key == pygame.K_m:
                    self.state = "MENU"
                    self.audio.stop_music()

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.state in ("PLAYING", "TRAINING") and event.button == 3:
                bomb = self.player.trigger_bomb(self.audio, self.vfx)
                if bomb:
                    self.active_bombs.append(bomb)

    def draw(self, screen):
        screen.fill(COLOR_BG_DARK)

        if self.state == "MENU":
            self.menu.draw_main_menu(screen)
            return

        # 1. Draw Playfield
        self.background.draw(self.play_surface)

        for d in self.drops:
            d.draw(self.play_surface)

        for e in self.enemies:
            e.draw(self.play_surface)

        if self.boss and self.boss.active:
            self.boss.draw(self.play_surface)

        for b in self.player_bullets:
            b.draw(self.play_surface)
        for m in self.player_missiles:
            m.draw(self.play_surface)

        show_hb = (self.state == "TRAINING" and self.training.show_hitboxes)
        for eb in self.enemy_bullets:
            eb.draw(self.play_surface, show_hitbox=show_hb)

        for bomb in self.active_bombs:
            bomb.draw(self.play_surface)

        if self.player:
            self.player.draw(self.play_surface)

        self.vfx.draw(self.play_surface)

        # 2. Blit Play Area with Screen Shake
        ox, oy = self.vfx.get_shake_offset()
        screen.blit(self.play_surface, (PLAY_AREA_X + ox, PLAY_AREA_Y + oy))

        pygame.draw.rect(screen, (50, 65, 95), (PLAY_AREA_X - 1, PLAY_AREA_Y - 1, PLAY_AREA_WIDTH + 2, PLAY_AREA_HEIGHT + 2), 2, border_radius=4)

        # 3. Draw Side Panel (HUD or Training Dojo HUD)
        if self.state == "TRAINING":
            self.training.draw_dojo_overlay(screen, HUD_X, PLAY_AREA_Y, HUD_WIDTH, PLAY_AREA_HEIGHT)
        else:
            self.hud.draw_hud(
                screen, self.player, self.score, self.high_score,
                self.multiplier, self.graze_count, self.boss,
                diff_name=self.current_difficulty
            )

        # 4. Overlays
        if self.state == "PAUSED":
            self.menu.draw_pause_menu(screen)
        elif self.state == "GAME_OVER":
            self.menu.draw_game_over(screen, self.score, self.high_score, self.is_new_record, self.player_won)
