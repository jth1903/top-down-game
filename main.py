import pygame
import sys

# --- Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
TITLE = "Top Down Game"
TILE_SIZE = 40

# --- Colors ---
BLACK  = (0,   0,   0)
BLUE   = (0,   102, 255)
GRAY   = (60,  60,  60)
BROWN  = (101, 67,  33)
RED    = (220, 50,  50)
YELLOW = (255, 230, 0)
WHITE  = (255, 255, 255)
GREEN  = (0,   200, 80)
DARK   = (20,  20,  20)
ORANGE = (255, 140, 0)

# --- Settings ---
PLAYER_SPEED  = 300
ENEMY_SPEED   = 120
BULLET_SPEED  = 500

# --- Game States ---
STATE_PLAYING   = "playing"
STATE_GAME_OVER = "game_over"
STATE_WIN       = "win"

# --- Map ---
TILE_MAP = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 1],
    [1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1],
    [1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1],
    [1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1],
    [1, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
]


class Tilemap:
    def __init__(self, tile_map, tile_size):
        self.tile_map = tile_map
        self.tile_size = tile_size

    def draw(self, screen):
        for row_index, row in enumerate(self.tile_map):
            for col_index, tile in enumerate(row):
                x = col_index * self.tile_size
                y = row_index * self.tile_size
                color = BROWN if tile == 1 else GRAY
                pygame.draw.rect(screen, color, (x, y, self.tile_size, self.tile_size))
                pygame.draw.rect(screen, BLACK, (x, y, self.tile_size, self.tile_size), 1)

    def get_wall_rects(self):
        rects = []
        for row_index, row in enumerate(self.tile_map):
            for col_index, tile in enumerate(row):
                if tile == 1:
                    x = col_index * self.tile_size
                    y = row_index * self.tile_size
                    rects.append(pygame.Rect(x, y, self.tile_size, self.tile_size))
        return rects


