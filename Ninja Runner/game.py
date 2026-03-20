import pygame
import sys
import random

pygame.init()
pygame.mixer.init()

# Screen
WIDTH, HEIGHT = 800, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ninja Mario World")

clock = pygame.time.Clock()

# Load Images
player_img = pygame.transform.scale(pygame.image.load("hero.png"), (40, 50))
bg_img = pygame.transform.scale(pygame.image.load("background.jpg"), (800, 400))

# Enemy Images
enemy_imgs = [
    pygame.transform.scale(pygame.image.load("monster1.png"), (40, 40)),
    pygame.transform.scale(pygame.image.load("monster2.png"), (40, 40)),
    pygame.transform.scale(pygame.image.load("monster3.png"), (40, 40)),
]

# Sounds
jump_sound = pygame.mixer.Sound("jump.wav")
death_sound = pygame.mixer.Sound("death.wav")
coin_sound = pygame.mixer.Sound("coin.wav")

# 🎵 BACKGROUND MUSIC
pygame.mixer.music.load("bg_music.mp3")
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)  # loop forever

# Fonts
font_big = pygame.font.SysFont("Arial", 40)
font_small = pygame.font.SysFont("Arial", 24)

# Game States
MENU, PLAYING, GAME_OVER = 0, 1, 2
game_state = MENU

# Player
player = pygame.Rect(100, 200, 40, 50)
velocity_y = 0
gravity = 0.5
jump_power = -10
speed = 5
on_ground = False

# Score
score = 0

# Start Button
start_button = pygame.Rect(300, 200, 200, 50)

# Background scroll
bg_scroll = 0

# =========================
# PIXEL COIN
# =========================
def create_pixel_coin(size=20):
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.circle(surface, (255, 215, 0), (size//2, size//2), size//2)
    pygame.draw.circle(surface, (255, 255, 120), (size//2 - 2, size//2 - 2), size//3)

    for _ in range(5):
        x = random.randint(4, size-6)
        y = random.randint(4, size-6)
        pygame.draw.rect(surface, (255, 255, 180), (x, y, 2, 2))

    return surface

# =========================
# PIXEL GROUND
# =========================
def create_pixel_block():
    surface = pygame.Surface((40, 40))
    surface.fill((120, 72, 0))

    for _ in range(20):
        pygame.draw.rect(surface, (100,60,0),
            (random.randint(0,36), random.randint(10,36), 4,4))

    for x in range(0, 40, 4):
        pygame.draw.rect(surface, (34,177,76), (x,0,4,10))

    return surface

ground_blocks = []
for x in range(0, WIDTH, 40):
    ground_blocks.append({
        "rect": pygame.Rect(x, HEIGHT-40, 40, 40),
        "img": create_pixel_block()
    })

# World
enemies = []
coins = []

spawn_timer = 0

# Spawn enemy
def spawn_enemy():
    enemies.append({
        "rect": pygame.Rect(WIDTH + random.randint(200,500), 310, 40, 40),
        "img": random.choice(enemy_imgs)
    })

# Spawn coin
def spawn_coin():
    coins.append({
        "rect": pygame.Rect(WIDTH + random.randint(100,400), random.randint(150,300), 20, 20),
        "img": create_pixel_coin()
    })

# Reset
def reset_game():
    global score, velocity_y
    player.x, player.y = 100, 200
    velocity_y = 0
    score = 0
    enemies.clear()
    coins.clear()

# Collision
def check_collision():
    global velocity_y, on_ground
    on_ground = False

    for g in ground_blocks:
        if player.colliderect(g["rect"]) and velocity_y > 0:
            player.bottom = g["rect"].top
            velocity_y = 0
            on_ground = True

# Enemy collision
def check_enemy_collision():
    global game_state
    for e in enemies:
        if player.colliderect(e["rect"]):
            death_sound.play()
            pygame.mixer.music.stop()  # stop music on death
            pygame.time.delay(300)
            game_state = GAME_OVER

# Coin collision
def check_coin_collision():
    global score
    for c in coins[:]:
        if player.colliderect(c["rect"]):
            coins.remove(c)
            score += 1
            coin_sound.play()

# =========================
# DRAW SCREENS
# =========================
def draw_menu():
    screen.blit(bg_img, (0,0))
    title = font_big.render("Ninja Mario", True, (255,255,255))
    screen.blit(title, (250,120))

    pygame.draw.rect(screen, (0,200,0), start_button)
    text = font_small.render("START GAME", True, (0,0,0))
    screen.blit(text, (start_button.x+30, start_button.y+10))

def draw_game():
    global bg_scroll

    bg_scroll -= 2
    if bg_scroll <= -WIDTH:
        bg_scroll = 0

    screen.blit(bg_img, (bg_scroll,0))
    screen.blit(bg_img, (bg_scroll+WIDTH,0))

    for g in ground_blocks:
        screen.blit(g["img"], (g["rect"].x, g["rect"].y))

    for c in coins:
        screen.blit(c["img"], (c["rect"].x, c["rect"].y))

    for e in enemies:
        screen.blit(e["img"], (e["rect"].x, e["rect"].y))

    screen.blit(player_img, (player.x, player.y))

    score_text = font_small.render(f"Coins: {score}", True, (255,255,255))
    screen.blit(score_text, (10,10))

def draw_game_over():
    screen.blit(bg_img, (0,0))

    over = font_big.render("GAME OVER", True, (255,0,0))
    coins_text = font_small.render(f"Coins Collected: {score}", True, (255,255,255))
    msg = font_small.render("🔥 Great Gameplay! Try Again!", True, (255,255,0))
    retry = font_small.render("Click to Restart", True, (255,255,255))

    screen.blit(over, (280,100))
    screen.blit(coins_text, (260,160))
    screen.blit(msg, (220,200))
    screen.blit(retry, (260,240))

# =========================
# GAME LOOP
# =========================
while True:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN:
            if game_state == MENU:
                if start_button.collidepoint(event.pos):
                    game_state = PLAYING
                    reset_game()
                    pygame.mixer.music.play(-1)  # restart music

            elif game_state == GAME_OVER:
                game_state = PLAYING
                reset_game()
                pygame.mixer.music.play(-1)

    if game_state == PLAYING:
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]:
            player.x -= speed
        if keys[pygame.K_RIGHT]:
            player.x += speed
        if keys[pygame.K_SPACE] and on_ground:
            velocity_y = jump_power
            jump_sound.play()

        velocity_y += gravity
        player.y += velocity_y

        check_collision()

        spawn_timer += 1
        if spawn_timer % 100 == 0:
            spawn_enemy()
        if spawn_timer % 80 == 0:
            spawn_coin()

        for e in enemies:
            e["rect"].x -= 5
        for c in coins:
            c["rect"].x -= 4

        check_enemy_collision()
        check_coin_collision()

        draw_game()

    elif game_state == MENU:
        draw_menu()

    elif game_state == GAME_OVER:
        draw_game_over()

    pygame.display.update()