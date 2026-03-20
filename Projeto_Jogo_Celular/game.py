import pygame
import random
import math
import sys

# --- Configurações ---
SCREEN_W = 400
SCREEN_H = 700
FPS = 60
TITLE = "Space Defender"

# Cores
BLACK    = (0, 0, 0)
WHITE    = (255, 255, 255)
CYAN     = (0, 220, 255)
RED      = (255, 60, 60)
ORANGE   = (255, 160, 0)
YELLOW   = (255, 230, 0)
GREEN    = (0, 220, 100)
PURPLE   = (180, 0, 255)
DARKBLUE = (5, 5, 30)
GRAY     = (120, 120, 120)
PINK     = (255, 100, 200)

# Estados do jogo
STATE_MENU    = "menu"
STATE_PLAYING = "playing"
STATE_GAMEOVER= "gameover"
STATE_WIN     = "win"


# ─────────────────────────────────────────────
#  Estrelas de fundo
# ─────────────────────────────────────────────
class Star:
    def __init__(self):
        self.reset(random.randint(0, SCREEN_H))

    def reset(self, y=0):
        self.x = random.randint(0, SCREEN_W)
        self.y = y
        self.speed = random.uniform(0.5, 2.5)
        self.size  = random.randint(1, 3)
        brightness = random.randint(150, 255)
        self.color = (brightness, brightness, brightness)

    def update(self):
        self.y += self.speed
        if self.y > SCREEN_H:
            self.reset()

    def draw(self, surf):
        pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), self.size)


# ─────────────────────────────────────────────
#  Partículas de explosão
# ─────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, color):
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(1, 5)
        self.x  = x
        self.y  = y
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life    = random.randint(20, 45)
        self.max_life = self.life
        self.color   = color
        self.size    = random.randint(2, 5)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1          # gravidade leve
        self.life -= 1

    def draw(self, surf):
        alpha = int(255 * self.life / self.max_life)
        color = (*self.color[:3], alpha)
        s = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, color, (self.size, self.size), self.size)
        surf.blit(s, (int(self.x) - self.size, int(self.y) - self.size))