class Player:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.width = 40
        self.height = 40
        self.speed = PLAYER_SPEED
        self.alive = True
        self.facing = (1, 0)
        self.shoot_cooldown = 0

        # Health
        self.max_health = 3
        self.health = 3
        self.invincible = False
        self.invincible_timer = 0
        self.invincible_duration = 1.5  # seconds of invincibility after a hit
        self.flash_timer = 0            # controls the visual flicker

    def take_damage(self):
        if self.invincible:
            return
        self.health -= 1
        self.invincible = True
        self.invincible_timer = self.invincible_duration
        if self.health <= 0:
            self.alive = False

    def update(self, dt):
        if self.invincible:
            self.invincible_timer -= dt
            self.flash_timer += dt
            if self.invincible_timer <= 0:
                self.invincible = False
                self.flash_timer = 0

    def handle_input(self, dt, wall_rects, bullets):
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0

        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy = -1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy = 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx = -1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx = 1

        if dx != 0 or dy != 0:
            self.facing = (dx, dy)

        self.x += dx * self.speed * dt
        for wall in wall_rects:
            if self.get_rect().colliderect(wall):
                if dx > 0:
                    self.x = wall.left - self.width
                elif dx < 0:
                    self.x = wall.right

        self.y += dy * self.speed * dt
        for wall in wall_rects:
            if self.get_rect().colliderect(wall):
                if dy > 0:
                    self.y = wall.top - self.height
                elif dy < 0:
                    self.y = wall.bottom

        self.shoot_cooldown -= dt
        if keys[pygame.K_SPACE] and self.shoot_cooldown <= 0:
            self.shoot(bullets)
            self.shoot_cooldown = 0.3

    def shoot(self, bullets):
        cx = self.x + self.width  // 2
        cy = self.y + self.height // 2
        bullets.append(Bullet(cx, cy, self.facing))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def draw(self, screen):
        # Flicker while invincible — hide every other 0.1s interval
        if self.invincible and int(self.flash_timer * 10) % 2 == 0:
            return
        pygame.draw.rect(screen, BLUE, self.get_rect())
        cx = int(self.x + self.width  // 2 + self.facing[0] * 14)
        cy = int(self.y + self.height // 2 + self.facing[1] * 14)
        pygame.draw.circle(screen, WHITE, (cx, cy), 5)


class Enemy:

    # AI states
    STATE_PATROL = "patrol"
    STATE_CHASE = "chase"


    def __init__(self, x, y, patrol_axis, patrol_min, patrol_max, wall_rects):
        self.x = float(x)
        self.y = float(y)
        self.width = 40
        self.height = 40
        self.speed = ENEMY_SPEED
        self.patrol_axis = patrol_axis
        self.patrol_min  = patrol_min
        self.patrol_max  = patrol_max
        self.direction   = 1
        self.alive       = True
        self.wall_rects  = wall_rects # store a reference

        # AI
        self.state = Enemy.STATE_PATROL
        self.detect_radius = 180
        self.chase_speed = ENEMY_SPEED * 1.6

    def get_distance_to(self, player):
        dx = (player.x + player.width // 2) - (self.x + self.width // 2)
        dy = (player.y + player.height // 2) - (self.y + self.height // 2)
        return (dx ** 2 + dy ** 2) ** 0.5, dx, dy
    
    def update(self, dt, player):
        distance, dx, dy = self.get_distance_to(player)

        # Switch states based on distance
        if distance < self.detect_radius:
            self.state = Enemy.STATE_CHASE
        else:
            self.state = Enemy.STATE_PATROL
        if self.state == Enemy.STATE_CHASE:
            self._chase(dt, dx, dy, distance)
        else:
            self._patrol(dt)

    def _patrol(self, dt):
        if self.patrol_axis == "x":
            self.x += self.speed * self.direction * dt
            if self.x >= self.patrol_max:
                self.x = self.patrol_max
                self.direction = -1
            elif self.x <= self.patrol_min:
                self.x = self.patrol_min
                self.direction = 1
        else:
            self.y += self.speed * self.direction * dt 
            if self.y >= self.patrol_max:
                self.y = self.patrol_max
                self.direction = -1
            elif self.y <= self.patrol_min:
                self.y = self.patrol_min
                self.direction = 1

    def _chase(self, dt, dx, dy, distance):
        if distance == 0:
            return
        
        # Normalize direction
        move_x = (dx / distance) * self.chase_speed * dt
        move_y = (dy / distance) * self.chase_speed * dt

        # --- X axis ---
        self.x += move_x
        for wall in self.wall_rects:
            enemy_rect = self.get_rect()
            if enemy_rect.colliderect(wall):
                if move_x > 0:
                    self.x = wall.top - self.height
                elif move_x < 0:
                    self.x = wall.right
        
        # --- Y axis ---
        self.y += move_y
        for wall in self.wall_rects:
            enemy_rect = self.get_rect()
            if enemy_rect.colliderect(wall):
                if move_y > 0:
                    self.y = wall.top - self.height
                elif move_y < 0:
                    self.y = wall.bottom

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def draw(self, screen):
        color = ORANGE if self.state == Enemy.STATE_CHASE else RED
        pygame.draw.rect(screen, color, self.get_rect())


class Bullet:
    def __init__(self, x, y, direction):
        self.x = float(x)
        self.y = float(y)
        self.width  = 8
        self.height = 8
        self.dx = direction[0]
        self.dy = direction[1]
        self.speed  = BULLET_SPEED
        self.active = True

    def update(self, dt, wall_rects):
        self.x += self.dx * self.speed * dt
        self.y += self.dy * self.speed * dt

        for wall in wall_rects:
            if self.get_rect().colliderect(wall):
                self.active = False
                return

        if (self.x < 0 or self.x > SCREEN_WIDTH or
                self.y < 0 or self.y > SCREEN_HEIGHT):
            self.active = False

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def draw(self, screen):
        pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), 5)


def draw_overlay(screen, title, subtitle, title_color, score=None):
    """Draw a semi-transparent overlay with a title and subtitle."""
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    font_big   = pygame.font.SysFont(None, 90)
    font_small = pygame.font.SysFont(None, 40)
    font_medium = pygame.font.SysFont(None, 52)

    title_surf = font_big.render(title, True, title_color)
    sub_surf   = font_small.render(subtitle, True, WHITE)

    screen.blit(title_surf, title_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40)))
    screen.blit(sub_surf,   sub_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40)))

    if score is not None:
        score_surf = font_medium.render(f"Score: {score}", True, YELLOW)
        screen.blit(score_surf, score_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))

