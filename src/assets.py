"""
NEO NOVA: ASTRAL BREAKER // ASSET PIPELINE & RESOURCE MANAGER
Procedurally generates, renders, caches, and exports high-definition sprite assets
for player ships, enemy craft, bosses, projectiles, powerup gems, and UI icons.
Ensures distinct, high-contrast, visually clear silhouettes for all game entities.
"""
import os
import math
import pygame
from src.config import (
    COLOR_CYAN, COLOR_CYAN_GLOW, COLOR_NEON_PINK, COLOR_NEON_MAGENTA,
    COLOR_YELLOW, COLOR_ORANGE, COLOR_RED, COLOR_PURPLE, COLOR_GREEN,
    COLOR_BLUE, COLOR_GOLD, COLOR_EMERALD, COLOR_WHITE, COLOR_GRAY_DARK
)

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")

class AssetManager:
    _instance = None
    _surfaces = {}

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        self._ensure_asset_dirs()
        self._generate_and_save_all_assets()
        self._load_all_assets()

    def _ensure_asset_dirs(self):
        subdirs = ["ships", "enemies", "bosses", "bullets", "drops", "icons"]
        for sub in subdirs:
            path = os.path.join(ASSETS_DIR, sub)
            os.makedirs(path, exist_ok=True)

    def get(self, key):
        """Retrieve a cached Pygame surface by asset key."""
        return self._surfaces.get(key)

    def _generate_and_save_all_assets(self):
        """Generates all sprite surfaces and saves them to PNG files if they don't already exist."""
        # 1. Player Ships
        self._generate_ship_valkyrie()
        self._generate_ship_phantom()
        self._generate_ship_titan()
        self._generate_ship_solaris()
        self._generate_ship_drone()
        self._generate_ship_aegis()

        # 2. Enemies
        self._generate_enemy_drone()
        self._generate_enemy_cruiser()
        self._generate_enemy_sniper()
        self._generate_enemy_danmaku_orb()
        self._generate_enemy_elite()
        self._generate_enemy_barrier_destroyer()

        # 3. Bosses
        self._generate_boss_dreadnought()
        self._generate_boss_core()

        # 4. Bullets & Projectiles
        self._generate_bullets_player()
        self._generate_bullets_enemy()

        # 5. Drops & Gems
        self._generate_drops()

        # 6. UI Icons
        self._generate_icons()

    def _save_surface(self, surf, subfolder, filename):
        path = os.path.join(ASSETS_DIR, subfolder, filename)
        pygame.image.save(surf, path)
        key = f"{subfolder}/{filename[:-4]}"
        self._surfaces[key] = surf

    def _load_all_assets(self):
        """Loads all saved PNG assets into memory."""
        subdirs = ["ships", "enemies", "bosses", "bullets", "drops", "icons"]
        for sub in subdirs:
            folder = os.path.join(ASSETS_DIR, sub)
            if not os.path.exists(folder):
                continue
            for f in os.listdir(folder):
                if f.endswith(".png"):
                    key = f"{sub}/{f[:-4]}"
                    file_path = os.path.join(folder, f)
                    try:
                        surf = pygame.image.load(file_path).convert_alpha()
                        self._surfaces[key] = surf
                    except Exception:
                        pass

    # =========================================================================
    # PLAYER SHIP SPRITE GENERATORS
    # =========================================================================
    def _generate_ship_valkyrie(self):
        w, h = 64, 64
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2

        # Aerodynamic Interceptor Hull
        pts = [
            (cx, 6), (cx + 6, 18), (cx + 24, 44), (cx + 16, 52),
            (cx + 8, 44), (cx, 48), (cx - 8, 44), (cx - 16, 52),
            (cx - 24, 44), (cx - 6, 18)
        ]
        pygame.draw.polygon(surf, (14, 22, 38), pts)
        pygame.draw.polygon(surf, COLOR_CYAN, pts, 2)

        # Wing Inlays
        pygame.draw.line(surf, COLOR_BLUE, (cx + 10, 28), (cx + 20, 42), 2)
        pygame.draw.line(surf, COLOR_BLUE, (cx - 10, 28), (cx - 20, 42), 2)

        # Cockpit canopy (glossy white/cyan)
        pygame.draw.ellipse(surf, (230, 250, 255), (cx - 4, 18, 8, 18))
        pygame.draw.ellipse(surf, COLOR_CYAN_GLOW, (cx - 4, 18, 8, 18), 1)

        # Twin engine exhausts
        pygame.draw.rect(surf, COLOR_CYAN, (cx - 11, 46, 5, 4), border_radius=1)
        pygame.draw.rect(surf, COLOR_CYAN, (cx + 6, 46, 5, 4), border_radius=1)

        self._save_surface(surf, "ships", "valkyrie.png")

    def _generate_ship_phantom(self):
        w, h = 64, 64
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2

        # Razor-sharp stealth needle striker
        pts = [
            (cx, 4), (cx + 4, 20), (cx + 26, 48), (cx + 14, 46),
            (cx + 6, 40), (cx, 46), (cx - 6, 40), (cx - 14, 46),
            (cx - 26, 48), (cx - 4, 20)
        ]
        pygame.draw.polygon(surf, (26, 10, 24), pts)
        pygame.draw.polygon(surf, COLOR_NEON_PINK, pts, 2)

        # Tachyon Stabilizer Edges
        pygame.draw.line(surf, COLOR_PURPLE, (cx + 5, 14), (cx + 22, 44), 2)
        pygame.draw.line(surf, COLOR_PURPLE, (cx - 5, 14), (cx - 22, 44), 2)

        # Sleek Canopy
        pygame.draw.polygon(surf, COLOR_WHITE, [(cx, 16), (cx + 3, 30), (cx, 34), (cx - 3, 30)])

        # Afterburner Port
        pygame.draw.rect(surf, COLOR_NEON_MAGENTA, (cx - 4, 44, 8, 4), border_radius=1)

        self._save_surface(surf, "ships", "phantom.png")

    def _generate_ship_titan(self):
        w, h = 64, 64
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2

        # Armored Heavy Dread-Gunship
        pts = [
            (cx, 10), (cx + 14, 18), (cx + 26, 26), (cx + 24, 52),
            (cx + 12, 46), (cx, 52), (cx - 12, 46), (cx - 24, 52),
            (cx - 26, 26), (cx - 14, 18)
        ]
        pygame.draw.polygon(surf, (34, 26, 12), pts)
        pygame.draw.polygon(surf, COLOR_YELLOW, pts, 2)

        # Quad Heavy Vulcan Barrels
        pygame.draw.rect(surf, COLOR_ORANGE, (cx - 18, 12, 4, 14), border_radius=1)
        pygame.draw.rect(surf, COLOR_ORANGE, (cx + 14, 12, 4, 14), border_radius=1)
        pygame.draw.rect(surf, COLOR_YELLOW, (cx - 8, 8, 3, 16), border_radius=1)
        pygame.draw.rect(surf, COLOR_YELLOW, (cx + 5, 8, 3, 16), border_radius=1)

        # Reinforced Armored Canopy
        pygame.draw.polygon(surf, COLOR_WHITE, [(cx, 22), (cx + 6, 32), (cx, 38), (cx - 6, 32)])

        self._save_surface(surf, "ships", "titan.png")

    def _generate_ship_solaris(self):
        w, h = 64, 64
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2

        # Prismatic Crystalline Wave Craft
        pts = [
            (cx, 4), (cx + 8, 16), (cx + 26, 36), (cx + 18, 48),
            (cx + 8, 42), (cx, 50), (cx - 8, 42), (cx - 18, 48),
            (cx - 26, 36), (cx - 8, 16)
        ]
        pygame.draw.polygon(surf, (12, 32, 22), pts)
        pygame.draw.polygon(surf, COLOR_GREEN, pts, 2)

        # Crystalline Facets
        pygame.draw.polygon(surf, COLOR_GOLD, [(cx, 16), (cx + 12, 34), (cx, 42), (cx - 12, 34)], 1)
        pygame.draw.circle(surf, COLOR_EMERALD, (cx, 28), 5)
        pygame.draw.circle(surf, COLOR_WHITE, (cx, 28), 2)

        self._save_surface(surf, "ships", "solaris.png")

    def _generate_ship_drone(self):
        w, h = 24, 24
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2
        pygame.draw.circle(surf, (20, 30, 48), (cx, cy), 9)
        pygame.draw.circle(surf, COLOR_CYAN, (cx, cy), 9, 2)
        pygame.draw.circle(surf, COLOR_WHITE, (cx, cy), 4)
        pygame.draw.line(surf, COLOR_CYAN, (cx, 2), (cx, 6), 2)
        self._save_surface(surf, "ships", "drone.png")

    def _generate_ship_aegis(self):
        w, h = 28, 28
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2
        pygame.draw.polygon(surf, (40, 32, 10), [(cx, 3), (cx + 10, 9), (cx + 10, 19), (cx, 25), (cx - 10, 19), (cx - 10, 9)])
        pygame.draw.polygon(surf, COLOR_YELLOW, [(cx, 3), (cx + 10, 9), (cx + 10, 19), (cx, 25), (cx - 10, 19), (cx - 10, 9)], 2)
        pygame.draw.circle(surf, COLOR_WHITE, (cx, cy), 3)
        self._save_surface(surf, "ships", "aegis.png")

    # =========================================================================
    # ENEMY SPRITE GENERATORS
    # =========================================================================
    def _generate_enemy_drone(self):
        w, h = 40, 40
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2
        pts = [(cx, 34), (cx + 16, 8), (cx + 8, 14), (cx, 10), (cx - 8, 14), (cx - 16, 8)]
        pygame.draw.polygon(surf, (34, 28, 14), pts)
        pygame.draw.polygon(surf, COLOR_YELLOW, pts, 2)
        pygame.draw.circle(surf, COLOR_ORANGE, (cx, 20), 4)
        pygame.draw.circle(surf, COLOR_WHITE, (cx, 20), 2)
        self._save_surface(surf, "enemies", "drone_scout.png")

    def _generate_enemy_cruiser(self):
        w, h = 56, 56
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2
        pts = [
            (cx, 48), (cx + 24, 28), (cx + 20, 8), (cx + 10, 12),
            (cx, 6), (cx - 10, 12), (cx - 20, 8), (cx - 24, 28)
        ]
        pygame.draw.polygon(surf, (38, 14, 26), pts)
        pygame.draw.polygon(surf, COLOR_NEON_PINK, pts, 2)
        # Turret Ports
        pygame.draw.rect(surf, COLOR_NEON_MAGENTA, (cx - 14, 20, 6, 12), border_radius=1)
        pygame.draw.rect(surf, COLOR_NEON_MAGENTA, (cx + 8, 20, 6, 12), border_radius=1)
        pygame.draw.circle(surf, COLOR_WHITE, (cx, 24), 5)
        self._save_surface(surf, "enemies", "assault_cruiser.png")

    def _generate_enemy_sniper(self):
        w, h = 50, 50
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2
        pts = [
            (cx, 46), (cx + 6, 26), (cx + 20, 12), (cx + 14, 6),
            (cx, 16), (cx - 14, 6), (cx - 20, 12), (cx - 6, 26)
        ]
        pygame.draw.polygon(surf, (40, 22, 12), pts)
        pygame.draw.polygon(surf, COLOR_ORANGE, pts, 2)
        # Optical Sniper Lens
        pygame.draw.circle(surf, COLOR_RED, (cx, 32), 4)
        pygame.draw.circle(surf, COLOR_WHITE, (cx, 32), 2)
        pygame.draw.line(surf, COLOR_YELLOW, (cx, 36), (cx, 46), 2)
        self._save_surface(surf, "enemies", "laser_sniper.png")

    def _generate_enemy_danmaku_orb(self):
        w, h = 52, 52
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2
        # Rotating Danmaku Sphere with 4 Orbital Emitters
        pygame.draw.circle(surf, (30, 14, 42), (cx, cy), 18)
        pygame.draw.circle(surf, COLOR_PURPLE, (cx, cy), 18, 2)
        for ang in [0, math.pi/2, math.pi, 3*math.pi/2]:
            ex = cx + math.cos(ang) * 16
            ey = cy + math.sin(ang) * 16
            pygame.draw.circle(surf, COLOR_NEON_PINK, (int(ex), int(ey)), 4)
        pygame.draw.circle(surf, COLOR_WHITE, (cx, cy), 6)
        self._save_surface(surf, "enemies", "danmaku_orb.png")

    def _generate_enemy_elite(self):
        w, h = 68, 68
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2
        pts = [
            (cx, 58), (cx + 30, 36), (cx + 24, 10), (cx + 12, 16),
            (cx, 8), (cx - 12, 16), (cx - 24, 10), (cx - 30, 36)
        ]
        pygame.draw.polygon(surf, (14, 38, 26), pts)
        pygame.draw.polygon(surf, COLOR_EMERALD, pts, 2)
        # Heavy Plasma Pods
        pygame.draw.circle(surf, COLOR_GREEN, (cx - 16, 32), 6)
        pygame.draw.circle(surf, COLOR_GREEN, (cx + 16, 32), 6)
        pygame.draw.circle(surf, COLOR_WHITE, (cx, 26), 7)
        self._save_surface(surf, "enemies", "elite_interceptor.png")

    def _generate_enemy_barrier_destroyer(self):
        w, h = 72, 72
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2
        pts = [
            (cx, 62), (cx + 28, 48), (cx + 32, 22), (cx + 18, 8),
            (cx, 14), (cx - 18, 8), (cx - 32, 22), (cx - 28, 48)
        ]
        pygame.draw.polygon(surf, (36, 12, 14), pts)
        pygame.draw.polygon(surf, COLOR_RED, pts, 2)
        # Heavy Cannons & Reactor Core
        pygame.draw.rect(surf, COLOR_ORANGE, (cx - 24, 30, 8, 16), border_radius=2)
        pygame.draw.rect(surf, COLOR_ORANGE, (cx + 16, 30, 8, 16), border_radius=2)
        pygame.draw.circle(surf, COLOR_RED, (cx, 28), 9)
        pygame.draw.circle(surf, COLOR_WHITE, (cx, 28), 4)
        self._save_surface(surf, "enemies", "barrier_destroyer.png")

    # =========================================================================
    # BOSS SPRITE GENERATORS
    # =========================================================================
    def _generate_boss_dreadnought(self):
        w, h = 180, 140
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2

        # Massive Flagship Hull Armor
        wing_pts = [
            (cx - 84, cy - 24), (cx - 48, cy + 44), (cx - 18, cy + 20),
            (cx + 18, cy + 20), (cx + 48, cy + 44), (cx + 84, cy - 24),
            (cx + 56, cy - 54), (cx - 56, cy - 54)
        ]
        pygame.draw.polygon(surf, (22, 18, 32), wing_pts)
        pygame.draw.polygon(surf, COLOR_CYAN, wing_pts, 3)

        # Flak Turret Emplacements
        pygame.draw.rect(surf, COLOR_YELLOW, (cx - 54, cy + 10, 10, 14), border_radius=2)
        pygame.draw.rect(surf, COLOR_YELLOW, (cx + 44, cy + 10, 10, 14), border_radius=2)

        # Armor Plating Lines
        pygame.draw.line(surf, COLOR_BLUE, (cx - 40, cy - 40), (cx - 20, cy + 10), 2)
        pygame.draw.line(surf, COLOR_BLUE, (cx + 40, cy - 40), (cx + 20, cy + 10), 2)

        self._save_surface(surf, "bosses", "dreadnought_hull.png")

    def _generate_boss_core(self):
        w, h = 60, 60
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2
        pygame.draw.circle(surf, (14, 20, 36), (cx, cy), 24)
        pygame.draw.circle(surf, COLOR_RED, (cx, cy), 24, 3)
        pygame.draw.circle(surf, COLOR_GOLD, (cx, cy), 16, 2)
        pygame.draw.circle(surf, COLOR_WHITE, (cx, cy), 8)
        self._save_surface(surf, "bosses", "dreadnought_core.png")

    # =========================================================================
    # PROJECTILES & BULLETS
    # =========================================================================
    def _generate_bullets_player(self):
        # 1. Plasma
        s1 = pygame.Surface((16, 16), pygame.SRCALPHA)
        pygame.draw.circle(s1, COLOR_CYAN, (8, 8), 7)
        pygame.draw.circle(s1, COLOR_WHITE, (8, 8), 4)
        self._save_surface(s1, "bullets", "player_plasma.png")

        # 2. Tachyon Laser
        s2 = pygame.Surface((12, 36), pygame.SRCALPHA)
        pygame.draw.rect(s2, COLOR_NEON_PINK, (2, 0, 8, 36), border_radius=3)
        pygame.draw.rect(s2, COLOR_WHITE, (4, 2, 4, 32), border_radius=2)
        self._save_surface(s2, "bullets", "player_laser.png")

        # 3. Heavy Vulcan
        s3 = pygame.Surface((12, 22), pygame.SRCALPHA)
        pygame.draw.rect(s3, COLOR_YELLOW, (2, 0, 8, 22), border_radius=2)
        pygame.draw.rect(s3, COLOR_WHITE, (4, 2, 4, 18), border_radius=1)
        self._save_surface(s3, "bullets", "player_vulcan.png")

        # 4. Wave Laser
        s4 = pygame.Surface((32, 16), pygame.SRCALPHA)
        pygame.draw.ellipse(s4, COLOR_EMERALD, (0, 0, 32, 16))
        pygame.draw.ellipse(s4, COLOR_WHITE, (6, 3, 20, 10))
        self._save_surface(s4, "bullets", "player_wave.png")

        # 5. Micro Missile
        s5 = pygame.Surface((16, 16), pygame.SRCALPHA)
        pygame.draw.polygon(s5, COLOR_YELLOW, [(8, 1), (13, 14), (8, 11), (3, 14)])
        pygame.draw.circle(s5, COLOR_WHITE, (8, 6), 2)
        self._save_surface(s5, "bullets", "player_missile.png")

    def _generate_bullets_enemy(self):
        bullet_colors = [
            ("cyan", COLOR_CYAN),
            ("pink", COLOR_NEON_PINK),
            ("purple", COLOR_PURPLE),
            ("red", COLOR_RED),
            ("yellow", COLOR_YELLOW),
            ("emerald", COLOR_EMERALD)
        ]
        # Standard Orbs (High visibility: black outline, bright neon ring, white core)
        for name, col in bullet_colors:
            s = pygame.Surface((16, 16), pygame.SRCALPHA)
            pygame.draw.circle(s, (8, 10, 16), (8, 8), 7)
            pygame.draw.circle(s, col, (8, 8), 6)
            pygame.draw.circle(s, COLOR_WHITE, (8, 8), 3)
            self._save_surface(s, "bullets", f"enemy_orb_{name}.png")

        # Needles
        for name, col in [("yellow", COLOR_YELLOW), ("orange", COLOR_ORANGE), ("gold", COLOR_GOLD)]:
            s = pygame.Surface((12, 24), pygame.SRCALPHA)
            pygame.draw.polygon(s, (10, 10, 14), [(6, 0), (11, 23), (1, 23)])
            pygame.draw.polygon(s, col, [(6, 2), (9, 21), (3, 21)])
            pygame.draw.polygon(s, COLOR_WHITE, [(6, 4), (8, 17), (4, 17)])
            self._save_surface(s, "bullets", f"enemy_needle_{name}.png")

        # Heavy Plasma Orb
        s_heavy = pygame.Surface((28, 28), pygame.SRCALPHA)
        pygame.draw.circle(s_heavy, (12, 6, 20), (14, 14), 13)
        pygame.draw.circle(s_heavy, COLOR_PURPLE, (14, 14), 12, 3)
        pygame.draw.circle(s_heavy, COLOR_NEON_PINK, (14, 14), 8)
        pygame.draw.circle(s_heavy, COLOR_WHITE, (14, 14), 4)
        self._save_surface(s_heavy, "bullets", "enemy_heavy_orb.png")

    # =========================================================================
    # DROPS & GEMS
    # =========================================================================
    def _generate_drops(self):
        drops = [
            ("score", COLOR_GOLD, "S"),
            ("power", COLOR_RED, "P"),
            ("bomb", COLOR_EMERALD, "B"),
            ("shield", COLOR_CYAN, "SP"),
            ("heal", COLOR_GREEN, "+"),
            ("hyper", COLOR_PURPLE, "★")
        ]
        font = pygame.font.Font(None, 16)
        for item_type, color, symbol in drops:
            w, h = 28, 28
            surf = pygame.Surface((w, h), pygame.SRCALPHA)
            cx, cy = w // 2, h // 2
            # Diamond gem silhouette
            pts = [(cx, 2), (w - 3, cy), (cx, h - 3), (2, cy)]
            pygame.draw.polygon(surf, (14, 18, 28), pts)
            pygame.draw.polygon(surf, color, pts)
            pygame.draw.polygon(surf, COLOR_WHITE, pts, 2)
            # Symbol
            txt = font.render(symbol, True, (6, 8, 14))
            surf.blit(txt, (cx - txt.get_width() // 2, cy - txt.get_height() // 2))
            self._save_surface(surf, "drops", f"drop_{item_type}.png")

    # =========================================================================
    # UI ICONS
    # =========================================================================
    def _generate_icons(self):
        # Bomb Icon
        s_b = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.circle(s_b, COLOR_EMERALD, (10, 10), 8)
        pygame.draw.circle(s_b, COLOR_WHITE, (10, 10), 3)
        self._save_surface(s_b, "icons", "bomb_icon.png")

        # Shield Icon
        s_s = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.polygon(s_s, COLOR_CYAN, [(10, 2), (18, 6), (16, 15), (10, 19), (4, 15), (2, 6)])
        pygame.draw.polygon(s_s, COLOR_WHITE, [(10, 2), (18, 6), (16, 15), (10, 19), (4, 15), (2, 6)], 1)
        self._save_surface(s_s, "icons", "shield_icon.png")

        # Hull HP Icon
        s_h = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.rect(s_h, COLOR_RED, (8, 3, 4, 14), border_radius=1)
        pygame.draw.rect(s_h, COLOR_RED, (3, 8, 14, 4), border_radius=1)
        self._save_surface(s_h, "icons", "hp_icon.png")

        # Hyper Star Icon
        s_hy = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.circle(s_hy, COLOR_GOLD, (10, 10), 8)
        pygame.draw.circle(s_hy, COLOR_WHITE, (10, 10), 4)
        self._save_surface(s_hy, "icons", "hyper_icon.png")
