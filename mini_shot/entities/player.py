# entities/player.py
import pygame
from entities.projectile import Projectile


class Player:
    def __init__(self, x, y, width, height, assets, settings):
        self.x, self.y = x, y
        self.width, self.height = width, height

        # Movement
        self.vel = 7
        self.vel_y = 0
        self.on_ground = False
        self.jump_count = 0

        # State
        self.left = False
        self.right = True
        self.stand = True
        self.walkcount = 0

        # Health
        self.health = 10
        self.maxhealth = 10
        self.dead = False
        self.deathCount = 0

        # Combat
        self.weapon = "rifle"
        self.rifle_ammo = settings.RIFLE_MAG
        self.pistol_ammo = settings.PISTOL_MAG
        self.reloadCount = 0
        self.muzzle_flash = 0
        self.hit_flash = 0
        self.shoot_cooldown = 0

        # Weapon switching
        self.switching = False
        self.switchCount = 0

        # Physics / status
        self.stun_timer = 0

        # Hitbox
        self.hitbox = pygame.Rect(self.x, self.y, self.width, self.height)

        # External dependencies
        self.assets = assets
        self.settings = settings

    # ---------------- UPDATE ----------------
    def update(self, keys=None, obstacles=None, ground_y=1900, world_width=4000, projectile_manager=None):
        if self.dead:
            return

        if keys is not None:
            self.handle_input(keys, projectile_manager)

        self.apply_physics(obstacles or [], ground_y, world_width)
        self.update_hitbox()

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

    def handle_input(self, keys, projectile_manager=None):
        moving = False

        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.x -= self.vel
            self.left = True
            self.right = False
            moving = True
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.x += self.vel
            self.left = False
            self.right = True
            moving = True

        self.stand = not moving

        if (keys[pygame.K_w] or keys[pygame.K_UP]) and self.on_ground:
            self.vel_y = -18
            self.on_ground = False
            self.jump_count = 1

        if keys[pygame.K_1] and self.weapon != "rifle":
            self.weapon = "rifle"
            self.switching = True
            self.switchCount = 0
        elif keys[pygame.K_2] and self.weapon != "pistol":
            self.weapon = "pistol"
            self.switching = True
            self.switchCount = 0

        if keys[pygame.K_r]:
            self.reload()

        if keys[pygame.K_SPACE] and projectile_manager is not None:
            self.shoot(projectile_manager)

    def apply_physics(self, obstacles, ground_y, world_width):
        self.vel_y += self.settings.GRAVITY
        self.y += self.vel_y

        # Clamp horizontally
        self.x = max(0, min(self.x, world_width - self.width))

        # Ground collision
        if self.y + self.height >= ground_y:
            self.y = ground_y - self.height
            self.vel_y = 0
            self.on_ground = True
            self.jump_count = 0

        # Obstacle collision (landing on top)
        player_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        for rect in obstacles:
            if player_rect.colliderect(rect) and self.vel_y >= 0:
                if self.y + self.height - self.vel_y <= rect.top + 10:
                    self.y = rect.top - self.height
                    self.vel_y = 0
                    self.on_ground = True
                    self.jump_count = 0

    def update_hitbox(self):
        self.hitbox.x = int(self.x)
        self.hitbox.y = int(self.y)

    # ---------------- DRAW ----------------
    def draw(self, surface, camera):
        draw_x = self.x - camera.x
        draw_y = self.y - camera.y

        img = self.get_current_sprite()
        surface.blit(img, (draw_x, draw_y))

        self.draw_effects(surface, img, draw_x, draw_y)
        self.draw_health_bar(surface, draw_x, draw_y)

    # ---------------- SPRITE LOGIC ----------------
    def get_current_sprite(self):
        A = self.assets

        if self.dead:
            idx = min(self.deathCount // 3, 2)
            self.deathCount += 1
            return A.deathLeft[idx] if self.left else A.deathRight[idx]

        elif self.switching:
            idx = min(self.switchCount // 2, 5)
            self.switchCount += 1

            if self.switchCount >= 12:
                self.switching = False
                self.switchCount = 0

            if self.weapon == "pistol":
                return A.to_pistoleL[idx] if self.left else A.to_pistoleR[idx]
            else:
                return A.to_rifleL[idx] if self.left else A.to_rifleR[idx]

        elif not self.stand:
            if self.weapon == "rifle":
                img = A.walkleft[self.walkcount // 3] if self.left else A.walkright[self.walkcount // 3]
                self.walkcount = (self.walkcount + 1) % 27
                return img
            else:
                img = A.pistole_walkL[self.walkcount // 2] if self.left else A.pistole_walkR[self.walkcount // 2]
                self.walkcount = (self.walkcount + 1) % 22
                return img

        else:
            if self.weapon == "rifle":
                return A.standLeft if self.left else A.standRight
            else:
                return A.pistole_standL if self.left else A.pistole_standR

    # ---------------- EFFECTS ----------------
    def draw_effects(self, surface, img, x, y):
        if self.hit_flash > 0:
            flash = img.copy()
            flash.fill((255, 0, 0), special_flags=pygame.BLEND_RGB_MULT)
            surface.blit(flash, (x, y))
            self.hit_flash -= 1

        if self.muzzle_flash > 0:
            fx = x - 5 if self.left else x + self.width + 3
            fy = y + self.height // 2
            pygame.draw.circle(surface, (255, 255, 0), (int(fx), int(fy)), 8)
            pygame.draw.circle(surface, (255, 150, 0), (int(fx), int(fy)), 5)
            self.muzzle_flash -= 1

    def draw_health_bar(self, surface, x, y):
        pygame.draw.rect(surface, (255, 0, 0), (x, y - 15, 40, 8))
        pygame.draw.rect(
            surface,
            (0, 255, 0),
            (x, y - 15, 40 * (self.health / self.maxhealth), 8)
        )

    # ---------------- GAMEPLAY ----------------
    def hit(self):
        if self.health > 0:
            self.health -= 1
            self.hit_flash = 3

            if self.health <= 0:
                self.dead = True

    def stomp_jump(self):
        self.vel_y = -12
        self.jump_count = 1

    def reload(self):
        if self.weapon == "rifle":
            self.rifle_ammo = self.settings.RIFLE_MAG
        else:
            self.pistol_ammo = self.settings.PISTOL_MAG

    def shoot(self, projectile_manager):
        if self.shoot_cooldown > 0:
            return

        direction = -1 if self.left else 1

        if self.weapon == "rifle" and self.rifle_ammo > 0:
            bullet = Projectile(
                self.x + self.width // 2,
                self.y + self.height // 2,
                direction,
                speed=18,
                damage=2,
                owner="player",
                image=self.assets.bulletLeft if self.left else self.assets.bulletRight
            )
            projectile_manager.spawn(bullet)
            self.rifle_ammo -= 1
            self.muzzle_flash = 3
            self.shoot_cooldown = 10
            if self.assets.gunshot_sound:
                self.assets.gunshot_sound.play()

        elif self.weapon == "pistol" and self.pistol_ammo > 0:
            bullet = Projectile(
                self.x + self.width // 2,
                self.y + self.height // 2,
                direction,
                speed=15,
                damage=3,
                owner="player",
                image=self.assets.bulletLeft if self.left else self.assets.bulletRight
            )
            projectile_manager.spawn(bullet)
            self.pistol_ammo -= 1
            self.muzzle_flash = 3
            self.shoot_cooldown = 18
            if self.assets.gunshot_sound:
                self.assets.gunshot_sound.play()
