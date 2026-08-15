"""
User Interface, HUD, Menus, Ship Selection, Difficulty Selection & High Score System 2.0
"""
import math
import json
import os
import pygame
from src.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, PLAY_AREA_WIDTH, PLAY_AREA_HEIGHT,
    PLAY_AREA_X, PLAY_AREA_Y, HUD_X, HUD_WIDTH, SHIP_TYPES, DIFFICULTIES,
    COLOR_BG_DARK, COLOR_CYAN, COLOR_CYAN_GLOW, COLOR_NEON_PINK,
    COLOR_YELLOW, COLOR_RED, COLOR_PURPLE, COLOR_GREEN, COLOR_BLUE,
    COLOR_GOLD, COLOR_WHITE, COLOR_GRAY_DARK, COLOR_GRAY_MID, COLOR_GRAY_LIGHT,
    COLOR_EMERALD, COLOR_ORANGE
)
from src.assets import AssetManager

SCORE_FILE = os.path.join(os.path.dirname(__file__), "highscore.json")

class HighScoreManager:
    @staticmethod
    def load_high_score():
        try:
            if os.path.exists(SCORE_FILE):
                with open(SCORE_FILE, "r") as f:
                    data = json.load(f)
                    return data.get("high_score", 50000)
        except Exception:
            pass
        return 50000

    @staticmethod
    def save_high_score(score):
        try:
            current = HighScoreManager.load_high_score()
            if score > current:
                with open(SCORE_FILE, "w") as f:
                    json.dump({"high_score": score}, f)
                return True
        except Exception:
            pass
        return False

