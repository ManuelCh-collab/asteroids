import pygame
import random
import os
import sys

# --- CONFIGURACIÓN DE RUTAS ---
# Esto asegura que play.py siempre encuentre a settings y entities
directorio_actual = os.path.dirname(os.path.abspath(__file__))
if directorio_actual not in sys.path:
    sys.path.append(directorio_actual)

# --- IMPORTACIONES ---
try:
    from settings import *
    from entities import Player, Asteroid, Bullet
except ImportError:
    # Si falla la anterior, intentamos importación directa de respaldo
    import settings
    from settings import WIDTH, HEIGHT, WHITE, BLACK, BLUE, GREEN, RED, FPS, FILE_MUSIC
    import entities
    from entities import Player, Asteroid, Bullet

def main():
    # Inicialización de Pygame
    pygame.mixer.pre_init(44100, -16, 2, 2048)
    pygame.init()
    pygame.mixer.init()
    
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("ASTEROIDS: AREPA BOSS")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Courier", 20, bold=True)

    # Carga de música
    if os.path.exists(FILE_MUSIC):
        try:
            pygame.mixer.music.load(FILE_MUSIC)
            pygame.mixer.music.play(-1)
        except: 
            pass

    # Objetos del juego
    player = Player()
    asteroids = [Asteroid(current_level=1) for _ in range(5)]
    bullets = []
    
    # Variables de estado
    game_state = "START"
    level = 1
    jump_cooldown = 0
    boss_health = 100
    fire_timer = 0
    inactivity_timer = 0
    earth_y = HEIGHT + 450
    show_screamer = False

    # --- BUCLE PRINCIPAL ---
    running = True
    while running:
        screen.fill(BLACK)
        dt = clock.tick(FPS)
        keys = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                if game_state != "PLAYING" and event.key == pygame.K_SPACE:
                    player.reset()
                    player.lives = 3
                    player.score = 0
                    level = 1
                    boss_health = 100
                    game_state = "PLAYING"
                    asteroids = [Asteroid(current_level=level) for _ in range(5)]
                    inactivity_timer = 0
                    earth_y = HEIGHT + 450
                    show_screamer = False
                
                elif game_state == "PLAYING" and event.key == pygame.K_SPACE and level < 10:
                    bullets.append(Bullet(player.pos, player.angle))
                
                if game_state == "PLAYING" and level >= 5 and event.key == pygame.K_LSHIFT:
                    if jump_cooldown <= 0:
                        player.pos = pygame.Vector2(random.randint(0, WIDTH), random.randint(0, HEIGHT))
                        jump_cooldown = 2000

        # LÓGICA DE JUEGO
        if game_state == "PLAYING":
            player.update()
            if jump_cooldown > 0: jump_cooldown -= dt
            
            if not (keys[pygame.K_UP] or keys[pygame.K_LEFT] or keys[pygame.K_RIGHT] or keys[pygame.K_SPACE]):
                inactivity_timer += dt
            else: inactivity_timer = 0
            
            if inactivity_timer > 10000: game_state = "EASTER_EGG"

            if level == 10 and keys[pygame.K_SPACE]:
                if fire_timer <= 0:
                    bullets.append(Bullet(player.pos, player.angle))
                    fire_timer = 150
            if fire_timer > 0: fire_timer -= dt

            for b in bullets[:]:
                b.update()
                if b.timer <= 0: bullets.remove(b)

            for a in asteroids[:]:
                a.update()
                if player.pos.distance_to(a.pos) < a.radius + 10:
                    player.lives -= 1
                    player.reset()
                    if player.lives <= 0: game_state = "GAMEOVER"

                for b in bullets[:]:
                    if b.pos.distance_to(a.pos) < a.radius:
                        if b in bullets: bullets.remove(b)
                        if level == 10:
                            boss_health -= 1
                            if boss_health <= 0:
                                asteroids.remove(a)
                                game_state = "VICTORY"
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

            # DIBUJAR
            player.draw(screen)
            for a in asteroids: a.draw(screen)
            for b in bullets: b.draw(screen)
            screen.blit(font.render(f"SCORE: {player.score}  LVL: {level}", True, WHITE), (10, 10))
            if inactivity_timer > 3000:
                sec = 10 - int(inactivity_timer/1000)
                screen.blit(font.render(f"IDLE WARNING: {sec}s", True, RED if sec < 4 else WHITE), (WIDTH//2 - 90, 10))

        elif game_state == "EASTER_EGG":
            pygame.draw.circle(screen, BLUE, (WIDTH // 2, int(earth_y)), 400)
            pygame.draw.circle(screen, GREEN, (WIDTH // 2 - 100, int(earth_y) - 50), 80)
            pygame.draw.circle(screen, GREEN, (WIDTH // 2 + 120, int(earth_y) + 30), 100)
            pygame.draw.circle(screen, WHITE, (WIDTH // 2, int(earth_y)), 400, 2)
            if earth_y > HEIGHT + 120: earth_y -= 0.8
            for a in asteroids:
                a.vel = pygame.Vector2(0, 1.2)
                a.update(); a.draw(screen)
                if a.pos.y > earth_y - 380: show_screamer = True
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