def draw_hud(screen, player, high_score, score, enemy_count):
    """Draw hearts in the top left corner."""
    heart_size   = 28
    heart_margin = 8
    
    # Hearts
    for i in range(player.max_health):
        x = 16 + i * (heart_size + heart_margin)
        y = 16
        color = RED if i < player.health else DARK
        pygame.draw.polygon(screen, color, [
            (x + heart_size // 2, y + heart_size),   # bottom point
            (x,                   y + heart_size // 3),
            (x,                   y + heart_size // 6),
            (x + heart_size // 4, y),
            (x + heart_size // 2, y + heart_size // 4),
            (x + heart_size * 3 // 4, y),
            (x + heart_size,      y + heart_size // 6),
            (x + heart_size,      y + heart_size // 3),
        ])

    # Show invincibility timer as a small bar under the hearts
    if player.invincible:
        bar_width = int((player.invincible_timer / player.invincible_duration) * 120)
        pygame.draw.rect(screen, GRAY, (16, 52, 120, 8))
        pygame.draw.rect(screen, YELLOW, (16, 52, bar_width, 8))
        
    font = pygame.font.SysFont(None, 36)
    
    # Score
    score_surf = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_surf, (16, 68))
    
    # High score
    hi_surf = font.render(f"Best: {high_score}", True, YELLOW)
    screen.blit(hi_surf, (16, 100))
    
    # enemy count - top right
    enemy_surf = font.render(f"Enimies: {enemy_count}", True, RED)
    screen.blit(enemy_surf, (SCREEN_WIDTH - enemy_surf.get_width() - 16, 16))

def reset_game(wall_rects):
    """Create and return fresh game objects."""
    player  = Player(TILE_SIZE * 9, TILE_SIZE * 7)
    bullets = []
    enemies = [
        Enemy(TILE_SIZE * 2,  TILE_SIZE * 2,  "x", TILE_SIZE * 1,  TILE_SIZE * 6, wall_rects),
        Enemy(TILE_SIZE * 10, TILE_SIZE * 2,  "x", TILE_SIZE * 7,  TILE_SIZE * 17, wall_rects),
        Enemy(TILE_SIZE * 17, TILE_SIZE * 4,  "y", TILE_SIZE * 1,  TILE_SIZE * 14, wall_rects),
        Enemy(TILE_SIZE * 5,  TILE_SIZE * 10, "x", TILE_SIZE * 4,  TILE_SIZE * 15, wall_rects),
    ]
    score = 0
    return player, bullets, enemies, score


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    tilemap    = Tilemap(TILE_MAP, TILE_SIZE)
    wall_rects = tilemap.get_wall_rects()

    player, bullets, enemies, score = reset_game(wall_rects)
    high_score = 0
    state = STATE_PLAYING

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                # R to restart from game over or win screen
                if event.key == pygame.K_r and state != STATE_PLAYING:
                    player, bullets, enemies, score = reset_game(wall_rects)
                    state = STATE_PLAYING

        # UPDATE — only when playing
        if state == STATE_PLAYING:
            player.handle_input(dt, wall_rects, bullets)
            player.update(dt)

            for enemy in enemies:
                enemy.update(dt, player)
                if enemy.get_rect().colliderect(player.get_rect()):
                    player.take_damage()

            for bullet in bullets:
                bullet.update(dt, wall_rects)

            for bullet in bullets:
                if not bullet.active:
                    continue
                for enemy in enemies:
                    if not enemy.alive:
                        continue
                    if bullet.get_rect().colliderect(enemy.get_rect()):
                        bullet.active = False
                        enemy.alive   = False
                        score += 100 # <- score goes up on kill

            bullets = [b for b in bullets if b.active]
            enemies = [e for e in enemies if e.alive]
            
            # Update high score in real time
            if score > high_score:
                high_score = score

            # Check state transitions
            if not player.alive:
                state = STATE_GAME_OVER
            elif len(enemies) == 0:
                state = STATE_WIN

        # DRAW
        screen.fill(BLACK)
        tilemap.draw(screen)
        player.draw(screen)
        for enemy in enemies:
            enemy.draw(screen)
        for bullet in bullets:
            bullet.draw(screen)

        if state == STATE_GAME_OVER:
            draw_overlay(screen, "GAME OVER", "Press R to restart", RED)
        elif state == STATE_WIN:
            draw_overlay(screen, "YOU WIN!", "Press R to play again", GREEN, score=score)
    
        draw_hud(screen, player, score, high_score, len(enemies))
        
        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()