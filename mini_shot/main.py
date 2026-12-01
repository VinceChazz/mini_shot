# main.py
import os
import sys
import pygame

from system import settings
from system.asset_loader import GameAssets
from world.world import World


def main():
    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error:
        pass

    screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
    pygame.display.set_caption(settings.TITLE)
    clock = pygame.time.Clock()

    base_dir = os.path.dirname(os.path.abspath(__file__))
    assets = GameAssets(os.path.join(base_dir, "assets"))

    if os.path.exists(assets.bg_music_path):
        try:
            pygame.mixer.music.load(assets.bg_music_path)
            pygame.mixer.music.play(-1)
        except pygame.error:
            pass

    world = World(assets, settings)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        keys = pygame.key.get_pressed()
        world.update(keys)
        world.draw(screen)

        pygame.display.flip()
        clock.tick(settings.FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
