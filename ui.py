import pygame
from settings import *


def draw_health_bar(surface, health):
    """Draw health hearts in the top-left."""
    x_start = 15
    y = 15
    for i in range(MAX_HEALTH):
        cx = x_start + i * 28
        cy = y + 10
        if i < health:
            _draw_heart(surface, cx, cy, RED)
        else:
            _draw_heart(surface, cx, cy, DARK_GRAY)


def _draw_heart(surface, cx, cy, color):
    """Draw a small heart shape."""
    pygame.draw.circle(surface, color, (cx - 4, cy - 2), 5)
    pygame.draw.circle(surface, color, (cx + 4, cy - 2), 5)
    points = [(cx - 9, cy), (cx, cy + 9), (cx + 9, cy)]
    pygame.draw.polygon(surface, color, points)


def draw_score(surface, score, font):
    """Draw score in the top-right."""
    text = font.render(f"分数: {score}", True, WHITE)
    surface.blit(text, (SCREEN_WIDTH - text.get_width() - 15, 12))


def draw_timer(surface, elapsed_seconds, font):
    """Draw elapsed time."""
    minutes = elapsed_seconds // 60
    seconds = elapsed_seconds % 60
    text = font.render(f"时间: {minutes:02d}:{seconds:02d}", True, LIGHT_BLUE)
    surface.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 12))


def draw_difficulty_indicator(surface, level, font):
    """Draw current difficulty level."""
    text = font.render(f"难度: Lv.{level}", True, ORANGE)
    surface.blit(text, (SCREEN_WIDTH - text.get_width() - 15, 38))
