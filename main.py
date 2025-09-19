import pygame
import random
import sys
import os
import time
import math

pygame.init()
pygame.mixer.init()


screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()
pygame.display.set_caption("Sliding Puzzle Game")


WHITE = (250, 250, 250)
BLUE = (100, 149, 237)
GREEN = (0, 255, 0)
RED = (255, 50, 50)
BLACK = (0, 0, 0)


font = pygame.font.Font(None, 60)
small_font = pygame.font.Font(None, 40)
clock = pygame.time.Clock()


BACKGROUND_IMG = "background.png"
MUSIC_LOOP = "puzzle_loop.mp3"
WIN_SOUND = "winning.mp3"
IMAGE_FOLDER = "images"  

background = pygame.image.load(BACKGROUND_IMG)
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

if os.path.exists(MUSIC_LOOP):
    pygame.mixer.music.load(MUSIC_LOOP)
    pygame.mixer.music.play(-1)
win_sound = pygame.mixer.Sound(WIN_SOUND) if os.path.exists(WIN_SOUND) else None

loaded_images = {}


def draw_text(text, x, y, color=WHITE, font_used=font):
    label = font_used.render(text, True, color)
    rect = label.get_rect(center=(x, y))
    screen.blit(label, rect)

def button(text, x, y, w, h, color, action=None):
    mouse = pygame.mouse.get_pos()
    click = pygame.mouse.get_pressed()
    rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(screen, color, rect, border_radius=10)
    draw_text(text, x + w//2, y + h//2, WHITE, small_font)
    if rect.collidepoint(mouse) and click[0] == 1 and action:
        pygame.time.delay(200)
        action()

def create_tiles(size):
    tiles = [i for i in range(1, size*size)] + [0]
    random.shuffle(tiles)
    return tiles

def is_solved(tiles):
    return tiles == list(range(1, len(tiles))) + [0]

def get_empty_index(tiles):
    return tiles.index(0)

def swap(tiles, index1, index2):
    tiles[index1], tiles[index2] = tiles[index2], tiles[index1]

def move_tile(tiles, key, size):
    empty = get_empty_index(tiles)
    row, col = divmod(empty, size)
    if key == pygame.K_UP and row < size-1:
        swap(tiles, empty, empty + size)
    elif key == pygame.K_DOWN and row > 0:
        swap(tiles, empty, empty - size)
    elif key == pygame.K_LEFT and col < size-1:
        swap(tiles, empty, empty + 1)
    elif key == pygame.K_RIGHT and col > 0:
        swap(tiles, empty, empty - 1)

def mouse_click(tiles, pos, tile_size, size, offset_x, offset_y):
    empty = get_empty_index(tiles)
    row, col = divmod(empty, size)
    click_col = (pos[0]-offset_x) // tile_size
    click_row = (pos[1]-offset_y) // tile_size
    index = click_row * size + click_col
    if index == empty - size or index == empty + size or index == empty - 1 or index == empty + 1:
        swap(tiles, empty, index)

def get_image_tile(image, num, size, tile_size):
    if image not in loaded_images:
        img = pygame.image.load(image).convert()
        img = pygame.transform.scale(img, (tile_size*size, tile_size*size))
        loaded_images[image] = img
    img = loaded_images[image]
    row = (num-1) // size
    col = (num-1) % size
    tile = pygame.Surface((tile_size, tile_size))
    tile.blit(img, (0, 0), (col*tile_size, row*tile_size, tile_size, tile_size))
    return tile

def draw_board(tiles, size, tile_size, offset_x, offset_y, image=None, preview_img=None, glow_time=0):
    for i, tile in enumerate(tiles):
        x = offset_x + (i % size) * tile_size
        y = offset_y + (i // size) * tile_size
        if tile != 0:
            if image:
                img_tile = get_image_tile(image, tile, size, tile_size)
                screen.blit(img_tile, (x, y))
            else:
                pygame.draw.rect(screen, BLUE, (x+2, y+2, tile_size-4, tile_size-4), border_radius=8)
                text = font.render(str(tile), True, WHITE)
                screen.blit(text, text.get_rect(center=(x + tile_size//2, y + tile_size//2)))

    
    if preview_img:
        preview_x = WIDTH - 250
        preview_y = HEIGHT//2 - 100
        glow_alpha = int((math.sin(glow_time*4) + 1) * 100)
        glow_surface = pygame.Surface((210, 210), pygame.SRCALPHA)
        pygame.draw.rect(glow_surface, (0, 255, 255, glow_alpha), (0, 0, 210, 210), border_radius=12)
        screen.blit(glow_surface, (preview_x-5, preview_y-5))
        pygame.draw.rect(screen, WHITE, (preview_x-3, preview_y-3, 206, 206), border_radius=10)
        screen.blit(preview_img, (preview_x, preview_y))

def auto_solve_step_by_step(tiles, size, offset_x, offset_y, tile_size, image_path, preview_img, glow_time):
     
     
    for i in range(len(tiles)-1):
        tiles[i] = i+1
        tiles[-1] = 0
        screen.blit(background, (0, 0))
        draw_board(tiles, size, tile_size, offset_x, offset_y, image_path, preview_img, glow_time)
        pygame.display.flip()
        pygame.time.delay(150)

def main_game(size, image_path=None):
    tile_size = min(WIDTH, HEIGHT)//(size+2)  
    offset_x = (WIDTH - tile_size*size)//2 - (100 if image_path else 0)
    offset_y = (HEIGHT - tile_size*size)//2
    tiles = create_tiles(size)
    won = False
    timer_start = time.time()
    TIME_LIMIT = 15*60

    preview_img = None
    if image_path:
        raw_img = pygame.image.load(image_path).convert()
        preview_img = pygame.transform.scale(raw_img, (200, 200))

    glow_time = 0

    while True:
        elapsed = time.time() - timer_start
        remaining = max(0, TIME_LIMIT - int(elapsed))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                if not won:
                    move_tile(tiles, event.key, size)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                if 20 <= mx <= 120 and 20 <= my <= 60:  # Back button
                    return
                if WIDTH-140 <= mx <= WIDTH-40 and 20 <= my <= 60:  # Solve button
                    auto_solve_step_by_step(tiles, size, offset_x, offset_y, tile_size, image_path, preview_img, glow_time)
                if WIDTH-140 <= mx <= WIDTH-40 and 80 <= my <= 120:  # Restart button
                    tiles = create_tiles(size)
                    won = False
                    timer_start = time.time()
                if not won and offset_x < mx < offset_x+tile_size*size and offset_y < my < offset_y+tile_size*size:
                    mouse_click(tiles, (mx, my), tile_size, size, offset_x, offset_y)

        screen.blit(background, (0, 0))
        glow_time += 0.05
        draw_board(tiles, size, tile_size, offset_x, offset_y, image_path, preview_img, glow_time)

        pygame.draw.rect(screen, RED, (20, 20, 100, 40), border_radius=10)
        draw_text("Back", 70, 40, WHITE, small_font)
        pygame.draw.rect(screen, BLUE, (WIDTH-140, 20, 100, 40), border_radius=10)
        draw_text("Solve", WIDTH-90, 40, WHITE, small_font)
        pygame.draw.rect(screen, GREEN, (WIDTH-140, 80, 100, 40), border_radius=10)
        draw_text("Restart", WIDTH-90, 100, WHITE, small_font)

        mins = remaining//60
        secs = remaining%60
        draw_text(f"Time: {mins:02}:{secs:02}", WIDTH//2, 40, WHITE, small_font)

        if is_solved(tiles):
            if not won and win_sound:
                win_sound.play()
            won = True
            draw_text("You Win!", WIDTH//2, HEIGHT//2, GREEN)
        elif remaining <= 0 and not won:
            draw_text("You Lose!", WIDTH//2, HEIGHT//2, RED)
            pygame.display.flip()
            pygame.time.delay(5000)
            auto_solve_step_by_step(tiles, size, offset_x, offset_y, tile_size, image_path, preview_img, glow_time)
            won = True

        pygame.display.flip()
        clock.tick(60)

def select_difficulty(image_path):
    while True:
        screen.blit(background, (0, 0))
        draw_text("Choose Difficulty", WIDTH//2, 100)
        button("Easy (3x3)", WIDTH//2-100, 200, 200, 50, BLUE, lambda: main_game(3, image_path))
        button("Medium (4x4)", WIDTH//2-100, 280, 200, 50, BLUE, lambda: main_game(4, image_path))
        button("Hard (5x5)", WIDTH//2-100, 360, 200, 50, BLUE, lambda: main_game(5, image_path))
        button("Back", 20, 20, 100, 40, RED, start_menu)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        pygame.display.flip()
        clock.tick(60)

def select_image():
    if not os.path.exists(IMAGE_FOLDER):
        print(f"Image folder not found: {IMAGE_FOLDER}")
        pygame.quit()
        sys.exit()
    images = [f for f in os.listdir(IMAGE_FOLDER) if f.lower().endswith((".png", ".jpg", ".jpeg"))]
    thumbs = []
    for img in images:
        path = os.path.join(IMAGE_FOLDER, img)
        loaded_img = pygame.image.load(path).convert()
        thumbs.append((pygame.transform.scale(loaded_img, (150, 150)), path))
    while True:
        screen.blit(background, (0, 0))
        draw_text("Choose Image", WIDTH//2, 50)
        positions = []
        for i, (thumb, path) in enumerate(thumbs):
            x = 100 + (i % 5) * 170
            y = 120 + (i // 5) * 170
            screen.blit(thumb, (x, y))
            positions.append((x, y, path))
        button("Back", 20, 20, 100, 40, RED, start_menu)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                for (x, y, path) in positions:
                    if x < mx < x+150 and y < my < y+150:
                        select_difficulty(path)
        pygame.display.flip()
        clock.tick(60)

def start_menu():
    while True:
        screen.blit(background, (0, 0))
        draw_text("Sliding Puzzle", WIDTH//2, 100)
        button("Numbers Puzzle", WIDTH//2-100, 200, 200, 50, BLUE, lambda: select_difficulty(None))
        button("Image Puzzle", WIDTH//2-100, 280, 200, 50, BLUE, select_image)
        button("Exit", WIDTH//2-100, 360, 200, 50, RED, sys.exit)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        pygame.display.flip()
        clock.tick(60)

start_menu()
