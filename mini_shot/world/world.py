# world/world.py
from world.level1 import Level1


class World:
    def __init__(self, assets, settings):
        self.assets = assets
        self.settings = settings

        self.current_level = None
        self.level_index = 1
        self.load_level(self.level_index)

    def load_level(self, level_number):
        if level_number == 1:
            self.current_level = Level1(self.assets, self.settings)

        self.current_level.load()

    def update(self, keys=None):
        self.current_level.update(keys)

    def draw(self, surface):
        self.current_level.draw(surface)
