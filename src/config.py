"""
NEO NOVA: ASTRAL BREAKER // CONFIGURATION & CONSTANTS
Defines display parameters, color palettes, difficulty presets, ship archetypes,
campaign stage choreographies, training drill configs, and gameplay balance settings.
"""
import os
import pygame

# Display & Logical Settings
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60
TITLE = "NEO NOVA // ASTRAL BREAKER - ARCADE EDITION"

# Logical Play Area Layout
PLAY_AREA_WIDTH = 700
PLAY_AREA_X = 20
PLAY_AREA_Y = 20
PLAY_AREA_HEIGHT = SCREEN_HEIGHT - 40
HUD_X = PLAY_AREA_X + PLAY_AREA_WIDTH + 20
HUD_WIDTH = SCREEN_WIDTH - HUD_X - 20

# High-Fidelity Cyberpunk / Neo-Arcade Color Palette
COLOR_BG = (6, 8, 16)
COLOR_BG_DARK = (3, 4, 8)
COLOR_WHITE = (248, 250, 255)
COLOR_CYAN = (0, 240, 255)
COLOR_CYAN_GLOW = (0, 180, 240)
COLOR_CYAN_DIM = (0, 110, 160)
COLOR_NEON_PINK = (255, 30, 130)
COLOR_NEON_MAGENTA = (230, 20, 180)
COLOR_PURPLE = (160, 40, 255)
COLOR_PURPLE_GLOW = (190, 80, 255)
COLOR_YELLOW = (255, 225, 40)
COLOR_ORANGE = (255, 135, 25)
COLOR_RED = (255, 45, 65)
COLOR_RED_GLOW = (255, 90, 100)
COLOR_GREEN = (35, 255, 135)
COLOR_GREEN_GLOW = (80, 255, 170)
COLOR_BLUE = (30, 130, 255)
COLOR_GOLD = (255, 215, 0)
COLOR_EMERALD = (0, 230, 160)

# UI Grays & Surfaces
COLOR_GRAY_DARK = (20, 24, 38)
COLOR_GRAY_PANEL = (14, 18, 30)
COLOR_GRAY_MID = (55, 68, 95)
COLOR_GRAY_LIGHT = (155, 170, 200)

# Sound & Audio Settings
SAMPLE_RATE = 44100

# Difficulty Presets with Comprehensive Balance Modifiers
DIFFICULTIES = {
    "CADET": {
        "name": "CADET (RELAXED / TRAINING)",
        "desc": "Relaxed bullet speeds, auto-bomb rescue safety net, faster shield regen, and generous drops.",
        "bullet_speed_mult": 0.65,
        "enemy_fire_rate_mult": 0.70,
        "player_hp_mult": 1.5,
        "auto_bomb_rescue": True,
        "shield_delay": 2.0,
        "shield_regen_rate": 22.0,
        "graze_radius_mult": 1.4,
        "score_mult": 0.8,
        "badge_color": COLOR_GREEN
    },
    "PILOT": {
        "name": "PILOT (BALANCED ARCADE)",
        "desc": "Recommended experience: fair challenge, dynamic pacing, satisfying combos, and hyper mode.",
        "bullet_speed_mult": 0.85,
        "enemy_fire_rate_mult": 0.90,
        "player_hp_mult": 1.0,
        "auto_bomb_rescue": False,
        "shield_delay": 3.0,
        "shield_regen_rate": 15.0,
        "graze_radius_mult": 1.0,
        "score_mult": 1.0,
        "badge_color": COLOR_CYAN
    },
    "VETERAN": {
        "name": "VETERAN (DANMAKU VETERAN)",
        "desc": "High-velocity bullet storms for seasoned arcade pilots. 1.5x score multiplier for high rankings.",
        "bullet_speed_mult": 1.05,
        "enemy_fire_rate_mult": 1.10,
        "player_hp_mult": 0.85,
        "auto_bomb_rescue": False,
        "shield_delay": 4.5,
        "shield_regen_rate": 10.0,
        "graze_radius_mult": 0.85,
        "score_mult": 1.5,
        "badge_color": COLOR_NEON_PINK
    },
    "MASTER": {
        "name": "MASTER (DANMAKU HELL)",
        "desc": "Apocalyptic bullet density, revenge bullet bursts upon enemy destruction, and maximum 2.0x score multiplier.",
        "bullet_speed_mult": 1.25,
        "enemy_fire_rate_mult": 1.25,
        "player_hp_mult": 0.70,
        "auto_bomb_rescue": False,
        "shield_delay": 5.5,
        "shield_regen_rate": 8.0,
        "graze_radius_mult": 0.75,
        "revenge_bullets": True,
        "score_mult": 2.0,
        "badge_color": COLOR_RED
    }
}

