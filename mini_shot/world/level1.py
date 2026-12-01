# world/level1.py
import pygame
from world.level_base import BaseLevel
from entities.player import Player
from system.camera import Camera
from system.enemy_manager import EnemyManager
from system.projectile_manager import ProjectileManager


class Level1(BaseLevel):
    def __init__(self, assets, settings):
        super().__init__(assets, settings)

        self.WORLD_WIDTH = 4000
        self.WORLD_HEIGHT = 2000
        self.GROUND_Y = self.WORLD_HEIGHT - 100

        self.camera = Camera(
            settings.SCREEN_WIDTH,
            settings.SCREEN_HEIGHT,
            self.WORLD_WIDTH,
            self.WORLD_HEIGHT
        )
        self.enemy_manager = EnemyManager(assets, settings)
        self.projectile_manager = ProjectileManager()
        self.obstacles = []
        self.font = None

    def load(self):
        """Initialize level"""
        self.obstacles = [
            pygame.Rect(600, self.GROUND_Y - 120, 250, 30),
            pygame.Rect(1100, self.GROUND_Y - 220, 250, 30),
            pygame.Rect(1700, self.GROUND_Y - 150, 300, 30),
            pygame.Rect(2200, self.GROUND_Y - 260, 250, 30),
        ]
        self.settings.obstacles = self.obstacles

        self.player = Player(100, self.GROUND_Y - 120, 64, 64, self.assets, self.settings)
        self.spawn_enemies()

    def spawn_enemies(self):
        placed_enemies = [
            ("regular", 450, self.GROUND_Y - 64, -1),
            ("shotgun", 1200, self.GROUND_Y - 64, -1),
            ("sniper", 2300, self.GROUND_Y - 324, -1),
        ]

        for etype, x, y, direction in placed_enemies:
            enemy = self.enemy_manager.spawn(etype, x, y, 64, 64)
            enemy.direction = direction

    def update(self, keys=None):
        """Update level logic"""
        self.player.update(
            keys=keys,
            obstacles=self.obstacles,
            ground_y=self.GROUND_Y,
            world_width=self.WORLD_WIDTH,
            projectile_manager=self.projectile_manager,
        )

        self.enemy_manager.update(self.player, self.projectile_manager)
        self.projectile_manager.update(self.settings, self.WORLD_WIDTH)
        self.projectile_manager.handle_collisions(self.player, self.enemy_manager.get_all())
        self.camera.update(self.player)

    def draw(self, surface):
        """Draw everything"""
        # Background
        if self.assets.bg:
            bg_scaled = pygame.transform.scale(
                self.assets.bg, (self.settings.SCREEN_WIDTH, self.settings.SCREEN_HEIGHT)
            )
            surface.blit(bg_scaled, (0, 0))
        else:
            surface.fill((30, 30, 40))

        # Ground
        ground_rect = pygame.Rect(
            -self.camera.x,
            self.GROUND_Y - self.camera.y,
            self.WORLD_WIDTH,
            self.WORLD_HEIGHT - self.GROUND_Y,
        )
        pygame.draw.rect(surface, (45, 55, 45), ground_rect)

        # Obstacles
        for rect in self.obstacles:
            draw_rect = pygame.Rect(
                rect.x - self.camera.x,
                rect.y - self.camera.y,
                rect.width,
                rect.height,
            )
            pygame.draw.rect(surface, (110, 110, 125), draw_rect)

        # Entities
        self.enemy_manager.draw(surface, self.camera)
        self.player.draw(surface, self.camera)
        self.projectile_manager.draw(surface, self.camera)

        # HUD
        if self.font is None:
            self.font = pygame.font.SysFont("arial", 22)
        ammo = self.player.rifle_ammo if self.player.weapon == "rifle" else self.player.pistol_ammo
        hud_text = f"HP: {self.player.health}/{self.player.maxhealth}  |  Weapon: {self.player.weapon.upper()}  |  Ammo: {ammo}"
        text_surf = self.font.render(hud_text, True, (255, 255, 255))
        surface.blit(text_surf, (15, 15))
