import pygame
import random
import math
from settings import *
from player import Player
from objects import Garbage, create_obstacle
from ui import draw_health_bar, draw_score, draw_timer, draw_difficulty_indicator


class Bubble:
    """Background decorative bubble."""

    def __init__(self):
        self.reset()
        self.y = random.randint(0, SCREEN_HEIGHT)

    def reset(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = SCREEN_HEIGHT + random.randint(10, 50)
        self.speed = random.uniform(0.3, 1.2)
        self.size = random.randint(2, 6)
        self.wobble_offset = random.uniform(0, math.pi * 2)
        self.alpha = random.randint(40, 120)

    def update(self):
        self.y -= self.speed
        self.x += math.sin(self.y * 0.02 + self.wobble_offset) * 0.3
        if self.y < -10:
            self.reset()

    def draw(self, surface):
        pygame.draw.circle(surface, (*LIGHT_BLUE, self.alpha),
                           (int(self.x), int(self.y)), self.size, 1)


class SeaFloor:
    """Animated sea floor background."""

    def __init__(self):
        self.segments = []
        x = 0
        while x < SCREEN_WIDTH + 60:
            height = random.randint(15, 40)
            self.segments.append((x, height))
            x += random.randint(20, 40)
        self.offset = 0

    def update(self, speed=0.5):
        self.offset += speed

    def draw(self, surface):
        base_y = SCREEN_HEIGHT - 35
        points = [(0, SCREEN_HEIGHT)]
        for x, h in self.segments:
            draw_x = (x - self.offset) % (SCREEN_WIDTH + 60) - 30
            points.append((draw_x, base_y - h))
        points.append((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.draw.polygon(surface, SAND, points)
        pygame.draw.lines(surface, DARK_GRAY, False,
                          [(p[0], p[1]) for p in points[1:-1]], 2)


class StartScene:
    def __init__(self):
        self.bubbles = [Bubble() for _ in range(BUBBLE_COUNT)]
        self.frame = 0

    def update(self):
        self.frame += 1
        for b in self.bubbles:
            b.update()

    def draw(self, surface, font_large, font_medium, font_small):
        surface.fill(DARK_BLUE)
        for b in self.bubbles:
            b.draw(surface)

        # Title
        title_y = 160 + int(math.sin(self.frame * 0.03) * 8)
        title = font_large.render("深海清道夫", True, CYAN)
        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, title_y))

        # Subtitle
        sub = font_small.render("驾驶潜水艇，清理海洋垃圾！", True, LIGHT_BLUE)
        surface.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, title_y + 70))

        # Instructions
        instructions = [
            "方向键 / WASD - 移动潜水艇",
            "收集垃圾得分，躲避障碍物",
            "按 ENTER 开始游戏",
        ]
        for i, text in enumerate(instructions):
            t = font_small.render(text, True, WHITE)
            surface.blit(t, (SCREEN_WIDTH // 2 - t.get_width() // 2, 340 + i * 35))

        # Blinking prompt
        if self.frame % 60 < 40:
            prompt = font_medium.render("按 ENTER 开始", True, YELLOW)
            surface.blit(prompt, (SCREEN_WIDTH // 2 - prompt.get_width() // 2, 480))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            return "game"
        return None


class GameScene:
    def __init__(self):
        self.player = Player()
        self.garbage_list = []
        self.obstacle_list = []
        self.bubbles = [Bubble() for _ in range(BUBBLE_COUNT)]
        self.sea_floor = SeaFloor()
        self.score = 0
        self.frame = 0
        self.elapsed_frames = 0
        self.difficulty_level = 1
        self.speed_multiplier = 1.0
        self.garbage_timer = 0
        self.obstacle_timer = 0
        self.collect_effects = []
        self.hit_effects = []

    @property
    def garbage_interval(self):
        interval = GARBAGE_SPAWN_INTERVAL - (self.difficulty_level - 1) * SPAWN_DECREASE
        return max(MIN_SPAWN_INTERVAL, interval)

    @property
    def obstacle_interval(self):
        interval = OBSTACLE_SPAWN_INTERVAL - (self.difficulty_level - 1) * SPAWN_DECREASE
        return max(MIN_SPAWN_INTERVAL + 10, interval)

    def update(self):
        self.frame += 1
        self.elapsed_frames += 1

        keys = pygame.key.get_pressed()
        self.player.update(keys)

        # Update difficulty
        new_level = self.score // DIFFICULTY_INTERVAL + 1
        if new_level > self.difficulty_level:
            self.difficulty_level = new_level
            self.speed_multiplier = 1.0 + (self.difficulty_level - 1) * SPEED_INCREASE

        # Spawn garbage
        self.garbage_timer += 1
        if self.garbage_timer >= self.garbage_interval:
            self.garbage_timer = 0
            self.garbage_list.append(Garbage(self.speed_multiplier))

        # Spawn obstacles
        self.obstacle_timer += 1
        if self.obstacle_timer >= self.obstacle_interval:
            self.obstacle_timer = 0
            self.obstacle_list.append(create_obstacle(self.speed_multiplier))

        # Update objects
        for g in self.garbage_list:
            g.update()
        for o in self.obstacle_list:
            o.update()
        for b in self.bubbles:
            b.update()
        self.sea_floor.update(self.speed_multiplier * 0.5)

        # Collision: garbage collection
        player_rect = self.player.rect
        for g in self.garbage_list[:]:
            if player_rect.colliderect(g.rect):
                self.score += GARBAGE_SCORE
                self.collect_effects.append((g.x, g.y, 20))
                self.garbage_list.remove(g)

        # Collision: obstacles
        for o in self.obstacle_list[:]:
            if player_rect.colliderect(o.rect):
                self.player.take_damage(OBSTACLE_DAMAGE)
                self.hit_effects.append((self.player.x, self.player.y, 15))
                self.obstacle_list.remove(o)

        # Remove off-screen objects
        self.garbage_list = [g for g in self.garbage_list if not g.is_off_screen()]
        self.obstacle_list = [o for o in self.obstacle_list if not o.is_off_screen()]

        # Update effects
        self.collect_effects = [(x, y, t - 1) for x, y, t in self.collect_effects if t > 0]
        self.hit_effects = [(x, y, t - 1) for x, y, t in self.hit_effects if t > 0]

        # Check game over
        if self.player.health <= 0:
            return "end"
        return None

    def draw(self, surface, font_large, font_medium, font_small):
        # Background gradient
        for y in range(0, SCREEN_HEIGHT, 4):
            ratio = y / SCREEN_HEIGHT
            r = int(DARK_BLUE[0] + (DEEP_BLUE[0] - DARK_BLUE[0]) * ratio)
            g = int(DARK_BLUE[1] + (DEEP_BLUE[1] - DARK_BLUE[1]) * ratio)
            b = int(DARK_BLUE[2] + (DEEP_BLUE[2] - DARK_BLUE[2]) * ratio)
            pygame.draw.rect(surface, (r, g, b), (0, y, SCREEN_WIDTH, 4))

        # Sea floor
        self.sea_floor.draw(surface)

        # Bubbles
        for bubble in self.bubbles:
            bubble.draw(surface)

        # Garbage
        for g in self.garbage_list:
            g.draw(surface)

        # Obstacles
        for o in self.obstacle_list:
            o.draw(surface)

        # Player
        self.player.draw(surface)

        # Collect effects (green sparkle)
        for x, y, t in self.collect_effects:
            alpha = int(255 * t / 20)
            size = 20 - t
            pygame.draw.circle(surface, GREEN, (int(x), int(y)), size, 2)
            score_text = font_small.render(f"+{GARBAGE_SCORE}", True, GREEN)
            surface.blit(score_text, (int(x) - 10, int(y) - 20 - (20 - t)))

        # Hit effects (red flash)
        for x, y, t in self.hit_effects:
            size = 15 - t
            pygame.draw.circle(surface, RED, (int(x), int(y)), size + 5, 2)

        # HUD
        draw_health_bar(surface, self.player.health)
        draw_score(surface, self.score, font_small)
        draw_timer(surface, self.elapsed_frames // FPS, font_small)
        draw_difficulty_indicator(surface, self.difficulty_level, font_small)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "pause"
        return None


class PauseScene:
    def __init__(self):
        self.frame = 0

    def update(self):
        self.frame += 1

    def draw(self, surface, font_large, font_medium, font_small):
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))

        # Pause text
        title = font_large.render("暂停", True, WHITE)
        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 200))

        instructions = [
            "按 ESC 继续游戏",
            "按 Q 返回主菜单",
        ]
        for i, text in enumerate(instructions):
            t = font_medium.render(text, True, LIGHT_BLUE)
            surface.blit(t, (SCREEN_WIDTH // 2 - t.get_width() // 2, 320 + i * 50))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "resume"
            elif event.key == pygame.K_q:
                return "start"
        return None


class EndScene:
    def __init__(self, score, elapsed_frames, difficulty_level):
        self.score = score
        self.time_played = elapsed_frames // FPS
        self.difficulty_level = difficulty_level
        self.frame = 0
        self.bubbles = [Bubble() for _ in range(BUBBLE_COUNT)]

    def update(self):
        self.frame += 1
        for b in self.bubbles:
            b.update()

    def draw(self, surface, font_large, font_medium, font_small):
        surface.fill(DARK_BLUE)
        for b in self.bubbles:
            b.draw(surface)

        # Game Over
        title = font_large.render("游戏结束", True, RED)
        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 120))

        # Stats
        minutes = self.time_played // 60
        seconds = self.time_played % 60
        stats = [
            f"最终得分: {self.score}",
            f"生存时间: {minutes:02d}:{seconds:02d}",
            f"最高难度: Lv.{self.difficulty_level}",
        ]
        for i, text in enumerate(stats):
            t = font_medium.render(text, True, WHITE)
            surface.blit(t, (SCREEN_WIDTH // 2 - t.get_width() // 2, 240 + i * 50))

        # Rating
        if self.score >= 500:
            rating = "海洋守护者！"
            color = YELLOW
        elif self.score >= 200:
            rating = "优秀清洁员！"
            color = GREEN
        else:
            rating = "继续加油！"
            color = LIGHT_BLUE
        r = font_medium.render(rating, True, color)
        surface.blit(r, (SCREEN_WIDTH // 2 - r.get_width() // 2, 410))

        # Restart prompt
        if self.frame % 60 < 40:
            prompt = font_small.render("按 ENTER 重新开始  |  按 Q 返回主菜单", True, WHITE)
            surface.blit(prompt, (SCREEN_WIDTH // 2 - prompt.get_width() // 2, 500))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                return "game"
            elif event.key == pygame.K_q:
                return "start"
        return None