# ─────────────────────────────────────────────
#  Bala do jogador
# ─────────────────────────────────────────────
class Bullet:
    WIDTH  = 5
    HEIGHT = 16
    SPEED  = 10

    def __init__(self, x, y):
        self.rect = pygame.Rect(x - self.WIDTH // 2, y - self.HEIGHT, self.WIDTH, self.HEIGHT)
        self.alive = True

    def update(self):
        self.rect.y -= self.SPEED
        if self.rect.bottom < 0:
            self.alive = False

    def draw(self, surf):
        # Corpo da bala
        pygame.draw.rect(surf, CYAN, self.rect, border_radius=3)
        # Brilho
        glow = pygame.Surface((self.WIDTH + 6, self.HEIGHT + 6), pygame.SRCALPHA)
        pygame.draw.rect(glow, (0, 220, 255, 60), glow.get_rect(), border_radius=4)
        surf.blit(glow, (self.rect.x - 3, self.rect.y - 3))


# ─────────────────────────────────────────────
#  Bala inimiga
# ─────────────────────────────────────────────
class EnemyBullet:
    WIDTH  = 6
    HEIGHT = 14

    def __init__(self, x, y, speed=4):
        self.rect  = pygame.Rect(x - self.WIDTH // 2, y, self.WIDTH, self.HEIGHT)
        self.speed = speed
        self.alive = True

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_H:
            self.alive = False

    def draw(self, surf):
        pygame.draw.rect(surf, RED, self.rect, border_radius=3)
        glow = pygame.Surface((self.WIDTH + 6, self.HEIGHT + 6), pygame.SRCALPHA)
        pygame.draw.rect(glow, (255, 60, 60, 60), glow.get_rect(), border_radius=4)
        surf.blit(glow, (self.rect.x - 3, self.rect.y - 3))


# ─────────────────────────────────────────────
#  Nave do jogador
# ─────────────────────────────────────────────
class Player:
    WIDTH  = 44
    HEIGHT = 50
    SPEED  = 5

    def __init__(self):
        self.rect = pygame.Rect(
            SCREEN_W // 2 - self.WIDTH // 2,
            SCREEN_H - self.HEIGHT - 20,
            self.WIDTH, self.HEIGHT
        )
        self.lives         = 3
        self.score         = 0
        self.shoot_cooldown = 0
        self.invincible    = 0
        self.bullets: list[Bullet] = []

    # Desenha a nave com formas geométricas
    def draw(self, surf):
        if self.invincible > 0 and (self.invincible // 5) % 2 == 0:
            return  # pisca

        x, y = self.rect.centerx, self.rect.y
        w, h = self.WIDTH, self.HEIGHT

        # Motor (fundo)
        pygame.draw.ellipse(surf, (0, 100, 200),
                            (x - 10, y + h - 14, 20, 14))
        # Corpo principal
        body = [
            (x,          y),
            (x + w // 2, y + h - 10),
            (x,          y + h - 20),
            (x - w // 2, y + h - 10),
        ]
        pygame.draw.polygon(surf, CYAN, body)
        # Cockpit
        pygame.draw.ellipse(surf, WHITE, (x - 8, y + 10, 16, 18))
        pygame.draw.ellipse(surf, (0, 180, 255), (x - 6, y + 12, 12, 14))
        # Asas
        left_wing  = [(x - w // 2, y + h - 10), (x - w // 2 - 12, y + h),     (x - 8, y + h - 18)]
        right_wing = [(x + w // 2, y + h - 10), (x + w // 2 + 12, y + h),     (x + 8, y + h - 18)]
        pygame.draw.polygon(surf, (0, 150, 220), left_wing)
        pygame.draw.polygon(surf, (0, 150, 220), right_wing)
        # Propulsores
        if random.random() < 0.5:
            fire_h = random.randint(8, 18)
            pygame.draw.polygon(surf, ORANGE, [
                (x - 5, y + h - 8), (x + 5, y + h - 8), (x, y + h + fire_h)
            ])
            pygame.draw.polygon(surf, YELLOW, [
                (x - 3, y + h - 8), (x + 3, y + h - 8), (x, y + h + fire_h - 6)
            ])

        for b in self.bullets:
            b.draw(surf)

    def update(self, keys):
        if keys[pygame.K_LEFT]  and self.rect.left  > 0:
            self.rect.x -= self.SPEED
        if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_W:
            self.rect.x += self.SPEED

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        if self.invincible > 0:
            self.invincible -= 1

        for b in self.bullets:
            b.update()
        self.bullets = [b for b in self.bullets if b.alive]

    def shoot(self):
        if self.shoot_cooldown == 0:
            self.bullets.append(Bullet(self.rect.centerx, self.rect.top))
            self.shoot_cooldown = 12

    def hit(self):
        if self.invincible == 0:
            self.lives -= 1
            self.invincible = 120

    # Suporte a toque: retorna True se o ponto está dentro da nave
    def touch_in(self, pos):
        return self.rect.collidepoint(pos)


# ─────────────────────────────────────────────
#  Inimigo
# ─────────────────────────────────────────────
class Enemy:
    TYPES = {
        "basic":  {"hp": 1, "score": 10,  "color": RED,    "w": 36, "h": 30, "shoot_chance": 0.003},
        "medium": {"hp": 2, "score": 25,  "color": ORANGE, "w": 40, "h": 34, "shoot_chance": 0.005},
        "heavy":  {"hp": 4, "score": 50,  "color": PURPLE, "w": 46, "h": 40, "shoot_chance": 0.007},
        "boss":   {"hp": 20,"score": 200, "color": PINK,   "w": 70, "h": 60, "shoot_chance": 0.02},
    }

    def __init__(self, x, y, kind="basic"):
        cfg = self.TYPES[kind]
        self.kind  = kind
        self.hp    = cfg["hp"]
        self.max_hp= cfg["hp"]
        self.score = cfg["score"]
        self.color = cfg["color"]
        self.w     = cfg["w"]
        self.h     = cfg["h"]
        self.shoot_chance = cfg["shoot_chance"]
        self.rect  = pygame.Rect(x - self.w // 2, y, self.w, self.h)
        self.alive = True
        self.flash = 0

    def draw(self, surf):
        x, y = self.rect.centerx, self.rect.y
        w, h = self.w, self.h
        color = WHITE if self.flash > 0 else self.color

        if self.kind == "boss":
            # Corpo do boss
            pygame.draw.ellipse(surf, color, self.rect)
            pygame.draw.ellipse(surf, BLACK, self.rect.inflate(-10, -10), 3)
            # Olhos
            pygame.draw.circle(surf, RED,   (x - 15, y + h // 3), 8)
            pygame.draw.circle(surf, RED,   (x + 15, y + h // 3), 8)
            pygame.draw.circle(surf, YELLOW,(x - 15, y + h // 3), 4)
            pygame.draw.circle(surf, YELLOW,(x + 15, y + h // 3), 4)
            # Barra de vida do boss
            bar_w = self.w + 10
            bar_x = x - bar_w // 2
            bar_y = y - 12
            pygame.draw.rect(surf, GRAY,  (bar_x, bar_y, bar_w, 6), border_radius=3)
            hp_w = int(bar_w * self.hp / self.max_hp)
            pygame.draw.rect(surf, GREEN, (bar_x, bar_y, hp_w, 6), border_radius=3)
        else:
            # Nave inimiga simples
            body = [
                (x,          y + h),
                (x - w // 2, y + 8),
                (x,          y),
                (x + w // 2, y + 8),
            ]
            pygame.draw.polygon(surf, color, body)
            # Detalhe central
            pygame.draw.circle(surf, BLACK, (x, y + h // 2), 6)
            pygame.draw.circle(surf, YELLOW,(x, y + h // 2), 4)

        if self.flash > 0:
            self.flash -= 1

    def hit(self):
        self.hp -= 1
        self.flash = 4
        if self.hp <= 0:
            self.alive = False
            return True
        return False

    def try_shoot(self, bullet_list):
        if random.random() < self.shoot_chance:
            speed = 5 if self.kind == "boss" else 4
            bullet_list.append(EnemyBullet(self.rect.centerx, self.rect.bottom, speed))


# ─────────────────────────────────────────────
#  Wave / nível
# ─────────────────────────────────────────────
def create_wave(level: int) -> list[Enemy]:
    enemies = []
    cols = 5
    rows = 2 + min(level - 1, 3)

    # Inimigos normais em grade
    for row in range(rows):
        kind = "basic"
        if row == rows - 1 and level >= 2:
            kind = "medium"
        if row == rows - 1 and level >= 4:
            kind = "heavy"
        for col in range(cols):
            ex = 60 + col * 65
            ey = 60 + row * 55
            enemies.append(Enemy(ex, ey, kind))

    # Boss a cada 3 níveis
    if level % 3 == 0:
        enemies.append(Enemy(SCREEN_W // 2, 30, "boss"))

    return enemies


# ─────────────────────────────────────────────
#  Jogo principal
# ─────────────────────────────────────────────
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption(TITLE)
        self.clock  = pygame.time.Clock()

        self.font_big  = pygame.font.SysFont("arial", 48, bold=True)
        self.font_med  = pygame.font.SysFont("arial", 28, bold=True)
        self.font_small= pygame.font.SysFont("arial", 20)

        self.stars = [Star() for _ in range(120)]
        self.reset()

    def reset(self):
        self.state     = STATE_MENU
        self.player    = Player()
        self.level     = 1
        self.enemies: list[Enemy]       = []
        self.enemy_bullets: list[EnemyBullet] = []
        self.particles: list[Particle]  = []
        self.enemy_dir  = 1
        self.enemy_speed= 1.0
        self.enemy_timer= 0

        # touch drag
        self.touch_start_x = None
        self.touch_player_x= None

    def start_level(self):
        self.enemies      = create_wave(self.level)
        self.enemy_bullets= []
        self.enemy_dir    = 1
        self.enemy_speed  = 1.0 + (self.level - 1) * 0.3

    # ── Renderização de texto com sombra ──
    def draw_text(self, text, font, color, cx, cy, shadow=True):
        if shadow:
            s = font.render(text, True, BLACK)
            self.screen.blit(s, s.get_rect(center=(cx + 2, cy + 2)))
        surf = font.render(text, True, color)
        self.screen.blit(surf, surf.get_rect(center=(cx, cy)))

    # ── Fundo estrelado ──
    def draw_background(self):
        self.screen.fill(DARKBLUE)
        for star in self.stars:
            star.update()
            star.draw(self.screen)

    # ── HUD ──
    def draw_hud(self):
        # Pontuação
        self.draw_text(f"Score: {self.player.score}", self.font_small, WHITE, 70, 16, shadow=False)
        # Nível
        self.draw_text(f"Level {self.level}", self.font_small, YELLOW, SCREEN_W // 2, 16, shadow=False)
        # Vidas (corações)
        for i in range(self.player.lives):
            hx = SCREEN_W - 20 - i * 26
            hy = 16
            pygame.draw.polygon(self.screen, RED, [
                (hx, hy + 4), (hx - 6, hy - 2), (hx - 10, hy + 2),
                (hx - 6, hy + 8), (hx, hy + 14),
                (hx + 6, hy + 8), (hx + 10, hy + 2),
                (hx + 6, hy - 2),
            ])
        # Linha divisória
        pygame.draw.line(self.screen, GRAY, (0, 26), (SCREEN_W, 26), 1)

    # ── Menu ──
    def draw_menu(self):
        self.draw_background()
        self.draw_text(TITLE, self.font_big, CYAN, SCREEN_W // 2, SCREEN_H // 4)
        self.draw_text("Defenda a galáxia!", self.font_small, WHITE,
                       SCREEN_W // 2, SCREEN_H // 4 + 60)

        # Botão Jogar
        btn = pygame.Rect(SCREEN_W // 2 - 90, SCREEN_H // 2 - 25, 180, 50)
        pygame.draw.rect(self.screen, GREEN, btn, border_radius=12)
        pygame.draw.rect(self.screen, WHITE, btn, 2, border_radius=12)
        self.draw_text("JOGAR", self.font_med, BLACK, SCREEN_W // 2, SCREEN_H // 2)

        # Controles
        self.draw_text("← → : mover   Espaço: atirar", self.font_small, GRAY,
                       SCREEN_W // 2, SCREEN_H // 2 + 80)
        self.draw_text("Toque e arraste para mover", self.font_small, GRAY,
                       SCREEN_W // 2, SCREEN_H // 2 + 105)
        self.draw_text("Toque 2x para atirar", self.font_small, GRAY,
                       SCREEN_W // 2, SCREEN_H // 2 + 130)

    # ── Game Over ──
    def draw_gameover(self):
        self.draw_background()
        self.draw_text("GAME OVER", self.font_big, RED, SCREEN_W // 2, SCREEN_H // 3)
        self.draw_text(f"Pontuação: {self.player.score}", self.font_med, WHITE,
                       SCREEN_W // 2, SCREEN_H // 3 + 70)

        btn = pygame.Rect(SCREEN_W // 2 - 90, SCREEN_H // 2 + 30, 180, 50)
        pygame.draw.rect(self.screen, ORANGE, btn, border_radius=12)
        pygame.draw.rect(self.screen, WHITE, btn, 2, border_radius=12)
        self.draw_text("REINICIAR", self.font_med, BLACK, SCREEN_W // 2, SCREEN_H // 2 + 55)

    # ── Vitória ──
    def draw_win(self):
        self.draw_background()
        self.draw_text("VOCÊ VENCEU!", self.font_big, YELLOW, SCREEN_W // 2, SCREEN_H // 3)
        self.draw_text(f"Pontuação: {self.player.score}", self.font_med, WHITE,
                       SCREEN_W // 2, SCREEN_H // 3 + 70)

        btn = pygame.Rect(SCREEN_W // 2 - 90, SCREEN_H // 2 + 30, 180, 50)
        pygame.draw.rect(self.screen, GREEN, btn, border_radius=12)
        pygame.draw.rect(self.screen, WHITE, btn, 2, border_radius=12)
        self.draw_text("JOGAR NOVAMENTE", self.font_small, BLACK, SCREEN_W // 2, SCREEN_H // 2 + 55)

    # ── Lógica do jogo ──
    def update_game(self, keys):
        self.player.update(keys)
        if keys[pygame.K_SPACE]:
            self.player.shoot()

        # Mover inimigos
        self.enemy_timer += 1
        move_step = max(1, int(self.enemy_speed))
        if self.enemy_timer >= max(5, 30 - self.level * 2):
            self.enemy_timer = 0
            hit_wall = False
            for e in self.enemies:
                e.rect.x += move_step * self.enemy_dir
                if e.rect.right >= SCREEN_W or e.rect.left <= 0:
                    hit_wall = True
            if hit_wall:
                self.enemy_dir *= -1
                for e in self.enemies:
                    e.rect.y += 15

        # Tiro inimigo + draw inimigo
        for e in self.enemies:
            e.try_shoot(self.enemy_bullets)

        # Balas inimigas
        for eb in self.enemy_bullets:
            eb.update()
            if eb.rect.colliderect(self.player.rect) and self.player.invincible == 0:
                self.player.hit()
                self.spawn_particles(self.player.rect.centerx, self.player.rect.centery, CYAN, 15)
                eb.alive = False
        self.enemy_bullets = [eb for eb in self.enemy_bullets if eb.alive]

        # Balas do jogador vs inimigos
        for b in self.player.bullets:
            for e in self.enemies:
                if b.rect.colliderect(e.rect):
                    b.alive = False
                    if e.hit():
                        self.player.score += e.score
                        self.spawn_particles(e.rect.centerx, e.rect.centery, e.color, 25)
                    break
        self.player.bullets = [b for b in self.player.bullets if b.alive]
        self.enemies = [e for e in self.enemies if e.alive]

        # Inimigo chegou embaixo
        for e in self.enemies:
            if e.rect.bottom >= SCREEN_H - 40:
                self.player.lives = 0

        # Partículas
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]

        # Sem vidas → game over
        if self.player.lives <= 0:
            self.state = STATE_GAMEOVER
            return

        # Todos inimigos derrotados → próximo nível
        if not self.enemies:
            self.level += 1
            if self.level > 6:
                self.state = STATE_WIN
            else:
                self.start_level()

    def spawn_particles(self, x, y, color, n=20):
        for _ in range(n):
            self.particles.append(Particle(x, y, color))

    # ── Render do jogo ──
    def draw_game(self):
        self.draw_background()
        self.draw_hud()

        for e in self.enemies:
            e.draw(self.screen)
        for eb in self.enemy_bullets:
            eb.draw(self.screen)
        for p in self.particles:
            p.draw(self.screen)
        self.player.draw(self.screen)

        # Mensagem de nível
        if not self.enemies:
            self.draw_text(f"Nível {self.level}!", self.font_med, YELLOW,
                           SCREEN_W // 2, SCREEN_H // 2)

    # ── Loop principal ──
    def run(self):
        double_tap_timer = 0
        last_tap_time    = 0

        while True:
            dt = self.clock.tick(FPS)
            keys = pygame.key.get_pressed()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                # ─ Teclado ─
                if event.type == pygame.KEYDOWN:
                    if self.state == STATE_MENU:
                        if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                            self.state = STATE_PLAYING
                            self.start_level()
                    elif self.state in (STATE_GAMEOVER, STATE_WIN):
                        if event.key in (pygame.K_RETURN, pygame.K_r):
                            self.reset()
                            self.state = STATE_PLAYING
                            self.start_level()

                # ─ Mouse / Toque ─
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = event.pos

                    if self.state == STATE_MENU:
                        btn = pygame.Rect(SCREEN_W // 2 - 90, SCREEN_H // 2 - 25, 180, 50)
                        if btn.collidepoint(mx, my):
                            self.state = STATE_PLAYING
                            self.start_level()

                    elif self.state in (STATE_GAMEOVER, STATE_WIN):
                        btn = pygame.Rect(SCREEN_W // 2 - 90, SCREEN_H // 2 + 30, 180, 50)
                        if btn.collidepoint(mx, my):
                            self.reset()
                            self.state = STATE_PLAYING
                            self.start_level()

                    elif self.state == STATE_PLAYING:
                        self.touch_start_x = mx
                        self.touch_player_x = self.player.rect.centerx
                        # Toque duplo → atirar
                        now = pygame.time.get_ticks()
                        if now - last_tap_time < 300:
                            self.player.shoot()
                        last_tap_time = now

                if event.type == pygame.MOUSEMOTION and self.state == STATE_PLAYING:
                    if self.touch_start_x is not None:
                        dx = event.pos[0] - self.touch_start_x
                        new_cx = self.touch_player_x + dx
                        hw = self.player.WIDTH // 2
                        new_cx = max(hw, min(SCREEN_W - hw, new_cx))
                        self.player.rect.centerx = new_cx

                if event.type == pygame.MOUSEBUTTONUP:
                    self.touch_start_x = None

            # ─ Update & Draw ─
            if self.state == STATE_MENU:
                self.draw_menu()
            elif self.state == STATE_PLAYING:
                self.update_game(keys)
                self.draw_game()
            elif self.state == STATE_GAMEOVER:
                self.draw_gameover()
            elif self.state == STATE_WIN:
                self.draw_win()

            pygame.display.flip()


if __name__ == "__main__":
    Game().run()
