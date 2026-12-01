# entities/enemy.py
import math
import pygame
from entities.projectile import Projectile


class Enemy:
    def __init__(self, x, y, width, height, assets, settings):
        self.x, self.y = x, y
        self.width, self.height = width, height

        # Movement
        self.vel = 2
        self.direction = 1

        # State
        self.state = "idle"
        self.health = 5
        self.maxhealth = 5
        self.visible = True

        # Combat
        self.shoot_cooldown = 0
        self.attack_range = 500
        self.stop_distance = 150

        # AI Memory
        self.memory_timer = 0
        self.memory_duration = 120

        # Patrol
        self.patrol_min = x - 100
        self.patrol_max = x + 100

        # Physics
        self.knockback_vel_x = 0
        self.knockback_vel_y = 0
        self.stun_timer = 0
        self.gravity = 0.8

        # Hitbox
        self.hitbox = pygame.Rect(self.x, self.y, self.width, self.height)

        # External
        self.assets = assets
        self.settings = settings  # must contain obstacles list

    # ---------------- UPDATE ----------------
    def update(self, player, projectile_manager):
        if not self.visible:
            return

        self.update_hitbox()

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        if self.stun_timer > 0:
            self.stun_timer -= 1
            return

        if self.apply_knockback():
            return

        self.ai(player, projectile_manager)

    def update_hitbox(self):
        self.hitbox.x = int(self.x)
        self.hitbox.y = int(self.y)

    # ---------------- AI CORE ----------------
    def base_ai(self, player):
        dx = player.x - self.x
        distance = abs(dx)

        self.direction = -1 if dx < 0 else 1
        can_see = self.has_line_of_sight(player)

        if can_see:
            self.memory_timer = self.memory_duration
        elif self.memory_timer > 0:
            self.memory_timer -= 1

        if self.memory_timer > 0:
            if distance < self.stop_distance:
                self.state = "attacking"
            else:
                self.state = "chasing"
        else:
            self.state = "patrolling"

        return dx, distance

    # ---------------- MOVEMENT ----------------
    def move(self):
        self.x += self.direction * self.vel

    def patrol(self):
        self.x += self.direction * self.vel

        if self.x <= self.patrol_min:
            self.x = self.patrol_min
            self.direction = 1
        elif self.x >= self.patrol_max:
            self.x = self.patrol_max
            self.direction = -1

    # ---------------- LINE OF SIGHT ----------------
    def has_line_of_sight(self, player):
        start = (self.x + self.width // 2, self.y + self.height // 2)
        end = (player.x + player.width // 2, player.y + player.height // 2)

        for rect in getattr(self.settings, "obstacles", []):
            if rect.clipline(start, end):
                return False
        return True

    # ---------------- KNOCKBACK ----------------
    def apply_knockback(self):
        if abs(self.knockback_vel_x) < 0.1 and abs(self.knockback_vel_y) < 0.1:
            return False

        self.x += self.knockback_vel_x
        self.y += self.knockback_vel_y

        self.knockback_vel_y += self.gravity
        self.knockback_vel_x *= 0.8

        return True

    # ---------------- AI (OVERRIDE) ----------------
    def ai(self, player, projectile_manager):
        dx, distance = self.base_ai(player)
        if self.state == "patrolling":
            self.patrol()
        elif self.state == "chasing":
            self.move()

    # ---------------- DRAW ----------------
    def draw(self, surface, camera):
        if not self.visible:
            return

        draw_x = self.x - camera.x
        draw_y = self.y - camera.y

        surface.blit(self.get_sprite(), (draw_x, draw_y))
        self.draw_health_bar(surface, draw_x, draw_y)

    def get_sprite(self):
        return self.assets.enemy_idle

    def draw_health_bar(self, surface, x, y):
        pygame.draw.rect(surface, (255, 0, 0), (x, y - 10, 40, 6))
        pygame.draw.rect(
            surface,
            (0, 255, 0),
            (x, y - 10, 40 * (self.health / self.maxhealth), 6)
        )

    # ---------------- DAMAGE ----------------
    def hit(self, damage, direction=0, force=0):
        self.health -= damage
        self.knockback_vel_x = direction * force
        self.knockback_vel_y = -force * 0.4
        self.stun_timer = 5

        if self.health <= 0:
            self.visible = False


class SniperEnemy(Enemy):
    def __init__(self, x, y, width, height, assets, settings):
        super().__init__(x, y, width, height, assets, settings)

        self.attack_range = 1000
        self.stop_distance = 500
        self.shoot_delay = 50
        self.aim_timer = 0

    def ai(self, player, projectile_manager):
        dx, distance = self.base_ai(player)

        if self.state == "patrolling":
            self.patrol()
        elif self.state == "chasing":
            self.move()
        elif self.state == "attacking":
            self.aim_timer += 1
            if self.aim_timer > 20 and self.shoot_cooldown == 0:
                self.shoot(player, projectile_manager)
                self.shoot_cooldown = self.shoot_delay
                self.aim_timer = 0

    def shoot(self, player, projectile_manager):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = max(math.hypot(dx, dy), 1)

        dx /= dist
        dy /= dist

        bullet = Projectile(
            self.x + self.width // 2,
            self.y + self.height // 2,
            direction=1,
            speed=12,
            damage=15,
            owner="enemy"
        )
        bullet.vel_x = dx * 12
        bullet.vel_y = dy * 12

        projectile_manager.spawn(bullet)

    def get_sprite(self):
        return self.assets.sniper_left if self.direction == -1 else self.assets.sniper_right


class ShotgunEnemy(Enemy):
    def __init__(self, x, y, width, height, assets, settings):
        super().__init__(x, y, width, height, assets, settings)

        self.attack_range = 300
        self.stop_distance = 120
        self.shoot_delay = 70

    def ai(self, player, projectile_manager):
        dx, distance = self.base_ai(player)

        if self.state == "patrolling":
            self.patrol()
        elif self.state == "chasing":
            self.move()
        elif self.state == "attacking":
            if self.shoot_cooldown == 0:
                self.shoot(projectile_manager)
                self.shoot_cooldown = self.shoot_delay

    def shoot(self, projectile_manager):
        spreads = [-0.3, -0.15, 0, 0.15, 0.3]

        for spread in spreads:
            bullet = Projectile(
                self.x + self.width // 2,
                self.y + self.height // 2,
                direction=self.direction,
                speed=10,
                damage=8,
                owner="enemy"
            )
            bullet.vel_x += spread * 10
            bullet.vel_y += spread * 5

            projectile_manager.spawn(bullet)

    def get_sprite(self):
        return self.assets.shotgun_left if self.direction == -1 else self.assets.shotgun_right