class HUD:
    def __init__(self):
        self.font_large = pygame.font.Font(None, 34)
        self.font_mid = pygame.font.Font(None, 24)
        self.font_small = pygame.font.Font(None, 18)
        self.font_tiny = pygame.font.Font(None, 15)

    def draw_hud(self, surface, player, score, high_score, multiplier, graze_count, active_boss, stage_num=1, diff_name="PILOT"):
        # Side HUD Panel
        hud_rect = pygame.Rect(HUD_X, PLAY_AREA_Y, HUD_WIDTH, PLAY_AREA_HEIGHT)
        pygame.draw.rect(surface, COLOR_GRAY_DARK, hud_rect, border_radius=6)
        pygame.draw.rect(surface, COLOR_GRAY_MID, hud_rect, 2, border_radius=6)

        # Header Title & Stage Indicator
        title_surf = self.font_mid.render(f"STAGE {stage_num}/3", True, COLOR_CYAN)
        surface.blit(title_surf, (HUD_X + 16, PLAY_AREA_Y + 14))

        diff_col = DIFFICULTIES.get(diff_name, {}).get("badge_color", COLOR_YELLOW)
        diff_badge = self.font_tiny.render(f"[{diff_name}]", True, diff_col)
        surface.blit(diff_badge, (HUD_X + HUD_WIDTH - 16 - diff_badge.get_width(), PLAY_AREA_Y + 18))
        pygame.draw.line(surface, COLOR_CYAN, (HUD_X + 16, PLAY_AREA_Y + 38), (HUD_X + HUD_WIDTH - 16, PLAY_AREA_Y + 38), 1)

        y_offset = PLAY_AREA_Y + 48

        # 1. Score & High Score
        lbl_score = self.font_small.render("SCORE", True, COLOR_GRAY_LIGHT)
        surface.blit(lbl_score, (HUD_X + 16, y_offset))
        score_val = self.font_large.render(f"{score:,}", True, COLOR_WHITE)
        surface.blit(score_val, (HUD_X + 16, y_offset + 16))

        lbl_hi = self.font_small.render("HI-SCORE", True, COLOR_GOLD)
        surface.blit(lbl_hi, (HUD_X + 16, y_offset + 50))
        hi_val = self.font_mid.render(f"{max(score, high_score):,}", True, COLOR_GOLD)
        surface.blit(hi_val, (HUD_X + 16, y_offset + 66))

        y_offset += 100

        # 2. Multiplier & Graze
        lbl_mult = self.font_small.render("CHAIN MULTIPLIER", True, COLOR_GRAY_LIGHT)
        surface.blit(lbl_mult, (HUD_X + 16, y_offset))
        mult_str = f"x{multiplier:.1f}"
        mult_val = self.font_large.render(mult_str, True, COLOR_YELLOW if multiplier > 1.5 else COLOR_WHITE)
        surface.blit(mult_val, (HUD_X + 16, y_offset + 16))

        graze_txt = self.font_mid.render(f"GRAZE: {graze_count}", True, COLOR_CYAN)
        surface.blit(graze_txt, (HUD_X + 130, y_offset + 20))

        y_offset += 55

        # 3. Health & Shield Bars
        bar_w = HUD_WIDTH - 32
        
        # Hull Health
        lbl_hp = self.font_small.render(f"HULL HP ({max(0, int(player.health))}/{player.max_health})", True, COLOR_RED)
        surface.blit(lbl_hp, (HUD_X + 16, y_offset))
        pygame.draw.rect(surface, (36, 14, 18), (HUD_X + 16, y_offset + 16, bar_w, 14), border_radius=3)
        hp_pct = max(0.0, min(1.0, player.health / player.max_health))
        if hp_pct > 0:
            pygame.draw.rect(surface, COLOR_RED, (HUD_X + 16, y_offset + 16, int(bar_w * hp_pct), 14), border_radius=3)
        pygame.draw.rect(surface, (120, 40, 50), (HUD_X + 16, y_offset + 16, bar_w, 14), 1, border_radius=3)

        y_offset += 38

        # Energy Shield
        lbl_sh = self.font_small.render(f"SHIELD ({max(0, int(player.shields))}/{player.max_shields})", True, COLOR_CYAN)
        surface.blit(lbl_sh, (HUD_X + 16, y_offset))
        pygame.draw.rect(surface, (12, 28, 44), (HUD_X + 16, y_offset + 16, bar_w, 12), border_radius=3)
        sh_pct = max(0.0, min(1.0, player.shields / player.max_shields))
        if sh_pct > 0:
            pygame.draw.rect(surface, COLOR_CYAN, (HUD_X + 16, y_offset + 16, int(bar_w * sh_pct), 12), border_radius=3)
        pygame.draw.rect(surface, (20, 85, 120), (HUD_X + 16, y_offset + 16, bar_w, 12), 1, border_radius=3)

        y_offset += 38

        # 4. Hyper Drive Meter
        lbl_hy = self.font_small.render(f"HYPER GAUGE {'[PRESS V / SPACE]' if player.hyper_gauge >= 100 else ''}", True, COLOR_GOLD if player.hyper_gauge >= 100 else COLOR_GRAY_LIGHT)
        surface.blit(lbl_hy, (HUD_X + 16, y_offset))
        pygame.draw.rect(surface, (30, 24, 10), (HUD_X + 16, y_offset + 16, bar_w, 14), border_radius=3)
        hy_pct = 1.0 if player.is_hyper else (player.hyper_gauge / player.max_hyper_gauge)
        if hy_pct > 0:
            hy_col = COLOR_GOLD if (player.is_hyper or player.hyper_gauge >= 100) else COLOR_PURPLE
            pygame.draw.rect(surface, hy_col, (HUD_X + 16, y_offset + 16, int(bar_w * hy_pct), 14), border_radius=3)
        pygame.draw.rect(surface, (140, 110, 30), (HUD_X + 16, y_offset + 16, bar_w, 14), 1, border_radius=3)

        y_offset += 42

        # 5. Weapon Power Pips
        lbl_pw = self.font_small.render("WEAPON POWER", True, COLOR_GRAY_LIGHT)
        surface.blit(lbl_pw, (HUD_X + 16, y_offset))
        for i in range(player.max_power_level):
            pip_x = HUD_X + 16 + i * 28
            pip_rect = pygame.Rect(pip_x, y_offset + 16, 22, 14)
            is_active = i < player.power_level
            pip_col = COLOR_YELLOW if is_active else (38, 44, 58)
            pygame.draw.rect(surface, pip_col, pip_rect, border_radius=2)
            if is_active:
                pygame.draw.rect(surface, COLOR_WHITE, pip_rect, 1, border_radius=2)

        y_offset += 42

        # 6. Nova Bombs
        lbl_bm = self.font_small.render("NOVA BOMBS [X / R-CLICK]", True, COLOR_GRAY_LIGHT)
        surface.blit(lbl_bm, (HUD_X + 16, y_offset))
        for b in range(player.bombs):
            bx = HUD_X + 24 + b * 26
            by = y_offset + 24
            pygame.draw.circle(surface, COLOR_EMERALD, (bx, by), 8)
            pygame.draw.circle(surface, COLOR_WHITE, (bx, by), 3)

        # 7. Quick Controls Reminder
        y_ctrl = PLAY_AREA_Y + PLAY_AREA_HEIGHT - 135
        pygame.draw.line(surface, COLOR_GRAY_MID, (HUD_X + 16, y_ctrl), (HUD_X + HUD_WIDTH - 16, y_ctrl), 1)
        controls = [
            ("WASD / Arrows", "Move Ship"),
            ("Z / Space / L-Click", "Fire Weapon"),
            ("Shift", "Focus Mode (Hitbox)"),
            ("C / L-Ctrl", "Dash Boost"),
            ("V / Space", "Hyper Drive"),
            ("X / R-Click", "Nova Super Bomb"),
            ("Esc / P", "Pause Menu")
        ]
        for idx, (k, desc) in enumerate(controls):
            txt_k = self.font_tiny.render(k, True, COLOR_CYAN)
            txt_d = self.font_tiny.render(desc, True, COLOR_GRAY_LIGHT)
            surface.blit(txt_k, (HUD_X + 16, y_ctrl + 6 + idx * 17))
            surface.blit(txt_d, (HUD_X + 130, y_ctrl + 6 + idx * 17))

        # 8. Boss Health Bar
        if active_boss and active_boss.active:
            boss_bar_w = PLAY_AREA_WIDTH - 80
            boss_bar_x = PLAY_AREA_X + 40
            boss_bar_y = PLAY_AREA_Y + 12

            pygame.draw.rect(surface, (20, 10, 15), (boss_bar_x, boss_bar_y, boss_bar_w, 16), border_radius=3)
            pct = active_boss.health_percentage
            col = COLOR_RED if active_boss.current_phase == 3 else (COLOR_NEON_PINK if active_boss.current_phase == 2 else COLOR_CYAN)
            if pct > 0:
                pygame.draw.rect(surface, col, (boss_bar_x, boss_bar_y, int(boss_bar_w * pct), 16), border_radius=3)
            pygame.draw.rect(surface, COLOR_WHITE, (boss_bar_x, boss_bar_y, boss_bar_w, 16), 1, border_radius=3)

            b_name = self.font_small.render(f"{active_boss.name} [PHASE {active_boss.current_phase}/{active_boss.max_phases}]", True, COLOR_WHITE)
            surface.blit(b_name, (boss_bar_x, boss_bar_y - 18))

