"""
NEO NOVA: ASTRAL BREAKER
Main Entry Point
"""
import sys
import pygame
from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, TITLE, FPS
from src.game import Game

def create_window_icon():
    icon_surf = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.polygon(icon_surf, (0, 240, 255), [(16, 2), (28, 26), (16, 20), (4, 26)])
    pygame.draw.circle(icon_surf, (255, 30, 120), (16, 16), 4)
    return icon_surf

def main():
    pygame.init()
    pygame.display.set_caption(TITLE)
    pygame.display.set_icon(create_window_icon())

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()

    game = Game()
    running = True

    while running:
        # Delta time calculation in seconds (capped to prevent delta spikes during window movement)
        raw_dt = clock.tick(FPS) / 1000.0
        dt = min(raw_dt, 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                game.handle_event(event)

        game.update(dt)
        game.draw(screen)

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
