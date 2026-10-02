import pygame
import random
import time
import sys
import math


# ─────────────────────────────────────────────
#  Constantes
# ─────────────────────────────────────────────
WIDTH, HEIGHT   = 800, 500
FPS             = 60
WHITE           = (255, 255, 255)
BLACK           = (20,  20,  20)
GRAY_DARK       = (35,  35,  35)
GRAY_ROAD       = (55,  55,  55)
YELLOW          = (240, 200, 50)
BLUE_PLAYER     = (70,  130, 200)
BLUE_LIGHT      = (120, 180, 240)
RED_OBS         = (220, 50,  50)
GREEN_HUD       = (80,  200, 120)
RED_HUD         = (220, 80,  80)
WHITE_HUD       = (240, 240, 240)
ORANGE          = (255, 160, 40)

ROAD_TOP        = 60
ROAD_BOTTOM     = HEIGHT - 60


# ─────────────────────────────────────────────
#  Joueur
# ─────────────────────────────────────────────
class Player:
    W, H     = 52, 30
    SPEED_V  = 5          # vitesse verticale (haut/bas)
    SPEED_FWD = 4         # vitesse avancement horizontal (5 doigts)
    MAX_X    = WIDTH - 160

    def __init__(self):
        self.x    = 100
        self.y    = HEIGHT // 2 - self.H // 2
        self.vx   = 0
        self.vy   = 0
        self.alive = True

    def move(self, gesture: str):
        # Remise à zéro des vélocités
        self.vx = 0
        self.vy = 0

        if gesture == "ONE FINGER":
            self.vy = -self.SPEED_V
        elif gesture == "CLOSED":
            self.vy = self.SPEED_V
        elif gesture == "FIVE FINGERS":
            self.vx = self.SPEED_FWD

        # Application + clamp
        self.y = max(ROAD_TOP,     min(ROAD_BOTTOM - self.H, self.y + self.vy))
        self.x = max(60,           min(self.MAX_X,           self.x + self.vx))

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x, self.y, self.W, self.H)

    def draw(self, surface: pygame.Surface):
        rx, ry = self.x, self.y
        w,  h  = self.W, self.H

        # Corps principal
        pygame.draw.rect(surface, BLUE_PLAYER,
                         (rx, ry, w, h), border_radius=7)
        # Reflet haut
        pygame.draw.rect(surface, BLUE_LIGHT,
                         (rx + 4, ry + 4, w - 8, h // 3),
                         border_radius=4)
        # Roues
        wheel_r = 8
        for wx in [rx + 10, rx + w - 12]:
            pygame.draw.circle(surface, (20, 20, 20), (wx, ry + h), wheel_r)
            pygame.draw.circle(surface, (80, 80, 80), (wx, ry + h), wheel_r - 3)
        # Phare avant
        pygame.draw.circle(surface, YELLOW, (rx + w, ry + h // 2), 4)


# ─────────────────────────────────────────────
#  Obstacle
# ─────────────────────────────────────────────
class Obstacle:
    SIZE   = 32
    MIN_SP = 3
    MAX_SP = 7

    def __init__(self, speed_bonus: float = 0.0):
        self._speed_bonus = speed_bonus
        self.reset()

    def reset(self):
        self.x     = WIDTH + random.randint(50, 200)
        self.y     = random.randint(ROAD_TOP + 10, ROAD_BOTTOM - self.SIZE - 10)
        self.speed = random.uniform(self.MIN_SP, self.MAX_SP) + self._speed_bonus

    def update(self):
        self.x -= self.speed
        if self.x < -self.SIZE * 2:
            self.reset()

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x, self.y, self.SIZE, self.SIZE)

    def draw(self, surface: pygame.Surface):
        cx = self.x + self.SIZE // 2
        cy = self.y + self.SIZE // 2
        s  = self.SIZE // 2 - 2
        thickness = 4
        # Croix rouge épaisse
        pygame.draw.line(surface, RED_OBS,
                         (cx - s, cy - s), (cx + s, cy + s), thickness)
        pygame.draw.line(surface, RED_OBS,
                         (cx + s, cy - s), (cx - s, cy + s), thickness)
        # Petit cercle au centre
        pygame.draw.circle(surface, (255, 120, 120), (cx, cy), 5)


# ─────────────────────────────────────────────
#  Fond & route
# ─────────────────────────────────────────────
class Road:
    DASH_W   = 40
    DASH_H   = 6
    DASH_GAP = 25

    def __init__(self):
        self.offset = 0.0

    def update(self, speed: float):
        self.offset = (self.offset + speed) % (self.DASH_W + self.DASH_GAP)

    def draw(self, surface: pygame.Surface):
        # Fond général
        surface.fill(GRAY_DARK)

        # Zone de route
        road_rect = pygame.Rect(0, ROAD_TOP, WIDTH, ROAD_BOTTOM - ROAD_TOP)
        pygame.draw.rect(surface, GRAY_ROAD, road_rect)

        # Bandes latérales
        pygame.draw.rect(surface, WHITE,
                         (0, ROAD_TOP, WIDTH, 4))
        pygame.draw.rect(surface, WHITE,
                         (0, ROAD_BOTTOM - 4, WIDTH, 4))

        # Lignes pointillées centrales (2 rangées)
        mid_y_positions = [
            ROAD_TOP + (ROAD_BOTTOM - ROAD_TOP) // 3 - 3,
            ROAD_TOP + 2 * (ROAD_BOTTOM - ROAD_TOP) // 3 - 3,
        ]
        x = -self.DASH_W + self.offset
        while x < WIDTH + self.DASH_W:
            for my in mid_y_positions:
                pygame.draw.rect(surface, YELLOW,
                                 (int(x), my, self.DASH_W, self.DASH_H),
                                 border_radius=2)
            x += self.DASH_W + self.DASH_GAP


# ─────────────────────────────────────────────
#  HUD
# ─────────────────────────────────────────────
class HUD:
    def __init__(self):
        self.font_big   = pygame.font.SysFont("Arial", 26, bold=True)
        self.font_med   = pygame.font.SysFont("Arial", 20, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 16)

    def draw(self, surface: pygame.Surface,
             score: int, distance: int,
             gesture: str, elapsed: float,
             level: int):

        # ── Panneau score (haut gauche) ──────────────────────────────
        panel = pygame.Surface((200, 55), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 140))
        surface.blit(panel, (8, 8))

        surface.blit(self.font_big.render(
            f"Score: {score}", True, WHITE_HUD), (14, 12))
        surface.blit(self.font_small.render(
            f"Distance: {distance} m", True, (180, 180, 180)), (14, 42))

        # ── Timer & niveau (haut centre) ─────────────────────────────
        timer_str = f"{int(elapsed // 60):02d}:{int(elapsed % 60):02d}"
        t_surf    = self.font_big.render(timer_str, True, WHITE_HUD)
        surface.blit(t_surf, (WIDTH // 2 - t_surf.get_width() // 2, 12))

        lvl_surf = self.font_small.render(f"Niveau {level}", True, ORANGE)
        surface.blit(lvl_surf, (WIDTH // 2 - lvl_surf.get_width() // 2, 42))

        # ── Panneau geste (haut droite) ──────────────────────────────
        g_color = RED_HUD if gesture == "CLOSED" else \
                  GREEN_HUD if gesture in ("ONE FINGER", "FIVE FINGERS") else \
                  (120, 120, 120)

        panel2 = pygame.Surface((190, 55), pygame.SRCALPHA)
        panel2.fill((0, 0, 0, 140))
        surface.blit(panel2, (WIDTH - 198, 8))
        pygame.draw.rect(surface, g_color,
                         (WIDTH - 198, 8, 190, 55), border_radius=8)

        g_surf = self.font_med.render(gesture, True, (20, 20, 20))
        gx = WIDTH - 198 + (190 - g_surf.get_width()) // 2
        surface.blit(g_surf, (gx, 14))

        action = {
            "ONE FINGER":   "MOVING UP",
            "FIVE FINGERS": "MOVE FORWARD",
            "CLOSED":       "MOVING DOWN",
            "NO HAND":      "STOP",
        }.get(gesture, "")
        a_surf = self.font_small.render(action, True, (40, 40, 40))
        ax = WIDTH - 198 + (190 - a_surf.get_width()) // 2
        surface.blit(a_surf, (ax, 38))

        # ── Légende bas d'écran ───────────────────────────────────────
        controls = [
            ("1 FINGER", "Move UP"),
            ("5 FINGERS", "Move Forward"),
            ("CLOSED FIST", "Move DOWN"),
            ("NO HAND", "Stop"),
        ]
        legend_y = HEIGHT - 24
        x_cur    = 10
        for key, val in controls:
            k_s = self.font_small.render(f"[ {key} ]", True, YELLOW)
            v_s = self.font_small.render(f" {val}  ", True, (180, 180, 180))
            surface.blit(k_s, (x_cur, legend_y))
            x_cur += k_s.get_width()
            surface.blit(v_s, (x_cur, legend_y))
            x_cur += v_s.get_width()


# ─────────────────────────────────────────────
#  Écran Game Over
# ─────────────────────────────────────────────
def draw_game_over(surface: pygame.Surface,
                   score: int, distance: int, elapsed: float):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    surface.blit(overlay, (0, 0))

    font_title = pygame.font.SysFont("Arial", 60, bold=True)
    font_info  = pygame.font.SysFont("Arial", 28)
    font_hint  = pygame.font.SysFont("Arial", 20)

    t = font_title.render("GAME OVER", True, RED_HUD)
    surface.blit(t, (WIDTH // 2 - t.get_width() // 2, 130))

    lines = [
        f"Score final : {score}",
        f"Distance    : {distance} m",
        f"Temps       : {int(elapsed // 60):02d}:{int(elapsed % 60):02d}",
    ]
    for i, line in enumerate(lines):
        s = font_info.render(line, True, WHITE_HUD)
        surface.blit(s, (WIDTH // 2 - s.get_width() // 2, 230 + i * 40))

    hint = font_hint.render("Appuyez sur R pour rejouer  |  Q pour quitter",
                             True, (160, 160, 160))
    surface.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 380))

    pygame.display.flip()

    # Attente d'une touche
    waiting = True
    while waiting:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_r:
                    return True      # rejouer
                if e.key == pygame.K_q:
                    return False     # quitter
    return False


# ─────────────────────────────────────────────
#  Boucle principale
# ─────────────────────────────────────────────
def run_game(get_gesture_fn):
    """
    Lance le jeu.

    Parameters
    ----------
    get_gesture_fn : callable
        Fonction sans argument qui retourne un str parmi :
        "ONE FINGER", "FIVE FINGERS", "CLOSED", "NO HAND", ...
    """
    pygame.init()
    pygame.display.set_caption("Hand Gesture Bike Game — Advanced Controls")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock  = pygame.time.Clock()

    while True:   # boucle rejouer
        # ── Init session ─────────────────────────────────────────────
        player    = Player()
        road      = Road()
        hud       = HUD()
        obstacles = [Obstacle() for _ in range(5)]
        score     = 0
        start     = time.time()
        level     = 1
        road_speed = 4.0   # vitesse de défilement de la route

        running = True
        while running:
            clock.tick(FPS)
            elapsed = time.time() - start

            # Progression de la difficulté toutes les 15 s
            new_level = int(elapsed // 15) + 1
            if new_level != level:
                level      = new_level
                road_speed = 4.0 + (level - 1) * 0.8
                for obs in obstacles:
                    obs._speed_bonus = (level - 1) * 0.5
                    obs.reset()

            # Lecture du geste (caméra)
            gesture = get_gesture_fn()

            # Événements clavier
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_q:
                        pygame.quit(); sys.exit()

            # Mise à jour
            player.move(gesture)
            road.update(road_speed)
            for obs in obstacles:
                obs.update()

            # Collision
            for obs in obstacles:
                if player.rect.inflate(-6, -6).colliderect(obs.rect.inflate(-6, -6)):
                    running = False

            # Score : temps × 10 + bonus déplacement avant
            score    = int(elapsed * 10)
            distance = int(elapsed * 8 * (1 + (level - 1) * 0.2))

            # ── Rendu ────────────────────────────────────────────────
            road.draw(screen)
            player.draw(screen)
            for obs in obstacles:
                obs.draw(screen)
            hud.draw(screen, score, distance, gesture, elapsed, level)

            pygame.display.flip()

        # ── Game Over ────────────────────────────────────────────────
        if not draw_game_over(screen, score, distance, elapsed):
            break

    pygame.quit()