class MenuManager:
    def __init__(self):
        self.font_big = pygame.font.Font(None, 52)
        self.font_mid = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 20)
        self.font_tiny = pygame.font.Font(None, 16)

        self.selected_option = 0  # 0: Arcade Campaign, 1: Training Dojo

        # Ship & Difficulty Selection
        self.selected_ship_idx = 0
        self.ship_keys = list(SHIP_TYPES.keys())
        self.selected_diff_idx = 1  # Default: PILOT (Balanced Arcade)
        self.diff_keys = list(DIFFICULTIES.keys())

    def draw_main_menu(self, surface):
        surface.fill(COLOR_BG_DARK)
        cx = SCREEN_WIDTH // 2

        # Title Glow Banner
        title_surf = self.font_big.render("NEO NOVA // ASTRAL BREAKER", True, COLOR_CYAN)
        sub_surf = self.font_mid.render("TACTICAL ARCADE BULLET HELL & CAMPAIGN", True, COLOR_NEON_PINK)

        surface.blit(title_surf, (cx - title_surf.get_width() // 2, 38))
        surface.blit(sub_surf, (cx - sub_surf.get_width() // 2, 88))

        # Mode Selection Tabs
        mode_rects = [
            pygame.Rect(cx - 240, 122, 220, 36),
            pygame.Rect(cx + 20, 122, 220, 36)
        ]
        modes = ["1. ARCADE CAMPAIGN", "2. TRAINING DOJO"]
        for idx, (m_rect, m_label) in enumerate(zip(mode_rects, modes)):
            is_active = (idx == self.selected_option)
            bg = (30, 40, 65) if is_active else (16, 20, 32)
            border = COLOR_CYAN if is_active else COLOR_GRAY_MID
            pygame.draw.rect(surface, bg, m_rect, border_radius=6)
            pygame.draw.rect(surface, border, m_rect, 2 if is_active else 1, border_radius=6)

            txt = self.font_small.render(m_label, True, COLOR_WHITE if is_active else COLOR_GRAY_LIGHT)
            surface.blit(txt, (m_rect.centerx - txt.get_width() // 2, m_rect.centery - txt.get_height() // 2))

        # Ship Selector Cards (4 ships)
        card_w = 220
        card_h = 295
        start_x = cx - (card_w * 4 + 30) // 2
        card_y = 172

        am = AssetManager.get_instance()

        for i, k in enumerate(self.ship_keys):
            ship = SHIP_TYPES[k]
            x = start_x + i * (card_w + 10)
            is_sel = (i == self.selected_ship_idx)

            card_rect = pygame.Rect(x, card_y, card_w, card_h)
            bg_col = (28, 34, 52) if is_sel else (14, 18, 28)
            border_col = ship["primary_color"] if is_sel else COLOR_GRAY_MID

            pygame.draw.rect(surface, bg_col, card_rect, border_radius=8)
            pygame.draw.rect(surface, border_col, card_rect, 3 if is_sel else 1, border_radius=8)

            # Ship Name & Class
            s_name = self.font_mid.render(ship["name"], True, ship["primary_color"])
            s_class = self.font_tiny.render(ship["class"], True, COLOR_GRAY_LIGHT)
            surface.blit(s_name, (x + 10, card_y + 10))
            surface.blit(s_class, (x + 10, card_y + 36))

            # Ship Sprite Preview
            sprite = am.get(f"ships/{k.lower()}")
            if sprite:
                surface.blit(sprite, (x + card_w // 2 - sprite.get_width() // 2, card_y + 58))
            else:
                self._draw_ship_preview(surface, x + card_w // 2, card_y + 90, ship["primary_color"])

            # Stats
            stats = [
                ("SPEED", f"{ship['speed']}"),
                ("ARMOR", f"{ship['health']} HP"),
                ("SHIELDS", f"{ship['shields']} SP"),
                ("BOMBS", f"{ship['bombs']} Units")
            ]
            for s_idx, (s_lbl, s_v) in enumerate(stats):
                txt_lbl = self.font_tiny.render(s_lbl, True, COLOR_GRAY_LIGHT)
                txt_v = self.font_tiny.render(s_v, True, COLOR_WHITE)
                sy = card_y + 138 + s_idx * 20
                surface.blit(txt_lbl, (x + 12, sy))
                surface.blit(txt_v, (x + card_w - 12 - txt_v.get_width(), sy))

            # Special Weapon Text
            spec_lbl = self.font_tiny.render(f"★ {ship['special_name']}", True, ship["accent_color"])
            surface.blit(spec_lbl, (x + 12, card_y + 232))

            if is_sel:
                sel_txt = self.font_tiny.render("▶ ACTIVE CRAFT ◀", True, COLOR_YELLOW)
                surface.blit(sel_txt, (x + card_w // 2 - sel_txt.get_width() // 2, card_y + card_h - 20))

        # Difficulty Presets Selection Grid (4 Options: Cadet, Pilot, Veteran, Master)
        d_grid_y = 485
        d_card_w = 220
        d_card_h = 100
        d_start_x = cx - (d_card_w * 4 + 30) // 2

        for d_idx, d_key in enumerate(self.diff_keys):
            d_info = DIFFICULTIES[d_key]
            dx = d_start_x + d_idx * (d_card_w + 10)
            is_d_sel = (d_idx == self.selected_diff_idx)

            d_rect = pygame.Rect(dx, d_grid_y, d_card_w, d_card_h)
            d_bg = (24, 30, 46) if is_d_sel else (14, 16, 24)
            d_border = d_info["badge_color"] if is_d_sel else COLOR_GRAY_MID

            pygame.draw.rect(surface, d_bg, d_rect, border_radius=6)
            pygame.draw.rect(surface, d_border, d_rect, 3 if is_d_sel else 1, border_radius=6)

            # Difficulty Title
            d_head = self.font_small.render(f"[{d_idx + 1}] {d_key}", True, d_info["badge_color"])
            surface.blit(d_head, (dx + 10, d_grid_y + 8))

            # Description (wrapped)
            desc_words = d_info["desc"].split(" ")
            line1 = " ".join(desc_words[:6])
            line2 = " ".join(desc_words[6:])
            txt_l1 = self.font_tiny.render(line1, True, COLOR_WHITE if is_d_sel else COLOR_GRAY_LIGHT)
            txt_l2 = self.font_tiny.render(line2, True, COLOR_WHITE if is_d_sel else COLOR_GRAY_LIGHT)
            surface.blit(txt_l1, (dx + 10, d_grid_y + 32))
            surface.blit(txt_l2, (dx + 10, d_grid_y + 48))

            # Modifiers summary
            mod_str = f"Spd: {int(d_info['bullet_speed_mult']*100)}% | Pts: x{d_info['score_mult']}"
            txt_mod = self.font_tiny.render(mod_str, True, d_info["badge_color"] if is_d_sel else COLOR_GRAY_MID)
            surface.blit(txt_mod, (dx + 10, d_grid_y + 74))

        # Footer Launch Instructions
        foot_1 = self.font_mid.render("Press [A / D / Arrows] Ship  |  [1 / 2 / 3 / 4] Select Difficulty Level", True, COLOR_WHITE)
        foot_2 = self.font_mid.render("Press [ENTER] or [SPACE] to Launch Mission  |  [T] Training Dojo", True, COLOR_CYAN)
        surface.blit(foot_1, (cx - foot_1.get_width() // 2, 605))
        surface.blit(foot_2, (cx - foot_2.get_width() // 2, 645))

    def _draw_ship_preview(self, surface, cx, cy, primary_color):
        pts = [
            (cx, cy - 20), (cx + 18, cy + 14), (cx + 10, cy + 18),
            (cx, cy + 10), (cx - 10, cy + 18), (cx - 18, cy + 14)
        ]
        pygame.draw.polygon(surface, (20, 26, 42), pts)
        pygame.draw.polygon(surface, primary_color, pts, 2)
        pygame.draw.ellipse(surface, COLOR_WHITE, (cx - 3, cy - 6, 6, 10))

    def draw_pause_menu(self, surface):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 175))
        surface.blit(overlay, (0, 0))

        cx = SCREEN_WIDTH // 2
        cy = SCREEN_HEIGHT // 2

        txt_p = self.font_big.render("MISSION PAUSED", True, COLOR_CYAN)
        txt_r = self.font_mid.render("Press [ESC] or [P] to Resume", True, COLOR_WHITE)
        txt_d = self.font_small.render("Press [T] to Enter Training Dojo", True, COLOR_YELLOW)
        txt_q = self.font_mid.render("Press [Q] to Return to Title Menu", True, COLOR_RED)

        surface.blit(txt_p, (cx - txt_p.get_width() // 2, cy - 80))
        surface.blit(txt_r, (cx - txt_r.get_width() // 2, cy - 10))
        surface.blit(txt_d, (cx - txt_d.get_width() // 2, cy + 30))
        surface.blit(txt_q, (cx - txt_q.get_width() // 2, cy + 70))

    def draw_game_over(self, surface, score, high_score, is_new_record, player_won=False, graze_count=0):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 195))
        surface.blit(overlay, (0, 0))

        cx = SCREEN_WIDTH // 2
        cy = SCREEN_HEIGHT // 2

        title_txt = "★ CAMPAIGN ACCOMPLISHED! ★" if player_won else "HULL DESTROYED // GAME OVER"
        title_col = COLOR_GREEN if player_won else COLOR_RED

        t_surf = self.font_big.render(title_txt, True, title_col)
        surface.blit(t_surf, (cx - t_surf.get_width() // 2, cy - 150))

        # Performance Grade
        if player_won:
            if score >= 500000:
                grade, g_col = "RANK: S (SUPREME ACE)", COLOR_GOLD
            elif score >= 300000:
                grade, g_col = "RANK: A (ELITE PILOT)", COLOR_CYAN
            elif score >= 150000:
                grade, g_col = "RANK: B (VETERAN FIGHTER)", COLOR_GREEN
            else:
                grade, g_col = "RANK: C (OPERATOR)", COLOR_YELLOW
            g_surf = self.font_mid.render(grade, True, g_col)
            surface.blit(g_surf, (cx - g_surf.get_width() // 2, cy - 95))

        if is_new_record:
            rec_txt = self.font_mid.render("★ NEW RECORD HIGH SCORE! ★", True, COLOR_GOLD)
            surface.blit(rec_txt, (cx - rec_txt.get_width() // 2, cy - 60))

        s_surf = self.font_mid.render(f"FINAL SCORE: {score:,}", True, COLOR_WHITE)
        h_surf = self.font_mid.render(f"HIGH SCORE:  {high_score:,}", True, COLOR_GOLD)
        g_txt = self.font_small.render(f"TOTAL GRAZE: {graze_count}", True, COLOR_CYAN)

        surface.blit(s_surf, (cx - s_surf.get_width() // 2, cy - 20))
        surface.blit(h_surf, (cx - h_surf.get_width() // 2, cy + 14))
        surface.blit(g_txt, (cx - g_txt.get_width() // 2, cy + 44))

        r_surf = self.font_mid.render("Press [ENTER] or [SPACE] to Retry Mission", True, COLOR_CYAN)
        t_surf2 = self.font_small.render("Press [T] to Practice in Training Dojo", True, COLOR_YELLOW)
        m_surf = self.font_small.render("Press [M] to Return to Ship & Difficulty Selection", True, COLOR_GRAY_LIGHT)

        surface.blit(r_surf, (cx - r_surf.get_width() // 2, cy + 85))
        surface.blit(t_surf2, (cx - t_surf2.get_width() // 2, cy + 125))
        surface.blit(m_surf, (cx - m_surf.get_width() // 2, cy + 155))
