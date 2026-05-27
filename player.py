import pygame
import math
from settings import *


class Player:
    def __init__(self):
        self.x = 100
        self.y = SCREEN_HEIGHT // 2
        self.width = PLAYER_WIDTH
        self.height = PLAYER_HEIGHT
        self.speed = PLAYER_SPEED
        self.health = MAX_HEALTH
        self.invincible_timer = 0
        self.propeller_angle = 0

    @property
    def rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2,
                           self.width, self.height)

    @property
    def is_invincible(self):
        return self.invincible_timer > 0

    def take_damage(self, damage):
        if not self.is_invincible:
            self.health -= damage
            self.invincible_timer = INVINCIBLE_DURATION
            if self.health < 0:
                self.health = 0

    def update(self, keys):
        dx, dy = 0, 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = self.speed

        self.x += dx
        self.y += dy

        self.x = max(self.width // 2, min(SCREEN_WIDTH - self.width // 2, self.x))
        self.y = max(self.height // 2, min(SCREEN_HEIGHT - self.height // 2 - 40, self.y))

        if self.invincible_timer > 0:
            self.invincible_timer -= 1

        self.propeller_angle += 10

    def draw(self, surface):
        if self.is_invincible and self.invincible_timer % 6 < 3:
            return

        cx, cy = int(self.x), int(self.y)

        # Main body (ellipse)
        body_rect = pygame.Rect(cx - 22, cy - 12, 44, 24)
        pygame.draw.ellipse(surface, YELLOW, body_rect)
        pygame.draw.ellipse(surface, ORANGE, body_rect, 2)

        # Cockpit window
        window_rect = pygame.Rect(cx + 5, cy - 8, 14, 16)
        pygame.draw.ellipse(surface, LIGHT_BLUE, window_rect)
        pygame.draw.ellipse(surface, WHITE, window_rect, 1)

        # Top periscope
        pygame.draw.rect(surface, GRAY, (cx - 5, cy - 18, 4, 8))
        pygame.draw.circle(surface, DARK_GRAY, (cx - 3, cy - 20), 4)

        # Tail fin
        tail_points = [
            (cx - 22, cy),
            (cx - 32, cy - 10),
            (cx - 32, cy + 10),
        ]
        pygame.draw.polygon(surface, ORANGE, tail_points)

        # Propeller
        prop_x = cx - 32
        prop_offset = int(4 * math.sin(math.radians(self.propeller_angle)))
        pygame.draw.line(surface, GRAY, (prop_x, cy - 8 + prop_offset),
                         (prop_x, cy + 8 - prop_offset), 2)

        # Bottom light
        pygame.draw.circle(surface, (200, 255, 200), (cx + 10, cy + 12), 3)
