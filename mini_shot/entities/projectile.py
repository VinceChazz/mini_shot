# entities/projectile.py
import pygame


class Projectile:
    def __init__(self, x, y, direction, speed, damage, owner, image=None, gravity=0.0):
        self.x = x
        self.y = y

        self.vel_x = speed * direction
        self.vel_y = 0

        self.damage = damage
        self.owner = owner  # "player" or "enemy"
        self.gravity = gravity

        self.image = image
        self.radius = 6 if image is None else None

        self.max_distance = 800
        self.start_x = x

        if image:
            self.rect = image.get_rect(topleft=(x, y))
        else:
            self.rect = pygame.Rect(x - 6, y - 6, 12, 12)

    # ---------------- UPDATE ----------------
    def update(self, settings):
        self.x += self.vel_x
        self.y += self.vel_y

        if self.gravity:
            self.vel_y += self.gravity

        self.update_rect()

    def update_rect(self):
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    # ---------------- DRAW ----------------
    def draw(self, surface, camera):
        draw_x = self.x - camera.x
        draw_y = self.y - camera.y

        if self.image:
            surface.blit(self.image, (draw_x, draw_y))
        else:
            pygame.draw.circle(surface, (255, 200, 50), (int(draw_x), int(draw_y)), self.radius)

    # ---------------- LOGIC ----------------
    def is_off_screen(self, world_width):
        return (
            abs(self.x - self.start_x) > self.max_distance
            or self.x < 0
            or self.x > world_width
        )