# Ship Archetypes & Loadouts
SHIP_TYPES = {
    "VALKYRIE": {
        "name": "VALKYRIE-01",
        "class": "Balanced Interceptor",
        "speed": 6.8,
        "focus_speed": 3.4,
        "health": 120,
        "shields": 60,
        "bombs": 3,
        "drones": 2,
        "primary_color": COLOR_CYAN,
        "accent_color": COLOR_BLUE,
        "special_name": "Plasma Salvo + Micro-Missiles",
        "description": "Versatile all-rounder with dual escort drones, homing missiles, and balanced mobility."
    },
    "PHANTOM": {
        "name": "PHANTOM-EX",
        "class": "High-Speed Striker",
        "speed": 8.8,
        "focus_speed": 4.2,
        "health": 85,
        "shields": 50,
        "bombs": 4,
        "drones": 1,
        "primary_color": COLOR_NEON_PINK,
        "accent_color": COLOR_PURPLE,
        "special_name": "Piercing Tachyon Beams",
        "description": "Blazing speed, afterimage flash dashes, and screen-piercing lasers. Fragile armor."
    },
    "TITAN": {
        "name": "TITAN-MK3",
        "class": "Heavy Dread-Gunship",
        "speed": 5.2,
        "focus_speed": 2.6,
        "health": 180,
        "shields": 90,
        "bombs": 2,
        "drones": 2,
        "primary_color": COLOR_YELLOW,
        "accent_color": COLOR_ORANGE,
        "special_name": "Quad Vulcan & Aegis Barrier",
        "description": "Heavy fortified armor, rotating kinetic Aegis drone, and devastating gatling barrages."
    },
    "SOLARIS": {
        "name": "SOLARIS-X",
        "class": "Prismatic Energy Craft",
        "speed": 7.2,
        "focus_speed": 3.6,
        "health": 105,
        "shields": 75,
        "bombs": 3,
        "drones": 3,
        "primary_color": COLOR_GREEN,
        "accent_color": COLOR_GOLD,
        "special_name": "Prismatic Wave & Super Magnet",
        "description": "Prototype energy vessel with wide wave lasers, triple orbital drones, and ultra-magnet."
    }
}

# Campaign Stage Metadata
STAGES = [
    {
        "id": 1,
        "name": "STAGE 1: ORBITAL DEFENSE",
        "subtitle": "SECTOR 01 // HIGH-ORBIT RECON PATROL",
        "bg_theme": "cyber_blue",
        "target_score": 150000
    },
    {
        "id": 2,
        "name": "STAGE 2: ASTEROID FORTRESS",
        "subtitle": "SECTOR 02 // DANMAKU BELT STRONGHOLD",
        "bg_theme": "solar_amber",
        "target_score": 350000
    },
    {
        "id": 3,
        "name": "STAGE 3: ASTRAL CITADEL",
        "subtitle": "SECTOR 03 // FLAGSHIP AETHEL-01 DREADNOUGHT",
        "bg_theme": "deep_nebula",
        "target_score": 750000
    }
]

# Training Dojo Drills
TRAINING_DRILLS = [
    {
        "id": "DRONES",
        "name": "1. SCOUT SWARM DRILL",
        "desc": "Practice dodging high-speed aimed needle shots while weaving through sine waves.",
        "tips": "Tip: Stream your movement slightly to left or right so aimed bullets fly behind you."
    },
    {
        "id": "CRUISERS",
        "name": "2. CRUISER CROSSFIRE DRILL",
        "desc": "Dodge 5-way spreading fan barrages and practice positioning in safe corridors.",
        "tips": "Tip: Stand near the bottom center and make micro adjustments to slip between fan petals."
    },
    {
        "id": "SNIPERS",
        "name": "3. LASER TELEGRAPH DRILL",
        "desc": "Learn to react to red warning targeting lines and dodge telegraphed piercing bursts.",
        "tips": "Tip: Watch the laser sight color change from orange to bright red right before firing."
    },
    {
        "id": "SPIRALS",
        "name": "4. DANMAKU SPIRAL DRILL",
        "desc": "Navigate dense rotating blossom spirals using precision Focus Mode.",
        "tips": "Tip: Hold SHIFT to slow your ship and reveal the inner core hitbox. Move in circular arcs."
    },
    {
        "id": "MIDBOSS",
        "name": "5. MID-BOSS: GOLIATH DESTROYER",
        "desc": "Practice fighting the armored Mech Destroyer mid-boss with twin gatling flak and rotating barriers.",
        "tips": "Tip: Focus fire on the central core during weapon reload intervals."
    },
    {
        "id": "BOSS_P1",
        "name": "6. BOSS: PHASE 1 (RINGS & FLAK)",
        "desc": "Master the Dreadnought's expanding 16-way shockwave rings and flank vulcan fire.",
        "tips": "Tip: Stay between ring bullet gaps and time your dash when flak turrets converge."
    },
    {
        "id": "BOSS_P2",
        "name": "7. BOSS: PHASE 2 (BLOSSOM VORTEX)",
        "desc": "Survive the quad-arm spinning flower spiral combined with aimed heavy plasma orbs.",
        "tips": "Tip: Graze near bullet clusters to charge your HYPER DRIVE gauge for instant counterattacks."
    },
    {
        "id": "BOSS_P3",
        "name": "8. BOSS: PHASE 3 (APOCALYPSE OVERDRIVE)",
        "desc": "The ultimate Danmaku test: counter-rotating 6-arm vortex and curtain needle walls.",
        "tips": "Tip: Unleash HYPER DRIVE (`V` / `Space`) or Nova Bomb (`X`) when cornered."
    }
]
