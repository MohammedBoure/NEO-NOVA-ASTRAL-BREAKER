"""
Visual Effects (VFX) & Game Juice Engine 2.0
Implements multi-layer bloom glowing particles, directional spark physics, chromatic shockwaves,
hexagonal kinetic shield forcefields, floating combat text, low-health vignettes,
trauma-based screen shake, and hitstop freeze frames.
"""
import math
import random
import pygame
from src.config import (
    COLOR_WHITE, COLOR_CYAN, COLOR_YELLOW, COLOR_NEON_PINK,
    COLOR_ORANGE, COLOR_GREEN, COLOR_PURPLE, COLOR_RED, COLOR_GOLD
)

class GlowCache:
    """Pre-renders radial glow textures for maximum performance and vibrant bloom visuals."""
    _cache = {}

    @classmethod
    def get_glow_surf(cls, radius, color, alpha=100):
        radius = max(2, int(radius))
        key = (radius, color[:3], int(alpha))
        if key in cls._cache:
            return cls._cache[key]

        surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        r, g, b = color[:3]
        for step in range(radius, 0, -max(1, radius // 8)):
            step_alpha = int(alpha * ((1.0 - step / radius) ** 1.6))
            if step_alpha > 0:
                pygame.draw.circle(surf, (r, g, b, step_alpha), (radius, radius), step)

        cls._cache[key] = surf
        return surf

class Particle:
    def __init__(self, x, y, vx, vy, color, size, lifetime, decay_rate=0.96, shape="circle", glow=True, gravity=0.0):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.max_life = lifetime
        self.life = lifetime
        self.decay_rate = decay_rate
        self.shape = shape
        self.glow = glow
        self.gravity = gravity

    def update(self, dt):
        self.x += self.vx * (dt * 60)
        self.y += self.vy * (dt * 60)
        self.vy += self.gravity * (dt * 60)
        self.vx *= self.decay_rate
        self.vy *= self.decay_rate
        self.life -= dt
        return self.life > 0

    def draw(self, surface):
        if self.life <= 0:
            return
        life_ratio = max(0.0, min(1.0, self.life / self.max_life))
        alpha = int(255 * (life_ratio ** 1.2))
        current_size = max(1.0, self.size * life_ratio)

        # Draw glowing halo
        if self.glow and current_size > 1.8:
            glow_rad = int(current_size * 2.8)
            glow_surf = GlowCache.get_glow_surf(glow_rad, self.color, alpha=int(alpha * 0.45))
            surface.blit(glow_surf, (int(self.x - glow_rad), int(self.y - glow_rad)), special_flags=pygame.BLEND_ADD)

        if self.shape == "circle":
            p_surf = pygame.Surface((int(current_size * 2 + 2), int(current_size * 2 + 2)), pygame.SRCALPHA)
            r, g, b = self.color[:3]
            pygame.draw.circle(p_surf, (r, g, b, alpha), (int(current_size + 1), int(current_size + 1)), int(current_size))
            pygame.draw.circle(p_surf, (255, 255, 255, int(alpha * 0.8)), (int(current_size + 1), int(current_size + 1)), max(1, int(current_size * 0.4)))
            surface.blit(p_surf, (int(self.x - current_size - 1), int(self.y - current_size - 1)))

        elif self.shape == "spark":
            speed = math.hypot(self.vx, self.vy)
            if speed > 0.1:
                angle = math.atan2(self.vy, self.vx)
                length = current_size * 3.2
                ex = self.x + math.cos(angle) * length
                ey = self.y + math.sin(angle) * length
                pygame.draw.line(surface, self.color, (int(self.x), int(self.y)), (int(ex), int(ey)), max(1, int(current_size * 0.8)))
                pygame.draw.line(surface, COLOR_WHITE, (int(self.x), int(self.y)), (int(ex), int(ey)), 1)

class Shockwave:
    def __init__(self, x, y, max_radius=80, color=COLOR_CYAN, duration=0.4, width=3):
        self.x = x
        self.y = y
        self.max_radius = max_radius
        self.radius = 4.0
        self.color = color
        self.duration = duration
        self.elapsed = 0.0
        self.width = width

    def update(self, dt):
        self.elapsed += dt
        progress = self.elapsed / self.duration
        self.radius = 4.0 + (self.max_radius - 4.0) * (1.0 - (1.0 - progress) ** 2)
        return self.elapsed < self.duration

    def draw(self, surface):
        if self.elapsed >= self.duration:
            return
        progress = self.elapsed / self.duration
        alpha = int(255 * (1.0 - progress))
        rad = int(self.radius)
        if rad <= 2:
            return
        
        surf = pygame.Surface((rad * 2 + 6, rad * 2 + 6), pygame.SRCALPHA)
        r, g, b = self.color[:3]
        line_w = max(1, int(self.width * (1.0 - progress)))
        pygame.draw.circle(surf, (r, g, b, alpha), (rad + 3, rad + 3), rad, line_w)
        pygame.draw.circle(surf, (255, 255, 255, min(255, int(alpha * 1.2))), (rad + 3, rad + 3), max(1, rad - 2), 1)
        surface.blit(surf, (int(self.x - rad - 3), int(self.y - rad - 3)), special_flags=pygame.BLEND_ADD)

class FloatingText:
    def __init__(self, text, x, y, color=COLOR_WHITE, font_size=20, duration=0.85, is_crit=False):
        self.text = str(text)
        self.x = x
        self.y = y
        self.vy = -50.0 if not is_crit else -75.0
        self.color = color
        self.duration = duration
        self.elapsed = 0.0
        self.font = pygame.font.Font(None, font_size if not is_crit else int(font_size * 1.4))
        self.is_crit = is_crit

    def update(self, dt):
        self.elapsed += dt
        self.y += self.vy * dt
        self.vy += 35.0 * dt
        return self.elapsed < self.duration

    def draw(self, surface):
        if self.elapsed >= self.duration:
            return
        progress = self.elapsed / self.duration
        alpha = int(255 * (1.0 - progress ** 1.8))
        scale = 1.3 - 0.3 * progress if self.is_crit else 1.0

        txt_surf = self.font.render(self.text, True, self.color)
        shadow_surf = self.font.render(self.text, True, (6, 8, 14))

        if scale != 1.0:
            w, h = txt_surf.get_size()
            nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
            txt_surf = pygame.transform.scale(txt_surf, (nw, nh))
            shadow_surf = pygame.transform.scale(shadow_surf, (nw, nh))

        txt_surf.set_alpha(alpha)
        shadow_surf.set_alpha(alpha)

        surface.blit(shadow_surf, (int(self.x + 2), int(self.y + 2)))
        surface.blit(txt_surf, (int(self.x), int(self.y)))

class HexForceField:
    """Renders an animated glowing hexagonal forcefield barrier around the player."""
    @staticmethod
    def draw_shield(surface, x, y, radius=32, color=COLOR_CYAN, health_ratio=1.0, impact_timer=0.0):
        hex_surf = pygame.Surface((radius * 2 + 10, radius * 2 + 10), pygame.SRCALPHA)
        cx, cy = radius + 5, radius + 5
        t = pygame.time.get_ticks() * 0.004

        base_alpha = int(50 + 40 * math.sin(t * 2))
        if impact_timer > 0:
            base_alpha = min(255, base_alpha + int(impact_timer * 350))

        # Hexagon vertices
        points = []
        for i in range(6):
            ang = (i * math.pi / 3) + math.sin(t) * 0.1
            px = cx + math.cos(ang) * radius
            py = cy + math.sin(ang) * radius
            points.append((px, py))

        r, g, b = color[:3]
        pygame.draw.polygon(hex_surf, (r, g, b, int(base_alpha * 0.3)), points)
        pygame.draw.polygon(hex_surf, (r, g, b, base_alpha), points, 2)
        pygame.draw.circle(hex_surf, (255, 255, 255, int(base_alpha * 0.7)), (int(cx), int(cy)), int(radius * 0.85), 1)

        surface.blit(hex_surf, (int(x - cx), int(y - cy)), special_flags=pygame.BLEND_ADD)

class VFXManager:
    def __init__(self):
        self.particles = []
        self.shockwaves = []
        self.floating_texts = []
        self.trauma = 0.0
        self.flash_alpha = 0
        self.flash_color = (255, 255, 255)
        self.hitstop_frames = 0

    def add_trauma(self, amount):
        self.trauma = min(1.0, self.trauma + amount)

    def trigger_hitstop(self, frames=4):
        self.hitstop_frames = max(self.hitstop_frames, frames)

    def trigger_flash(self, color=(255, 255, 255), intensity=200):
        self.flash_color = color
        self.flash_alpha = intensity

    def spawn_explosion(self, x, y, size=1.0, color=COLOR_YELLOW):
        count = int(28 * size)
        self.add_trauma(0.20 * size)
        self.shockwaves.append(Shockwave(x, y, max_radius=int(65 * size), color=color, duration=0.35 * size))

        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(3.0, 10.0) * size
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            col = random.choice([color, COLOR_WHITE, COLOR_ORANGE, COLOR_NEON_PINK])
            p_size = random.uniform(2.5, 6.0) * size
            lifetime = random.uniform(0.25, 0.70) * size
            self.particles.append(Particle(
                x, y, vx, vy, col, p_size, lifetime,
                shape="spark" if random.random() < 0.45 else "circle",
                gravity=0.08 * size
            ))

    def spawn_laser_sparks(self, x, y, normal_angle, color=COLOR_CYAN):
        for _ in range(5):
            spread = random.uniform(-0.8, 0.8)
            angle = normal_angle + spread
            speed = random.uniform(2.5, 6.0)
            self.particles.append(Particle(
                x, y,
                math.cos(angle) * speed,
                math.sin(angle) * speed,
                color,
                random.uniform(1.8, 3.5),
                random.uniform(0.14, 0.28),
                shape="spark"
            ))

    def spawn_graze_burst(self, x, y):
        for _ in range(10):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1.8, 4.5)
            self.particles.append(Particle(
                x, y,
                math.cos(angle) * speed,
                math.sin(angle) * speed,
                COLOR_CYAN,
                random.uniform(2.0, 4.0),
                0.24,
                decay_rate=0.91,
                glow=True
            ))

    def spawn_hyper_burst(self, x, y):
        self.shockwaves.append(Shockwave(x, y, max_radius=180, color=COLOR_GOLD, duration=0.5, width=4))
        for _ in range(30):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(4.0, 11.0)
            self.particles.append(Particle(
                x, y,
                math.cos(angle) * speed,
                math.sin(angle) * speed,
                random.choice([COLOR_GOLD, COLOR_WHITE, COLOR_CYAN, COLOR_NEON_PINK]),
                random.uniform(3.0, 6.0),
                0.45,
                decay_rate=0.92
            ))

    def add_floating_text(self, text, x, y, color=COLOR_WHITE, is_crit=False):
        self.floating_texts.append(FloatingText(text, x, y, color, is_crit=is_crit))

    def update(self, dt):
        if self.hitstop_frames > 0:
            self.hitstop_frames -= 1
            return True

        if self.trauma > 0:
            self.trauma = max(0.0, self.trauma - 1.5 * dt)

        if self.flash_alpha > 0:
            self.flash_alpha = max(0, self.flash_alpha - int(650 * dt))

        self.particles = [p for p in self.particles if p.update(dt)]
        self.shockwaves = [s for s in self.shockwaves if s.update(dt)]
        self.floating_texts = [t for t in self.floating_texts if t.update(dt)]
        return False

    def get_shake_offset(self):
        if self.trauma <= 0:
            return 0, 0
        shake_intensity = (self.trauma ** 2) * 18.0
        ox = random.uniform(-1, 1) * shake_intensity
        oy = random.uniform(-1, 1) * shake_intensity
        return int(ox), int(oy)

    def draw(self, surface):
        for s in self.shockwaves:
            s.draw(surface)
        for p in self.particles:
            p.draw(surface)
        for t in self.floating_texts:
            t.draw(surface)

        if self.flash_alpha > 0:
            flash_surf = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            r, g, b = self.flash_color[:3]
            flash_surf.fill((r, g, b, min(255, self.flash_alpha)))
            surface.blit(flash_surf, (0, 0), special_flags=pygame.BLEND_ADD)
