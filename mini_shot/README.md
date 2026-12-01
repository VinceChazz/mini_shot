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
└── world/
    ├── world.py             # Level manager
    ├── level_base.py        # Base level interface
    └── level1.py            # Level 1 layout, spawns, and HUD
```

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
