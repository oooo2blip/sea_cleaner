import pygame
import random
import math
from settings import *


class Garbage:
    """Floating garbage items to collect for points."""

    TYPES = ["bottle", "can", "bag"]

    def __init__(self, speed_multiplier=1.0):
        self.type = random.choice(self.TYPES)
        self.x = SCREEN_WIDTH + 30
        self.y = random.randint(40, SCREEN_HEIGHT - 80)
        self.speed = GARBAGE_BASE_SPEED * speed_multiplier + random.uniform(-0.5, 0.5)
        self.size = 18
        self.bob_offset = random.uniform(0, math.pi * 2)
        self.frame = 0

    @property
    def rect(self):
        return pygame.Rect(self.x - self.size, self.y - self.size,
                           self.size * 2, self.size * 2)

    def update(self):
        self.x -= self.speed
        self.frame += 1
        self.y += math.sin(self.frame * 0.05 + self.bob_offset) * 0.5

    def is_off_screen(self):
        return self.x < -40

    def draw(self, surface):
        cx, cy = int(self.x), int(self.y)

        if self.type == "bottle":
            # Plastic bottle
            pygame.draw.rect(surface, (180, 230, 180), (cx - 5, cy - 12, 10, 24), border_radius=4)
            pygame.draw.rect(surface, (150, 200, 150), (cx - 3, cy - 16, 6, 6))
            pygame.draw.rect(surface, GREEN, (cx - 5, cy - 12, 10, 24), 1, border_radius=4)

        elif self.type == "can":
            # Aluminum can
            pygame.draw.rect(surface, (200, 200, 210), (cx - 6, cy - 9, 12, 18), border_radius=3)
            pygame.draw.rect(surface, RED, (cx - 6, cy - 4, 12, 8))
            pygame.draw.rect(surface, GRAY, (cx - 6, cy - 9, 12, 18), 1, border_radius=3)

        elif self.type == "bag":
            # Plastic bag
            points = [
                (cx, cy - 14),
                (cx + 10, cy - 5),
                (cx + 8, cy + 10),
                (cx - 2, cy + 12),
                (cx - 10, cy + 6),
                (cx - 9, cy - 6),
            ]
            pygame.draw.polygon(surface, (220, 220, 240), points)
            pygame.draw.polygon(surface, (180, 180, 200), points, 1)


class Jellyfish:
    """Jellyfish obstacle that drifts and pulses."""

    def __init__(self, speed_multiplier=1.0):
        self.x = SCREEN_WIDTH + 30
        self.y = random.randint(60, SCREEN_HEIGHT - 100)
        self.speed = OBSTACLE_BASE_SPEED * speed_multiplier + random.uniform(-0.3, 0.3)
        self.size = 20
        self.frame = random.randint(0, 100)
        self.pulse = 0

    @property
    def rect(self):
        return pygame.Rect(self.x - self.size, self.y - self.size,
                           self.size * 2, self.size * 2)

    def update(self):
        self.x -= self.speed
        self.frame += 1
        self.pulse = math.sin(self.frame * 0.08) * 3
        self.y += math.sin(self.frame * 0.03) * 1.2

    def is_off_screen(self):
        return self.x < -40

    def draw(self, surface):
        cx, cy = int(self.x), int(self.y)
        pulse = int(self.pulse)

        # Bell/dome
        bell_rect = pygame.Rect(cx - 14 - pulse, cy - 16, 28 + pulse * 2, 22)
        pygame.draw.ellipse(surface, (180, 100, 220, 180), bell_rect)
        pygame.draw.ellipse(surface, PURPLE, bell_rect, 2)

        # Tentacles
        for i in range(-2, 3):
            tx = cx + i * 6
            for j in range(3):
                ty = cy + 6 + j * 8 + int(math.sin(self.frame * 0.1 + i + j) * 3)
                pygame.draw.circle(surface, PINK, (tx, ty), 2)


class DarkCurrent:
    """Dark current obstacle - a swirling area."""

    def __init__(self, speed_multiplier=1.0):
        self.x = SCREEN_WIDTH + 50
        self.y = random.randint(80, SCREEN_HEIGHT - 120)
        self.speed = OBSTACLE_BASE_SPEED * speed_multiplier * 0.8
        self.width = 60
        self.height = 40
        self.frame = random.randint(0, 100)

    @property
    def rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2,
                           self.width, self.height)

    def update(self):
        self.x -= self.speed
        self.frame += 1

    def is_off_screen(self):
        return self.x < -60

    def draw(self, surface):
        cx, cy = int(self.x), int(self.y)

        # Swirling dark area
        for i in range(5):
            angle = self.frame * 0.05 + i * math.pi * 2 / 5
            rx = cx + int(math.cos(angle) * 20)
            ry = cy + int(math.sin(angle) * 12)
            pygame.draw.circle(surface, (30, 40, 80), (rx, ry), 8)

        # Central vortex lines
        for i in range(3):
            angle = self.frame * 0.08 + i * math.pi * 2 / 3
            sx = cx + int(math.cos(angle) * 8)
            sy = cy + int(math.sin(angle) * 5)
            ex = cx + int(math.cos(angle + 1) * 22)
            ey = cy + int(math.sin(angle + 1) * 14)
            pygame.draw.line(surface, (60, 80, 140), (sx, sy), (ex, ey), 2)


class Rock:
    """Seabed rock obstacle - spawns from the bottom."""

    def __init__(self, speed_multiplier=1.0):
        self.x = SCREEN_WIDTH + 30
        self.y = SCREEN_HEIGHT - 60
        self.speed = OBSTACLE_BASE_SPEED * speed_multiplier * 0.6
        self.width = random.randint(30, 50)
        self.height = random.randint(30, 60)
        self._generate_points()

    def _generate_points(self):
        cx = 0
        cy = 0
        self.points_offset = []
        num_points = random.randint(5, 7)
        for i in range(num_points):
            angle = (i / num_points) * math.pi * 2 - math.pi / 2
            r = random.uniform(0.7, 1.0)
            px = int(math.cos(angle) * self.width // 2 * r)
            py = int(math.sin(angle) * self.height // 2 * r)
            self.points_offset.append((px, py))

    @property
    def rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2,
                           self.width, self.height)

    def update(self):
        self.x -= self.speed

    def is_off_screen(self):
        return self.x < -60

    def draw(self, surface):
        cx, cy = int(self.x), int(self.y)
        points = [(cx + px, cy + py) for px, py in self.points_offset]
        pygame.draw.polygon(surface, DARK_GRAY, points)
        pygame.draw.polygon(surface, GRAY, points, 2)


def create_obstacle(speed_multiplier=1.0):
    """Factory function to create a random obstacle."""
    choice = random.choices(
        [Jellyfish, DarkCurrent, Rock],
        weights=[40, 30, 30],
        k=1
    )[0]
    return choice(speed_multiplier)
