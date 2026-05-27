import pygame
import sys
from settings import *
from scenes import StartScene, GameScene, PauseScene, EndScene


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    # Fonts - use system Chinese font
    font_path = "/System/Library/Fonts/STHeiti Medium.ttc"
    try:
        font_large = pygame.font.Font(font_path, 52)
        font_medium = pygame.font.Font(font_path, 26)
        font_small = pygame.font.Font(font_path, 18)
    except FileNotFoundError:
        font_large = pygame.font.SysFont("arialunicode", 52)
        font_medium = pygame.font.SysFont("arialunicode", 26)
        font_small = pygame.font.SysFont("arialunicode", 18)

    state = "start"
    start_scene = StartScene()
    game_scene = None
    pause_scene = None
    end_scene = None

    # Keep a reference to game scene when paused for background drawing
    paused_game_surface = None

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            # Dispatch events to current scene
            result = None
            if state == "start":
                result = start_scene.handle_event(event)
            elif state == "game":
                result = game_scene.handle_event(event)
            elif state == "pause":
                result = pause_scene.handle_event(event)
            elif state == "end":
                result = end_scene.handle_event(event)

            # Handle state transitions
            if result == "game":
                game_scene = GameScene()
                state = "game"
            elif result == "pause":
                pause_scene = PauseScene()
                paused_game_surface = screen.copy()
                state = "pause"
            elif result == "resume":
                state = "game"
            elif result == "start":
                start_scene = StartScene()
                state = "start"
            elif result == "end":
                end_scene = EndScene(
                    game_scene.score,
                    game_scene.elapsed_frames,
                    game_scene.difficulty_level
                )
                state = "end"

        # Update current scene
        if state == "start":
            start_scene.update()
        elif state == "game":
            transition = game_scene.update()
            if transition == "end":
                end_scene = EndScene(
                    game_scene.score,
                    game_scene.elapsed_frames,
                    game_scene.difficulty_level
                )
                state = "end"
        elif state == "pause":
            pause_scene.update()
        elif state == "end":
            end_scene.update()

        # Draw current scene
        if state == "start":
            start_scene.draw(screen, font_large, font_medium, font_small)
        elif state == "game":
            game_scene.draw(screen, font_large, font_medium, font_small)
        elif state == "pause":
            if paused_game_surface:
                screen.blit(paused_game_surface, (0, 0))
            pause_scene.draw(screen, font_large, font_medium, font_small)
        elif state == "end":
            end_scene.draw(screen, font_large, font_medium, font_small)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
