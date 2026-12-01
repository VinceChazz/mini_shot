# system/projectile_manager.py


class ProjectileManager:
    def __init__(self):
        self.projectiles = []

    # ---------------- SPAWN ----------------
    def spawn(self, projectile):
        self.projectiles.append(projectile)

    # ---------------- UPDATE ----------------
    def update(self, settings, world_width):
        for p in self.projectiles[:]:
            p.update(settings)

            if p.is_off_screen(world_width):
                self.projectiles.remove(p)

    # ---------------- DRAW ----------------
    def draw(self, surface, camera):
        for p in self.projectiles:
            p.draw(surface, camera)

    # ---------------- COLLISIONS ----------------
    def handle_collisions(self, player, enemies):
        for p in self.projectiles[:]:
            if p.owner == "player":
                for e in enemies:
                    if e.visible and p.rect.colliderect(e.hitbox):
                        e.hit(p.damage, 1 if p.vel_x > 0 else -1, 8)
                        if p in self.projectiles:
                            self.projectiles.remove(p)
                        break

            elif p.owner == "enemy":
                if not player.dead and p.rect.colliderect(player.hitbox):
                    player.hit()
                    if p in self.projectiles:
                        self.projectiles.remove(p)
