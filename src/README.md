# NEO NOVA // Source Code Architecture (`src/`)

This directory contains the modular engine subsystems for **NEO NOVA: ASTRAL BREAKER**. Below is a summary of each module and its specific architectural responsibility:

| File | Purpose & Description |
|---|---|
| [`config.py`](file:///C:/Users/moham/Desktop/testagy/src/config.py) | Global constants, display settings, cyberpunk color palette, difficulty settings (Cadet, Pilot, Veteran), ship loadouts (Valkyrie, Phantom, Titan, Solaris), and training drill configurations. |
| [`audio.py`](file:///C:/Users/moham/Desktop/testagy/src/audio.py) | Real-time procedural FM sound synthesizer and multi-track dynamic music sequencer (Arcade, Boss, Training Dojo themes) with zero external file requirements. |
| [`vfx.py`](file:///C:/Users/moham/Desktop/testagy/src/vfx.py) | Visual effects engine: Pre-rendered bloom glow cache, physics spark particles, chromatic shockwaves, floating combat text, hexagonal forcefields, and trauma camera shake. |
| [`background.py`](file:///C:/Users/moham/Desktop/testagy/src/background.py) | 4-layer space parallax environment with volumetric drifting nebulae, twinkling stars, interactive stardust, and hyperspace warp streaks. |
| [`weapons.py`](file:///C:/Users/moham/Desktop/testagy/src/weapons.py) | Projectile classes (Plasma, Tachyon Lasers, Vulcan Shells, Wave Beams, Drone shots, Homing Missiles, Enemy Orbs/Needles, and Super Nova Bombs). |
| [`player.py`](file:///C:/Users/moham/Desktop/testagy/src/player.py) | Player entity logic: 4 ship archetypes, escort wingmen drones, Hyper Drive meter & activation, precision focus hitbox, grazing, dash boost, and Auto-Bomb rescue. |
| [`enemies.py`](file:///C:/Users/moham/Desktop/testagy/src/enemies.py) | Enemy AI archetypes (Drone Scouts, Assault Cruisers, Laser Snipers, Danmaku Orbs, Elite Interceptors) with difficulty-scaled patterns and collectible drops. |
| [`bosses.py`](file:///C:/Users/moham/Desktop/testagy/src/bosses.py) | Multi-phase flagship encounter (Astral Dreadnought) with animated quantum core, tracking flak turrets, 3 combat phases, and phase transition invulnerability. |
| [`drops.py`](file:///C:/Users/moham/Desktop/testagy/src/drops.py) | Collectible power-up gems (Score, Power Up, Bomb Restore, Shield Cell, Health Repair Nanites, Hyper Stars) with player magnetic attraction. |
| [`training.py`](file:///C:/Users/moham/Desktop/testagy/src/training.py) | Danmaku Academy / Training Dojo: 7 pattern drills, simulation speed slider (50%-125%), God Mode toggle, hitbox/trajectory visualizer, and live coaching tips. |
| [`ui.py`](file:///C:/Users/moham/Desktop/testagy/src/ui.py) | Cyberpunk Glassmorphic HUD, Main Menu with 4-ship preview cards, Difficulty selector, Pause screen, and High Score persistence manager. |
| [`game.py`](file:///C:/Users/moham/Desktop/testagy/src/game.py) | Central game loop choreographer: state management (Menu, Playing, Training, Paused, Game Over), wave spawning, collision detection, and score scaling. |
