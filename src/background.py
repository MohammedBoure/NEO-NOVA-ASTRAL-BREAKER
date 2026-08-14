"""
Background & Space Parallax Environment 2.0
Generates high-definition multi-layer cosmic nebulae, twinkling starfields,
hyperspace warp speed streaks, and floating interactive stardust.
"""
import math
import random
import pygame
from src.config import (
    PLAY_AREA_WIDTH, PLAY_AREA_HEIGHT, COLOR_BG, COLOR_BG_DARK,
    COLOR_CYAN, COLOR_PURPLE, COLOR_BLUE, COLOR_WHITE, COLOR_GOLD
)

class Star:
    def __init__(self, x, y, speed, size, color):
        self.x = x
        self.y = y
        self.speed = speed
        self.size = size
        self.color = color
        self.twinkle_offset = random.uniform(0, math.pi * 2)

    def update(self, dt, speed_multiplier=1.0):
        self.y += self.speed * speed_multiplier * (dt * 60)
        if self.y > PLAY_AREA_HEIGHT + 10:
            self.y = -5
            self.x = random.randint(0, PLAY_AREA_WIDTH)

class NebulaCloud:
    def __init__(self, x, y, radius, color, speed):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.speed = speed
        self.drift_angle = random.uniform(0, math.pi * 2)

        # Pre-render soft glowing volumetric nebula texture
        self.surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        r, g, b = color[:3]
        for r_step in range(radius, 0, -max(4, radius // 12)):
            alpha = int(22 * ((1.0 - r_step / radius) ** 1.8))
            if alpha > 0:
                pygame.draw.circle(self.surf, (r, g, b, alpha), (radius, radius), r_step)

    def update(self, dt, speed_multiplier=1.0):
        self.y += self.speed * speed_multiplier * (dt * 60)
        self.drift_angle += 0.3 * dt
        self.x += math.sin(self.drift_angle) * 0.2 * (dt * 60)

        if self.y - self.radius > PLAY_AREA_HEIGHT:
            self.y = -self.radius
            self.x = random.randint(0, PLAY_AREA_WIDTH)

    def draw(self, surface):
        surface.blit(self.surf, (int(self.x - self.radius), int(self.y - self.radius)), special_flags=pygame.BLEND_ADD)

class Stardust:
    def __init__(self):
        self.x = random.randint(0, PLAY_AREA_WIDTH)
        self.y = random.randint(0, PLAY_AREA_HEIGHT)
        self.speed = random.uniform(0.3, 0.8)
        self.size = random.uniform(1.0, 2.2)
        self.color = random.choice([(140, 180, 255), (255, 160, 220), (160, 255, 230)])
        self.alpha = random.randint(80, 180)

    def update(self, dt, speed_mult=1.0):
        self.y += self.speed * speed_mult * (dt * 60)
        if self.y > PLAY_AREA_HEIGHT:
            self.y = 0
            self.x = random.randint(0, PLAY_AREA_WIDTH)

    def draw(self, surface):
        s_surf = pygame.Surface((4, 4), pygame.SRCALPHA)
        r, g, b = self.color
        pygame.draw.circle(s_surf, (r, g, b, self.alpha), (2, 2), int(self.size))
        surface.blit(s_surf, (int(self.x - 2), int(self.y - 2)))

class SpaceBackground:
    def __init__(self):
        self.stars = []
        self.nebulas = []
        self.dust_particles = [Stardust() for _ in range(40)]
        self.speed_multiplier = 1.0
        self.warp_factor = 0.0

        # Layer 1: Distant faint micro-stars
        for _ in range(90):
            x = random.randint(0, PLAY_AREA_WIDTH)
            y = random.randint(0, PLAY_AREA_HEIGHT)
            self.stars.append(Star(x, y, random.uniform(0.3, 0.7), 1, (100, 120, 160)))

        # Layer 2: Midground stars
        for _ in range(60):
            x = random.randint(0, PLAY_AREA_WIDTH)
            y = random.randint(0, PLAY_AREA_HEIGHT)
            self.stars.append(Star(x, y, random.uniform(1.0, 2.0), 1.5, (170, 200, 255)))

        # Layer 3: Foreground bright fast stars
        for _ in range(35):
            x = random.randint(0, PLAY_AREA_WIDTH)
            y = random.randint(0, PLAY_AREA_HEIGHT)
            self.stars.append(Star(x, y, random.uniform(2.5, 4.5), 2.0, COLOR_WHITE))

        # Layer 4: Nebulae clouds
        nebula_colors = [
            (15, 60, 140),   # Deep Blue
            (110, 20, 130),  # Cyber Magenta
            (0, 95, 120),    # Cyan Aurora
            (140, 60, 20),   # Solar Flare Amber
            (20, 110, 80)    # Emerald Rift
        ]
        for _ in range(5):
            x = random.randint(0, PLAY_AREA_WIDTH)
            y = random.randint(0, PLAY_AREA_HEIGHT)
            rad = random.randint(140, 220)
            col = random.choice(nebula_colors)
            self.nebulas.append(NebulaCloud(x, y, rad, col, random.uniform(0.18, 0.45)))

    def update(self, dt, is_boss=False, is_hyper=False):
        target_speed = 3.2 if is_hyper else (2.4 if is_boss else 1.0)
        self.speed_multiplier += (target_speed - self.speed_multiplier) * 2.5 * dt

        for n in self.nebulas:
            n.update(dt, self.speed_multiplier)

        for s in self.stars:
            s.update(dt, self.speed_multiplier)

        for d in self.dust_particles:
            d.update(dt, self.speed_multiplier)

    def draw(self, surface):
        surface.fill(COLOR_BG)

        # Draw Nebulas
        for n in self.nebulas:
            n.draw(surface)

        # Draw Stardust
        for d in self.dust_particles:
            d.draw(surface)

        # Draw Stars & Warp Streaks
        ticks = pygame.time.get_ticks() * 0.003
        for s in self.stars:
            if self.speed_multiplier > 1.5:
                # Warp stretch lines
                streak_len = max(4.0, s.speed * self.speed_multiplier * 4.0)
                pygame.draw.line(surface, s.color, (int(s.x), int(s.y)), (int(s.x), int(s.y - streak_len)), int(s.size))
            else:
                twinkle = 0.7 + 0.3 * math.sin(ticks * 2 + s.twinkle_offset)
                r, g, b = s.color
                t_col = (int(r * twinkle), int(g * twinkle), int(b * twinkle))
                if s.size > 1.5:
                    pygame.draw.circle(surface, t_col, (int(s.x), int(s.y)), int(s.size))
                else:
                    surface.set_at((int(s.x), int(s.y)), t_col)
