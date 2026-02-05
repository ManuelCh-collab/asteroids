import pygame
import random
from settings import WIDTH, HEIGHT, WHITE

class Player:
    def __init__(self):
        self.lives = 3
        self.score = 0
        self.reset()

    def reset(self):
        self.pos = pygame.Vector2(WIDTH // 2, HEIGHT // 2)
        self.vel = pygame.Vector2(0, 0)
        self.angle = 0
        self.points = [[0, -15], [-10, 15], [0, 10], [10, 15]]

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]: self.angle += 5
        if keys[pygame.K_RIGHT]: self.angle -= 5
        if keys[pygame.K_UP]:
            acc = pygame.Vector2(0, -0.2).rotate(-self.angle)
            self.vel += acc
        self.pos += self.vel
        self.vel *= 0.99
        self.pos.x %= WIDTH
        self.pos.y %= HEIGHT

    def draw(self, surface):
        rotated_pts = [self.pos + pygame.Vector2(p).rotate(-self.angle) for p in self.points]
        pygame.draw.polygon(surface, WHITE, rotated_pts, 2)

class Asteroid:
    def __init__(self, pos=None, size=3, is_arepa=False, current_level=1):
        self.size = size
        self.is_arepa = is_arepa
        self.radius = 150 if is_arepa else size * 15
        self.pos = pygame.Vector2(pos) if pos else self.get_random_pos()
        
        if is_arepa: speed_mult = 0.5
        elif current_level <= 3: speed_mult = 0.6
        else: speed_mult = 0.6 + (current_level * 0.15)
            
        self.vel = pygame.Vector2(random.uniform(-1, 1), random.uniform(-1, 1)) * speed_mult * (4 - size)
        self.vertices = [pygame.Vector2(self.radius * random.uniform(0.8, 1.2), 0).rotate(i * 36) for i in range(10)]

    def get_random_pos(self):
        p = pygame.Vector2(random.randint(0, WIDTH), random.randint(0, HEIGHT))
        while p.distance_to(pygame.Vector2(WIDTH//2, HEIGHT//2)) < 150:
            p = pygame.Vector2(random.randint(0, WIDTH), random.randint(0, HEIGHT))
        return p

    def update(self):
        self.pos += self.vel
        self.pos.x %= WIDTH
        self.pos.y %= HEIGHT

    def draw(self, surface):
        if self.is_arepa:
            cx, cy = int(self.pos.x), int(self.pos.y)
            pygame.draw.circle(surface, WHITE, (cx, cy), self.radius, 2)
            for i in range(-100, 101, 40):
                pygame.draw.line(surface, WHITE, (cx-80, cy+i), (cx+80, cy+i), 1)
        else:
            pts = [self.pos + v for v in self.vertices]
            pygame.draw.polygon(surface, WHITE, pts, 2)

class Bullet:
    def __init__(self, pos, angle):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(0, -10).rotate(-angle)
        self.timer = 50

    def update(self):
        self.pos += self.vel
        self.timer -= 1

    def draw(self, surface):
        pygame.draw.circle(surface, WHITE, (int(self.pos.x), int(self.pos.y)), 2)