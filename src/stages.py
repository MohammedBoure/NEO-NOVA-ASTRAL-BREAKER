"""
Campaign Stage Choreographer & Mission Progression System 2.0
Implements a multi-stage structured campaign with scripted squad encounters,
mid-stage elite battles, mid-bosses, stage clear banners, hyperspace transitions,
and climactic final flagship showdown.
"""
import math
import random
import pygame
from src.config import (
    PLAY_AREA_WIDTH, PLAY_AREA_HEIGHT, STAGES,
    COLOR_CYAN, COLOR_YELLOW, COLOR_RED, COLOR_GOLD,
    COLOR_WHITE, COLOR_GREEN, COLOR_NEON_PINK
)
from src.enemies import (
    DroneScout, AssaultCruiser, LaserSniper,
    DanmakuOrb, EliteInterceptor, BarrierDestroyer
)
from src.bosses import AstralDreadnought

class StageManager:
    def __init__(self):
        self.current_stage_idx = 0
        self.stage_timer = 0.0
        self.wave_step = 0
        self.is_stage_transitioning = False
        self.transition_timer = 0.0
        self.banner_text = ""
        self.banner_sub = ""
        self.banner_color = COLOR_CYAN
        self.banner_alpha = 0.0
        self.campaign_cleared = False

    @property
    def current_stage(self):
        return STAGES[self.current_stage_idx]

    @property
    def stage_number(self):
        return self.current_stage_idx + 1

    def reset_campaign(self):
        self.current_stage_idx = 0
        self.stage_timer = 0.0
        self.wave_step = 0
        self.is_stage_transitioning = False
        self.transition_timer = 0.0
        self.campaign_cleared = False
        self.trigger_stage_banner(f"STAGE {self.stage_number}: {self.current_stage['name']}", self.current_stage['subtitle'])

    def trigger_stage_banner(self, title, subtitle="", color=COLOR_CYAN):
        self.banner_text = title
        self.banner_sub = subtitle
        self.banner_color = color
        self.banner_alpha = 255.0

    def update(self, dt, game_ref):
        if self.banner_alpha > 0:
            self.banner_alpha = max(0.0, self.banner_alpha - 80.0 * dt)

        # Stage Transition Hyperspace Jump
        if self.is_stage_transitioning:
            self.transition_timer -= dt
            if self.transition_timer <= 0:
                self.is_stage_transitioning = False
                self.current_stage_idx += 1
                self.stage_timer = 0.0
                self.wave_step = 0
                game_ref.audio.start_track("arcade")
                self.trigger_stage_banner(f"STAGE {self.stage_number}: {self.current_stage['name']}", self.current_stage['subtitle'])
            return

        self.stage_timer += dt

        if self.current_stage_idx == 0:
            self._update_stage_1(dt, game_ref)
        elif self.current_stage_idx == 1:
            self._update_stage_2(dt, game_ref)
        elif self.current_stage_idx == 2:
            self._update_stage_3(dt, game_ref)

    def _update_stage_1(self, dt, game_ref):
        """STAGE 1: Orbital Defense - Recon Patrols & Vanguard Fleet"""
        t = self.stage_timer

        # Wave 1: Scout Swarms
        if t >= 2.5 and self.wave_step == 0:
            self.wave_step = 1
            for i in range(5):
                game_ref.enemies.append(DroneScout(80 + i * 135, -30 - i * 40, direction=1 if i % 2 == 0 else -1))

        # Wave 2: Dual Cruisers
        elif t >= 10.0 and self.wave_step == 1:
            self.wave_step = 2
            game_ref.enemies.append(AssaultCruiser(180, -40))
            game_ref.enemies.append(AssaultCruiser(PLAY_AREA_WIDTH - 180, -60))

        # Wave 3: Snipers with Scout Escorts
        elif t >= 18.0 and self.wave_step == 2:
            self.wave_step = 3
            game_ref.enemies.append(LaserSniper(140, -30))
            game_ref.enemies.append(LaserSniper(PLAY_AREA_WIDTH - 140, -30))
            for i in range(3):
                game_ref.enemies.append(DroneScout(160 + i * 180, -20 - i * 30))

        # Wave 4: Mid-Stage Elite Gunship
        elif t >= 28.0 and self.wave_step == 3:
            self.wave_step = 4
            game_ref.enemies.append(EliteInterceptor(PLAY_AREA_WIDTH / 2, -50))
            game_ref.vfx.add_floating_text("ELITE ENCOUNTER // VANGUARD GUNSHIP", PLAY_AREA_WIDTH / 2 - 140, 180, color=COLOR_EMERALD, is_crit=True)

        # Wave 5: Danmaku Spiral Field
        elif t >= 40.0 and self.wave_step == 4:
            self.wave_step = 5
            game_ref.enemies.append(DanmakuOrb(160, -40))
            game_ref.enemies.append(DanmakuOrb(PLAY_AREA_WIDTH - 160, -40))
            game_ref.enemies.append(AssaultCruiser(PLAY_AREA_WIDTH / 2, -50))

        # Wave 6: Heavy Crossfire Squad
        elif t >= 52.0 and self.wave_step == 5:
            self.wave_step = 6
            game_ref.enemies.append(LaserSniper(120, -30))
            game_ref.enemies.append(LaserSniper(PLAY_AREA_WIDTH - 120, -30))
            for i in range(4):
                game_ref.enemies.append(DroneScout(100 + i * 150, -30 - i * 25))

        # Stage 1 Complete Trigger!
        elif t >= 66.0 and self.wave_step == 6 and len(game_ref.enemies) == 0:
            self.wave_step = 7
            self._trigger_stage_clear(game_ref, bonus=50000)

    def _update_stage_2(self, dt, game_ref):
        """STAGE 2: Asteroid Fortress - Danmaku Belt & Goliath Destroyer"""
        t = self.stage_timer

        # Wave 1: Infiltration Squadrons
        if t >= 2.5 and self.wave_step == 0:
            self.wave_step = 1
            for i in range(6):
                game_ref.enemies.append(DroneScout(60 + i * 115, -20 - i * 30, direction=1 if i % 2 == 0 else -1))

        # Wave 2: Twin Snipers & Danmaku Orb
        elif t >= 10.0 and self.wave_step == 1:
            self.wave_step = 2
            game_ref.enemies.append(DanmakuOrb(PLAY_AREA_WIDTH / 2, -40))
            game_ref.enemies.append(LaserSniper(130, -30))
            game_ref.enemies.append(LaserSniper(PLAY_AREA_WIDTH - 130, -30))

        # Wave 3: Heavy Mid-Boss: Goliath Destroyer
        elif t >= 22.0 and self.wave_step == 2:
            self.wave_step = 3
            game_ref.enemies.append(BarrierDestroyer(PLAY_AREA_WIDTH / 2, -60))
            game_ref.vfx.trigger_flash(COLOR_RED, 190)
            game_ref.vfx.add_trauma(0.4)
            game_ref.vfx.add_floating_text("WARNING: GOLIATH FORTRESS DETECTED", PLAY_AREA_WIDTH / 2 - 150, 180, color=COLOR_RED, is_crit=True)

        # Wave 4: Quad Cruiser Spread
        elif t >= 42.0 and self.wave_step == 3:
            self.wave_step = 4
            game_ref.enemies.append(AssaultCruiser(140, -40))
            game_ref.enemies.append(AssaultCruiser(PLAY_AREA_WIDTH - 140, -40))
            game_ref.enemies.append(DanmakuOrb(PLAY_AREA_WIDTH / 2, -50))

        # Wave 5: Elite Command Escort
        elif t >= 56.0 and self.wave_step == 4:
            self.wave_step = 5
            game_ref.enemies.append(EliteInterceptor(180, -50))
            game_ref.enemies.append(EliteInterceptor(PLAY_AREA_WIDTH - 180, -50))

        # Wave 6: Final Fortress Defense Line
        elif t >= 68.0 and self.wave_step == 5:
            self.wave_step = 6
            game_ref.enemies.append(LaserSniper(PLAY_AREA_WIDTH / 2, -30))
            game_ref.enemies.append(AssaultCruiser(160, -40))
            game_ref.enemies.append(AssaultCruiser(PLAY_AREA_WIDTH - 160, -40))

        # Stage 2 Complete Trigger!
        elif t >= 82.0 and self.wave_step == 6 and len(game_ref.enemies) == 0:
            self.wave_step = 7
            self._trigger_stage_clear(game_ref, bonus=100000)

    def _update_stage_3(self, dt, game_ref):
        """STAGE 3: Astral Citadel - Final Flagship Showdown"""
        t = self.stage_timer

        # Wave 1: Citadel Honor Guard
        if t >= 2.5 and self.wave_step == 0:
            self.wave_step = 1
            game_ref.enemies.append(EliteInterceptor(PLAY_AREA_WIDTH / 2, -50))
            game_ref.enemies.append(LaserSniper(120, -30))
            game_ref.enemies.append(LaserSniper(PLAY_AREA_WIDTH - 120, -30))

        # Wave 2: Danmaku Array
        elif t >= 14.0 and self.wave_step == 1:
            self.wave_step = 2
            game_ref.enemies.append(DanmakuOrb(180, -40))
            game_ref.enemies.append(DanmakuOrb(PLAY_AREA_WIDTH - 180, -40))
            game_ref.enemies.append(AssaultCruiser(PLAY_AREA_WIDTH / 2, -50))

        # Wave 3: FINAL BOSS ENCOUNTER: ASTRAL DREADNOUGHT // AETHEL-01
        elif t >= 26.0 and self.wave_step == 2 and len(game_ref.enemies) == 0:
            self.wave_step = 3
            game_ref.boss_spawned = True
            game_ref.audio.start_track("boss")
            game_ref.audio.play('alarm')
            game_ref.vfx.trigger_flash((255, 30, 60), 240)
            game_ref.vfx.add_trauma(0.85)
            self.trigger_stage_banner("ALERT // FLAGSHIP APPROACHING", "ASTRAL DREADNOUGHT // AETHEL-01", color=COLOR_RED)
            game_ref.boss = AstralDreadnought(PLAY_AREA_WIDTH / 2, -140, start_phase=1)

    def _trigger_stage_clear(self, game_ref, bonus=50000):
        pts = game_ref.add_score(bonus)
        self.is_stage_transitioning = True
        self.transition_timer = 3.5
        game_ref.audio.play('powerup')
        game_ref.vfx.trigger_flash(COLOR_GOLD, 200)
        self.trigger_stage_banner(f"STAGE {self.stage_number} COMPLETE!", f"STAGE CLEAR BONUS +{pts:,}", color=COLOR_GOLD)

    def draw_banner(self, surface):
        if self.banner_alpha <= 0:
            return

        font_large = pygame.font.Font(None, 40)
        font_sub = pygame.font.Font(None, 24)

        cx = PLAY_AREA_WIDTH // 2
        cy = 180

        alpha = int(self.banner_alpha)

        # Background Banner Stripe
        bar_surf = pygame.Surface((PLAY_AREA_WIDTH, 70), pygame.SRCALPHA)
        bar_surf.fill((6, 10, 20, int(alpha * 0.75)))
        pygame.draw.line(bar_surf, (*self.banner_color[:3], alpha), (0, 0), (PLAY_AREA_WIDTH, 0), 2)
        pygame.draw.line(bar_surf, (*self.banner_color[:3], alpha), (0, 68), (PLAY_AREA_WIDTH, 68), 2)
        surface.blit(bar_surf, (0, cy - 35))

        # Title
        t_surf = font_large.render(self.banner_text, True, self.banner_color)
        t_surf.set_alpha(alpha)
        surface.blit(t_surf, (cx - t_surf.get_width() // 2, cy - 24))

        # Subtitle
        if self.banner_sub:
            s_surf = font_sub.render(self.banner_sub, True, COLOR_WHITE)
            s_surf.set_alpha(alpha)
            surface.blit(s_surf, (cx - s_surf.get_width() // 2, cy + 12))
