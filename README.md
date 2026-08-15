# NEO NOVA // ASTRAL BREAKER — ARCADE & TRAINING EDITION

An arcade-grade **Bullet Hell / Space Shmup & Training Academy** engineered in Python & Pygame with modular architecture, sprite asset resource pipeline, synthesized dynamic multi-track audio, Bloom VFX particle engines, 3-stage campaign progression, multi-phase boss choreography, 4 unique ship archetypes, and dedicated training tools.

---

## 🚀 Key Features & Highlights

### 1. 🎨 Visual Clarity & Asset Pipeline
- **Dedicated Asset Engine (`assets/`)**: High-contrast, crystal-clear rendered sprite assets for all ships, escort drones, enemy archetypes, multi-phase boss components, projectiles, and powerup gems.
- **High-Visibility Bullet Contrast**: All enemy Danmaku bullets feature dark outer contours and vibrant glowing neon cores with color-coded attack styles (Needles, Orbs, Heavy Spheres, Piercing Beams) to prevent background visual noise.
- **VFX & Bloom Particles**: Dynamic glow bloom caching, directional spark physics, chromatic shockwaves, floating combat numbers, low-health vignettes, and hexagonal forcefield shields.

### 2. 🌌 3-Stage Structured Campaign Progression
- **Stage 1: Orbital Defense (Sector 01)**: High-orbit recon patrol, scout sine sweeps, dual assault cruisers, laser sniper corridors, and Vanguard Gunship encounter.
- **Stage 2: Asteroid Fortress (Sector 02)**: Asteroid belt stronghold, dense Danmaku flower vortex fields, and the **Goliath Barrier Destroyer** armored mid-boss with rotating kinetic shields.
- **Stage 3: Astral Citadel (Sector 03)**: Final approach to the **Astral Dreadnought // Aethel-01** flagship with 3 intense multi-phase Danmaku combat stages.
- **Performance Evaluation**: End-game performance ranking (Grade S / A / B / C), graze bonus tallies, and high score records.

### 3. ⚖️ 4 Balanced Difficulty Levels (Pre-Mission Choice)
- **CADET (Relaxed / Training)**: Slower bullets (0.65x), 1.5x Player HP, Auto-Bomb Rescue safety net on lethal hit, faster 2s shield recharge, and 1.4x graze radius.
- **PILOT (Balanced Arcade - Recommended)**: Optimal arcade challenge, standard health, 3s shield recharge, full combo multipliers, and satisfying pacing.
- **VETERAN (Danmaku Veteran)**: High-velocity bullet density (1.05x speed), 0.85x HP, 4.5s shield delay, 1.5x score bonus for experienced shmup pilots.
- **MASTER (Danmaku Hell)**: Apocalyptic bullet storms (1.25x speed), revenge bullet bursts on enemy destruction, and maximum 2.0x score multiplier.

### 4. 🛸 4 Unique Ship Archetypes
- **VALKYRIE-01** (Balanced Interceptor): Wide spread plasma cannons, homing micro-missiles, and dual escort drones.
- **PHANTOM-EX** (Speed Striker): Screen-clearing Piercing Tachyon Beams and afterimage flash dashes.
- **TITAN-MK3** (Heavy Dread-Gunship): Devastating Quad Gatling Cannons and revolving kinetic Aegis Drone.
- **SOLARIS-X** (Prismatic Energy Craft): Sweeping Wave Lasers, triple orbital drones, and ultra-magnet.

### 5. 🎓 Training Dojo / Danmaku Academy
- **8 Dedicated Practice Drills**:
  1. *Scout Swarm Drill* (Dodging aimed needles & sine sweeps)
  2. *Cruiser Crossfire Drill* (Navigating 5-way spread fan barrages)
  3. *Laser Telegraph Drill* (Reacting to charging sniper beams)
  4. *Danmaku Spiral Drill* (Blossom spirals & precision focus maneuvering)
  5. *Mid-Boss: Goliath Destroyer* (Armored mid-boss with twin gatlings & kinetic shields)
  6. *Boss Phase 1 Drill* (Expanding shockwave rings & flank vulcan flak)
  7. *Boss Phase 2 Drill* (Quad blossom flower vortex & heavy plasma orbs)
  8. *Boss Phase 3 Drill* (Apocalypse counter-rotating vortex & curtain needles)
- **Live Training Tools**:
  - **Simulation Speed Slider (`Tab`)**: 50% (Slow-mo matrix practice), 75%, 100%, 125%!
  - **God Mode (`G`)**: Infinite HP to master dodging patterns without dying.
  - **Hitbox Visualizer (`H`)**: Reveals exact lethal core points and projectile vectors.
  - **Infinite Bombs (`B`) & Clear Bullets (`C`)**: Instant screen reset drills.
  - **Live Strategy Coach Panel**: Real-time Danmaku fundamentals advice.

### 6. 🎵 Dynamic FM Synthesizer & Procedural Sound
- Zero external audio files required! Multi-track soundtrack includes Arcade Battle, Boss Crisis, and Training Dojo themes.

---

## 🎮 Controls

| Action | Primary Key | Secondary / Mouse |
|---|---|---|
| **Movement** | `W`, `A`, `S`, `D` | Arrow Keys |
| **Shoot Weapon** | `Z` / `Space` | Left Click / `J` |
| **Focus Mode (Hitbox)** | `Left Shift` | `Right Shift` |
| **Dash Boost** | `C` | `Left Ctrl` |
| **Hyper Drive Overload** | `V` | `Space` (when charged) |
| **Nova Super Bomb** | `X` | Right Click |
| **Difficulty Select** | `1`, `2`, `3`, `4` | Mouse Click |
| **Pause / Resume** | `ESC` | `P` |
| **Training Speed Slider** | `TAB` (in Dojo) | — |
| **God Mode Toggle** | `G` (in Dojo) | — |
| **Hitbox View Toggle** | `H` (in Dojo) | — |
| **Clear Bullets** | `C` (in Dojo) | — |

---

## 📦 How to Run

Ensure Python 3.10+ and Pygame (or `pygame-ce`) are installed:

```bash
py main.py
# or
python main.py
```
