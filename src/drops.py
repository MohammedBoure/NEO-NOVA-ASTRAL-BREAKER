"""
Collectibles & Power-up Drops System 2.0
Includes Power Cores, Score Gems, Bomb Restores, Shield Cells, Health Repair Nanites,
and Hyper Stars. Features magnetic attraction and glowing vector gem visuals.
"""
import math
import random
import pygame
from src.config import (
    PLAY_AREA_WIDTH, PLAY_AREA_HEIGHT, COLOR_CYAN, COLOR_YELLOW,
    COLOR_GREEN, COLOR_PURPLE, COLOR_GOLD, COLOR_WHITE, COLOR_RED, COLOR_EMERALD
)
from src.vfx import GlowCache

class DropItem:
    def __init__(self, x, y, item_type="score", value=100):
        self.x = x
        self.y = y
        self.item_type = item_type  # "score", "power", "bomb", "shield", "heal", "hyper"
        self.value = value
        self.vx = random.uniform(-1.8, 1.8)
        self.vy = random.uniform(-4.5, -1.2)  # Upward pop
        self.gravity = 0.12
        self.active = True
        self.radius = 9
        self.angle = random.uniform(0, math.pi * 2)

        # Color schemes & symbols
        if self.item_type == "score":
            self.color = COLOR_GOLD
            self.letter = "S"
        elif self.item_type == "power":
            self.color = COLOR_RED
            self.letter = "P"
        elif self.item_type == "bomb":
            self.color = COLOR_EMERALD
            self.letter = "B"
        elif self.item_type == "shield":
            self.color = COLOR_CYAN
            self.letter = "S"
        elif self.item_type == "heal":
            self.color = COLOR_GREEN
            self.letter = "+"
        elif self.item_type == "hyper":
            self.color = COLOR_PURPLE
            self.letter = "★"
        else:
            self.color = COLOR_WHITE
            self.letter = "?"

    def update(self, dt, player_x, player_y, magnet_range=180):
        dx = player_x - self.x
        dy = player_y - self.y
        dist = math.hypot(dx, dy)

        if dist < magnet_range:
            speed = 11.0 * (1.0 - dist / (magnet_range + 60)) + 4.5
            angle = math.atan2(dy, dx)
            self.vx = math.cos(angle) * speed
            self.vy = math.sin(angle) * speed
        else:
            self.vy += self.gravity * (dt * 60)
            self.vx *= 0.98

        self.x += self.vx * (dt * 60)
        self.y += self.vy * (dt * 60)
        self.angle += 3.5 * dt

        if (self.y > PLAY_AREA_HEIGHT + 35 or self.x < -35 or
            self.x > PLAY_AREA_WIDTH + 35):
            self.active = False

    def draw(self, surface):
        if not self.active:
            return

        cx, cy = int(self.x), int(self.y)
        size = self.radius

        # Soft glow halo
        glow_surf = GlowCache.get_glow_surf(size * 2, self.color, alpha=100)
        surface.blit(glow_surf, (cx - size * 2, cy - size * 2), special_flags=pygame.BLEND_ADD)

        # Rotating Gem Diamond
        pts = [
            (cx, cy - size - 2),
            (cx + size, cy),
            (cx, cy + size + 2),
            (cx - size, cy)
        ]
        pygame.draw.polygon(surface, self.color, pts)
        pygame.draw.polygon(surface, COLOR_WHITE, pts, 2)

        # Symbol Label
        font = pygame.font.Font(None, 16)
        txt = font.render(self.letter, True, (8, 10, 18))
        surface.blit(txt, (cx - txt.get_width() // 2, cy - txt.get_height() // 2))
