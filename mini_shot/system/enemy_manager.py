# system/enemy_manager.py
from entities.enemy import Enemy, SniperEnemy, ShotgunEnemy


class EnemyManager:
    def __init__(self, assets, settings):
        self.enemies = []
        self.assets = assets
        self.settings = settings

    # ---------------- SPAWN ----------------
    def spawn(self, enemy_type, x, y, width, height):
        if enemy_type == "sniper":
            enemy = SniperEnemy(x, y, width, height, self.assets, self.settings)
        elif enemy_type == "shotgun":
            enemy = ShotgunEnemy(x, y, width, height, self.assets, self.settings)
        else:
            enemy = Enemy(x, y, width, height, self.assets, self.settings)

        self.enemies.append(enemy)
        return enemy

    # ---------------- BULK SPAWN ----------------
    def spawn_group(self, spawn_list, width, height):
        for enemy_type, x, y in spawn_list:
            self.spawn(enemy_type, x, y, width, height)

    # ---------------- PATROL ZONES ----------------
    def spawn_patrol(self, enemy_type, x, y, width, height, patrol_min, patrol_max):
        enemy = self.spawn(enemy_type, x, y, width, height)
        enemy.patrol_min = patrol_min
        enemy.patrol_max = patrol_max
        return enemy

    # ---------------- UPDATE ----------------
    def update(self, player, projectile_manager):
        for enemy in self.enemies:
            enemy.update(player, projectile_manager)

        self.enemies = [e for e in self.enemies if e.visible]

    # ---------------- DRAW ----------------
    def draw(self, surface, camera):
        for enemy in self.enemies:
            enemy.draw(surface, camera)

    # ---------------- UTIL ----------------
    def clear(self):
        self.enemies.clear()

    def get_all(self):
        return self.enemies
