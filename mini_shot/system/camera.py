# system/camera.py


class Camera:
    def __init__(self, screen_width, screen_height, world_width, world_height):
        self.x = 0
        self.y = 0
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.world_width = world_width
        self.world_height = world_height

    def update(self, target):
        target_x = target.x + target.width // 2 - self.screen_width // 2
        target_y = target.y + target.height // 2 - self.screen_height // 2

        self.x = max(0, min(target_x, self.world_width - self.screen_width))
        self.y = max(0, min(target_y, self.world_height - self.screen_height))
