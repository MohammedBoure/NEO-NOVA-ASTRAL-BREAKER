"""
Training Dojo & Danmaku Academy System
Provides an interactive training environment with bullet speed sliders, pattern drills,
God Mode, Hitbox visualizers, and tactical Danmaku dodging guidance.
"""
import pygame
from src.config import (
    PLAY_AREA_WIDTH, PLAY_AREA_HEIGHT, TRAINING_DRILLS,
    COLOR_CYAN, COLOR_YELLOW, COLOR_GREEN, COLOR_RED, COLOR_WHITE,
    COLOR_GRAY_LIGHT, COLOR_GRAY_DARK, COLOR_GRAY_MID, COLOR_GOLD, COLOR_NEON_PINK
)
from src.enemies import DroneScout, AssaultCruiser, LaserSniper, DanmakuOrb, EliteInterceptor, BarrierDestroyer
from src.bosses import AstralDreadnought

class TrainingDojo:
    def __init__(self):
        self.drills = TRAINING_DRILLS
        self.current_drill_idx = 0
        self.sim_speed_options = [0.50, 0.75, 1.00, 1.25]
        self.sim_speed_idx = 2  # Default: 1.00x

        # Toggles
        self.god_mode = True
        self.show_hitboxes = True
        self.infinite_bombs = True
        self.infinite_hyper = False

        # Drill state & timers
        self.drill_timer = 0.0
        self.spawn_timer = 0.0

        # UI fonts
        self.font_title = pygame.font.Font(None, 24)
        self.font_text = pygame.font.Font(None, 18)
        self.font_bold = pygame.font.Font(None, 20)

    @property
    def current_drill(self):
        return self.drills[self.current_drill_idx]

    @property
    def sim_speed(self):
        return self.sim_speed_options[self.sim_speed_idx]

    def set_drill(self, index, game_ref):
        self.current_drill_idx = index % len(self.drills)
        self.drill_timer = 0.0
        self.spawn_timer = 0.0
        self.reset_drill(game_ref)

    def next_drill(self, game_ref):
        self.set_drill(self.current_drill_idx + 1, game_ref)

    def prev_drill(self, game_ref):
        self.set_drill(self.current_drill_idx - 1, game_ref)

    def cycle_speed(self):
        self.sim_speed_idx = (self.sim_speed_idx + 1) % len(self.sim_speed_options)

    def toggle_god_mode(self, player):
        self.god_mode = not self.god_mode
        if player:
            player.god_mode = self.god_mode

    def toggle_hitboxes(self):
        self.show_hitboxes = not self.show_hitboxes

    def toggle_infinite_bombs(self, player):
        self.infinite_bombs = not self.infinite_bombs
        if player:
            player.infinite_bombs = self.infinite_bombs

    def reset_drill(self, game_ref):
        game_ref.enemies.clear()
        game_ref.enemy_bullets.clear()
        game_ref.drops.clear()
        game_ref.boss = None
        self.drill_timer = 0.0
        self.spawn_timer = 0.0

        drill_id = self.current_drill["id"]
        if drill_id == "MIDBOSS":
            game_ref.enemies.append(BarrierDestroyer(PLAY_AREA_WIDTH / 2, -60))
        elif drill_id == "BOSS_P1":
            game_ref.boss = AstralDreadnought(PLAY_AREA_WIDTH / 2, -100, start_phase=1)
        elif drill_id == "BOSS_P2":
            game_ref.boss = AstralDreadnought(PLAY_AREA_WIDTH / 2, -100, start_phase=2)
        elif drill_id == "BOSS_P3":
            game_ref.boss = AstralDreadnought(PLAY_AREA_WIDTH / 2, -100, start_phase=3)

    def update(self, dt, game_ref):
        self.drill_timer += dt
        self.spawn_timer += dt

        drill_id = self.current_drill["id"]

        # Continuous wave respawns for normal drills
        if drill_id == "DRONES":
            if self.spawn_timer >= 3.5 or len(game_ref.enemies) == 0:
                self.spawn_timer = 0.0
                for i in range(4):
                    game_ref.enemies.append(DroneScout(100 + i * 140, -30 - i * 35, direction=1 if i % 2 == 0 else -1))

        elif drill_id == "CRUISERS":
            if self.spawn_timer >= 5.0 or len(game_ref.enemies) == 0:
                self.spawn_timer = 0.0
                game_ref.enemies.append(AssaultCruiser(180, -40))
                game_ref.enemies.append(AssaultCruiser(PLAY_AREA_WIDTH - 180, -50))

        elif drill_id == "SNIPERS":
            if self.spawn_timer >= 6.0 or len(game_ref.enemies) == 0:
                self.spawn_timer = 0.0
                game_ref.enemies.append(LaserSniper(140, -30))
                game_ref.enemies.append(LaserSniper(PLAY_AREA_WIDTH - 140, -30))

        elif drill_id == "SPIRALS":
            if self.spawn_timer >= 6.5 or len(game_ref.enemies) == 0:
                self.spawn_timer = 0.0
                game_ref.enemies.append(DanmakuOrb(PLAY_AREA_WIDTH / 2, -40))

        elif drill_id == "MIDBOSS":
            if len(game_ref.enemies) == 0:
                self.spawn_timer = 0.0
                game_ref.enemies.append(BarrierDestroyer(PLAY_AREA_WIDTH / 2, -60))

    def draw_dojo_overlay(self, surface, x, y, width, height):
        # Draw Training Dojo HUD Panel
        panel_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, COLOR_GRAY_DARK, panel_rect, border_radius=6)
        pygame.draw.rect(surface, COLOR_CYAN, panel_rect, 2, border_radius=6)

        # Title
        t_surf = self.font_title.render("★ TRAINING DOJO // ACADEMY ★", True, COLOR_CYAN)
        surface.blit(t_surf, (x + 14, y + 12))
        pygame.draw.line(surface, COLOR_CYAN, (x + 14, y + 36), (x + width - 14, y + 36), 1)

        # Current Drill Name & Description
        lbl_drill = self.font_bold.render(self.current_drill["name"], True, COLOR_YELLOW)
        surface.blit(lbl_drill, (x + 14, y + 46))

        desc_lines = self._wrap_text(self.current_drill["desc"], width - 28)
        curr_y = y + 70
        for line in desc_lines:
            d_surf = self.font_text.render(line, True, COLOR_GRAY_LIGHT)
            surface.blit(d_surf, (x + 14, curr_y))
            curr_y += 16

        # Coach Tip Banner
        curr_y += 6
        tip_box = pygame.Rect(x + 10, curr_y, width - 20, 52)
        pygame.draw.rect(surface, (15, 30, 45), tip_box, border_radius=4)
        pygame.draw.rect(surface, (30, 80, 110), tip_box, 1, border_radius=4)
        
        tip_lines = self._wrap_text(self.current_drill["tips"], width - 36)
        for t_idx, t_line in enumerate(tip_lines):
            t_surf = self.font_text.render(t_line, True, COLOR_GREEN if t_idx == 0 else COLOR_WHITE)
            surface.blit(t_surf, (x + 16, curr_y + 6 + t_idx * 16))

        curr_y += 62

        # Simulation Speed & Toggles
        spd_str = f"SPEED: {int(self.sim_speed * 100)}% [TAB]"
        s_surf = self.font_bold.render(spd_str, True, COLOR_GOLD)
        surface.blit(s_surf, (x + 14, curr_y))

        god_str = f"GOD MODE: {'ON' if self.god_mode else 'OFF'} [G]"
        g_surf = self.font_text.render(god_str, True, COLOR_GREEN if self.god_mode else COLOR_RED)
        surface.blit(g_surf, (x + 14, curr_y + 22))

        hb_str = f"HITBOX VIEW: {'ON' if self.show_hitboxes else 'OFF'} [H]"
        h_surf = self.font_text.render(hb_str, True, COLOR_CYAN if self.show_hitboxes else COLOR_GRAY_LIGHT)
        surface.blit(h_surf, (x + 14, curr_y + 40))

        # Controls Footer
        y_foot = y + height - 70
        pygame.draw.line(surface, COLOR_GRAY_MID, (x + 14, y_foot), (x + width - 14, y_foot), 1)
        foot_1 = self.font_text.render("[1-8] or [N/P] Select Drill", True, COLOR_WHITE)
        foot_2 = self.font_text.render("[R] Reset Drill  [C] Clear Bullets", True, COLOR_CYAN)
        foot_3 = self.font_text.render("[ESC] Return to Main Menu", True, COLOR_GRAY_LIGHT)
        surface.blit(foot_1, (x + 14, y_foot + 6))
        surface.blit(foot_2, (x + 14, y_foot + 24))
        surface.blit(foot_3, (x + 14, y_foot + 42))

    def _wrap_text(self, text, max_w):
        words = text.split(" ")
        lines = []
        curr = []
        for w in words:
            curr.append(w)
            test_str = " ".join(curr)
            if self.font_text.size(test_str)[0] > max_w:
                curr.pop()
                lines.append(" ".join(curr))
                curr = [w]
        if curr:
            lines.append(" ".join(curr))
        return lines
