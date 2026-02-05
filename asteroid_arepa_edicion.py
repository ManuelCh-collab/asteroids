import pygame
import random
import math
import os

# --- CONFIGURACIÓN ---
pygame.mixer.pre_init(44100, -16, 2, 2048)
pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 800, 600
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 200)
GREEN = (0, 150, 0)
RED = (255, 0, 0)
FPS = 60
FILE_MUSIC = "musica.flac" 

# --- CLASES ---
class Player:
    def __init__(self):
        self.reset()
        self.lives = 3
        self.score = 0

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
        
        # Velocidad progresiva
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

# --- FUNCIÓN PRINCIPAL ---
def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("ASTEROIDS: AREPA BOSS & PLANET IMPACT")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Courier", 20, bold=True)

    if os.path.exists(FILE_MUSIC):
        try:
            pygame.mixer.music.load(FILE_MUSIC)
            pygame.mixer.music.play(-1)
        except: pass

    player = Player()
    asteroids = [Asteroid(current_level=1) for _ in range(5)]
    bullets = []
    game_state = "START"
    level = 1
    
    # Variables Easter Egg y Boss
    jump_cooldown = 0
    boss_health = 100
    fire_timer = 0
    inactivity_timer = 0
    earth_y = HEIGHT + 450
    show_screamer = False

    running = True
    while running:
        screen.fill(BLACK)
        dt = clock.tick(FPS)
        
        keys = pygame.key.get_pressed()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            if event.type == pygame.KEYDOWN:
                if game_state != "PLAYING" and event.key == pygame.K_SPACE:
                    player.reset(); player.lives = 3; player.score = 0
                    level = 1; boss_health = 100; game_state = "PLAYING"
                    asteroids = [Asteroid(current_level=level) for _ in range(5)]
                    inactivity_timer = 0; earth_y = HEIGHT + 450; show_screamer = False
                elif game_state == "PLAYING" and event.key == pygame.K_SPACE and level < 10:
                    bullets.append(Bullet(player.pos, player.angle))

                if game_state == "PLAYING" and level >= 5 and event.key == pygame.K_LSHIFT:
                    if jump_cooldown <= 0:
                        player.pos = pygame.Vector2(random.randint(0, WIDTH), random.randint(0, HEIGHT))
                        jump_cooldown = 2000

        # --- LÓGICA DE JUEGO ---
        if game_state == "PLAYING":
            player.update()
            if jump_cooldown > 0: jump_cooldown -= dt
            
            # Detector de Inactividad (10 segundos)
            if not (keys[pygame.K_UP] or keys[pygame.K_LEFT] or keys[pygame.K_RIGHT] or keys[pygame.K_SPACE]):
                inactivity_timer += dt
            else:
                inactivity_timer = 0
            
            if inactivity_timer > 10000:
                game_state = "EASTER_EGG"

            # Auto-disparo en nivel 10
            if level == 10 and keys[pygame.K_SPACE]:
                if fire_timer <= 0:
                    bullets.append(Bullet(player.pos, player.angle))
                    fire_timer = 150
            if fire_timer > 0: fire_timer -= dt

            # Balas y Colisiones
            for b in bullets[:]:
                b.update()
                if b.timer <= 0: bullets.remove(b)

            for a in asteroids[:]:
                a.update()
                if player.pos.distance_to(a.pos) < a.radius + 10:
                    player.lives -= 1; player.reset()
                    if player.lives <= 0: game_state = "GAMEOVER"

                for b in bullets[:]:
                    if b.pos.distance_to(a.pos) < a.radius:
                        if b in bullets: bullets.remove(b)
                        if level == 10:
                            boss_health -= 1
                            if boss_health <= 0: asteroids.remove(a); game_state = "VICTORY"
                        else:
                            player.score += 10
                            if a.size > 1:
                                asteroids.append(Asteroid(a.pos, a.size - 1, current_level=level))
                                asteroids.append(Asteroid(a.pos, a.size - 1, current_level=level))
                            asteroids.remove(a)
                        break

            if not asteroids and level < 10:
                level += 1
                asteroids = [Asteroid(is_arepa=(level == 10), current_level=level) for _ in range(1 if level == 10 else 5 + level)]

        # --- DIBUJADO Y EASTER EGG ---
        if game_state == "PLAYING":
            player.draw(screen)
            for a in asteroids: a.draw(screen)
            for b in bullets: b.draw(screen)
            
            # HUD
            screen.blit(font.render(f"SCORE: {player.score}  LVL: {level}", True, WHITE), (10, 10))
            if inactivity_timer > 3000:
                sec = 10 - int(inactivity_timer/1000)
                screen.blit(font.render(f"IDLE WARNING: {sec}s", True, RED if sec < 4 else WHITE), (WIDTH//2 - 90, 10))

        elif game_state == "EASTER_EGG":
            # 1. Dibujar la Tierra con Continentes
            pygame.draw.circle(screen, BLUE, (WIDTH // 2, int(earth_y)), 400) # Océano
            # Dibujamos "manchas" verdes para los continentes
            pygame.draw.circle(screen, GREEN, (WIDTH // 2 - 100, int(earth_y) - 50), 80)
            pygame.draw.circle(screen, GREEN, (WIDTH // 2 + 120, int(earth_y) + 30), 100)
            pygame.draw.circle(screen, GREEN, (WIDTH // 2 - 30, int(earth_y) + 120), 70)
            pygame.draw.circle(screen, WHITE, (WIDTH // 2, int(earth_y)), 400, 2) # Borde atmósfera
            
            if earth_y > HEIGHT + 120: earth_y -= 0.8 # Subida suave
            
            # 2. Asteroides caen lento
            for a in asteroids:
                a.vel = pygame.Vector2(0, 1.2) # Velocidad de caída reducida
                a.update(); a.draw(screen)
                if a.pos.y > earth_y - 380: # Al tocar el océano azul
                    show_screamer = True

            if show_screamer:
                screen.fill(RED)
                screen.blit(font.render("¡COLISIÓN GLOBAL!", True, BLACK), (WIDTH//2-100, HEIGHT//2))

        elif game_state == "START":
            screen.blit(font.render("PRESIONA ESPACIO PARA INICIAR", True, WHITE), (WIDTH//2-170, HEIGHT//2))
        elif game_state == "GAMEOVER":
            screen.blit(font.render("GAME OVER", True, WHITE), (WIDTH//2-60, HEIGHT//2))
        elif game_state == "VICTORY":
            screen.blit(font.render("¡VICTORIA! LA AREPA EXPLOTÓ", True, WHITE), (WIDTH//2-150, HEIGHT//2))

        pygame.display.flip()
    pygame.quit()

if __name__ == "__main__":
    main()
