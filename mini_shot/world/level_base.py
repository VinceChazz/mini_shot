# world/level_base.py


class BaseLevel:
    def __init__(self, assets, settings):
        self.assets = assets
        self.settings = settings

        self.player = None
        self.enemies = []
        self.obstacles = []

    def load(self):
        """Load level content (override in child classes)"""
        pass

    def update(self, keys=None):
        """Update game logic"""
        pass

    def draw(self, surface):
        """Draw everything"""
        pass
