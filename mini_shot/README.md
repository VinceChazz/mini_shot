# Mini Shot

A modular 2D side-scrolling shooter built with Python and Pygame.

## Project Structure

```
mini_shot/
├── main.py                  # Game entry point & main loop
├── requirements.txt         # Python dependencies
├── assets/
│   ├── images/              # Player, enemy, bullet, and background sprites
│   └── audio/               # Background music and sound effects
├── system/
│   ├── settings.py          # Screen, physics, and weapon constants
│   ├── asset_loader.py      # Centralized image and audio loader
│   ├── camera.py            # Smooth scrolling camera
│   ├── enemy_manager.py     # Enemy spawning & lifecycle
│   └── projectile_manager.py# Bullet updates & collision handling
├── entities/
│   ├── player.py            # Player movement, weapons, and rendering
│   ├── enemy.py             # Base, Sniper, and Shotgun enemy AI
│   └── projectile.py        # Bullet physics and rendering
├── world/
│   ├── world.py             # Level manager
│   ├── level_base.py        # Base level interface
│   └── level1.py            # Level 1 layout, spawns, and HUD
└── reference/               # Legacy monolithic prototype (not imported)
    ├── level1_monolith.py   # Original single-file version of the game
    └── player_assets.py     # Original player asset manifest
```

## Asset Pack

All animation frames are 64x64 PNGs. Sprites are named by animation set, so a
sequence is simply `<prefix>1.png … <prefix>N.png`:

| Set | Frames | Used by |
| --- | --- | --- |
| `standR` / `standL` | 1 | Player idle (rifle) |
| `R1…R9` / `L1…L9` | 9 | Player walk (rifle) |
| `pistolestandR` / `pistolestandL` | 1 | Player idle (pistol) |
| `pistoleR1…11` / `pistoleL1…11` | 11 | Player walk (pistol) |
| `torifleR/L1…6`, `topistoleR/L1…6` | 6 | Weapon switch transitions |
| `reloadR/L1…8` | 8 | Rifle reload |
| `preloadR/L1…8` | 8 | Pistol reload |
| `dieR/L1…3` | 3 | Death |
| `standRE` / `standLE` | 1 | Enemy idle |
| `R*E` / `L*E` (1…8) | 8 | Enemy walk |
| `standSL` / `standSR` | 1 | Sniper enemy idle |
| `PtR/PtL1…12`, `aimDownR/L` | 12 + 1 | Sniper enemy walk / aim down |
| `sEstandL` / `sEstandR` | 1 | Shotgun enemy idle |
| `sER/sEL1…11` | 11 | Shotgun enemy walk |
| `bulletR` / `bulletL` | 1 | Projectiles |

Backgrounds: `bg.jpg` and `bg_upper.jpg` (parallax layer).

Audio: `bg-music.mp3` (default track), `bg1-music1.mp3`, `backgr-music.mp3`,
`gunshot.wav`, `gun-hitting.wav`, `reloads.wav`, `dscream.wav`.

`system/asset_loader.py` preloads every set above and falls back to the nearest
standing sprite when a frame is absent, so a partial asset folder still runs.

## How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the game:
   ```bash
   python main.py
   ```

## Controls

- **A / D** or **Left / Right Arrow**: Move
- **W** or **Up Arrow**: Jump
- **Space**: Shoot
- **1 / 2**: Switch between Rifle and Pistol
- **R**: Reload
