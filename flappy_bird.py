import pygame
from sys import exit
import random
import os
from datetime import datetime

pygame.init()
clock = pygame.time.Clock()

# Music
pygame.mixer.music.load("assets/background_music.mp3")  
pygame.mixer.music.set_volume(0.5)  
pygame.mixer.music.play(-1) 

# Window
win_height = 720
win_width = 551
window = pygame.display.set_mode((win_width, win_height))
pygame.display.set_caption("Flappy Bird")

# Sounds
flap_sound = pygame.mixer.Sound("assets/flap.wav")
hit_sound = pygame.mixer.Sound("assets/hit.wav")
point_sound = pygame.mixer.Sound("assets/point.wav")

# Images
bird_images = [
    pygame.image.load("assets/bird_down.png"),
    pygame.image.load("assets/bird_mid.png"),
    pygame.image.load("assets/bird_up.png")
]
ground_image = pygame.image.load("assets/ground.png")
top_pipe_image = pygame.image.load("assets/pipe_top.png")
bottom_pipe_image = pygame.image.load("assets/pipe_bottom.png")
game_over_image = pygame.image.load("assets/game_over.png")
start_image = pygame.image.load("assets/start.png")

# Time-based Background
current_hour = datetime.now().hour
if 6 <= current_hour < 19:
    skyline_image = pygame.image.load("assets/background_morning.png")
else:
    skyline_image = pygame.image.load("assets/background_night.png")
skyline_image = pygame.transform.scale(skyline_image, (win_width, win_height))

# Game Constants
scroll_speed = 1
bird_start_position = (100, 250)
score = 0
high_score = 0
font = pygame.font.SysFont('Segoe', 26)
game_stopped = True

# Load high score
if os.path.exists("highscore.txt"):
    with open("highscore.txt", "r") as f:
        try:
            high_score = int(f.read())
        except:
            high_score = 0


class Bird(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = bird_images[0]
        self.rect = self.image.get_rect()
        self.rect.center = bird_start_position
        self.image_index = 0
        self.vel = 0
        self.flap = False
        self.alive = True

    def update(self, user_input):
        if self.alive:
            self.image_index += 1
            if self.image_index >= 30:
                self.image_index = 0
            self.image = bird_images[self.image_index // 10]

            self.vel += 0.5
            if self.vel > 7:
                self.vel = 7
            if self.rect.y < 500:
                self.rect.y += int(self.vel)
            if self.vel == 0:
                self.flap = False

            self.image = pygame.transform.rotate(self.image, self.vel * -7)

            if user_input[pygame.K_SPACE] and not self.flap and self.rect.y > 0:
                self.flap = True
                self.vel = -7
                flap_sound.play()


class Pipe(pygame.sprite.Sprite):
    def __init__(self, x, y, image, pipe_type):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.x, self.rect.y = x, y
        self.enter, self.exit, self.passed = False, False, False
        self.pipe_type = pipe_type

    def update(self):
        global score
        self.rect.x -= scroll_speed
        if self.rect.x <= -win_width:
            self.kill()

        if self.pipe_type == 'bottom':
            if bird_start_position[0] > self.rect.topleft[0] and not self.passed:
                self.enter = True
            if bird_start_position[0] > self.rect.topright[0] and not self.passed:
                self.exit = True
            if self.enter and self.exit and not self.passed:
                self.passed = True
                score += 1
                point_sound.play()


class Ground(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = ground_image
        self.rect = self.image.get_rect()
        self.rect.x, self.rect.y = x, y

    def update(self):
        self.rect.x -= scroll_speed
        if self.rect.x <= -win_width:
            self.kill()


def quit_game():
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()


def main():
    global score, high_score, game_stopped

    bird = pygame.sprite.GroupSingle(Bird())
    pipes = pygame.sprite.Group()
    ground_group = pygame.sprite.Group()
    ground_group.add(Ground(0, 520))

    pipe_timer = 0
    pygame.mixer.music.load("assets/background_music.mp3")
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)
    run = True
    while run:
        quit_game()
        user_input = pygame.key.get_pressed()

        window.blit(skyline_image, (0, 0))

        if len(ground_group) <= 2:
            ground_group.add(Ground(win_width, 520))

        pipes.draw(window)
        ground_group.draw(window)
        bird.draw(window)

        score_text = font.render('Score: ' + str(score), True, (255, 255, 255))
        high_score_text = font.render('High Score: ' + str(high_score), True, (255, 215, 0))
        window.blit(score_text, (20, 20))
        window.blit(high_score_text, (20, 50))

        if bird.sprite.alive:
            pipes.update()
            ground_group.update()
        bird.update(user_input)

        if pygame.sprite.spritecollide(bird.sprite, pipes, False) or pygame.sprite.spritecollide(bird.sprite, ground_group, False):
            if bird.sprite.alive:
                hit_sound.play()
            bird.sprite.alive = False

            window.blit(game_over_image, (
                win_width // 2 - game_over_image.get_width() // 2,
                win_height // 2 - game_over_image.get_height() // 2))

            if user_input[pygame.K_r]:
                if score > high_score:
                    high_score = score
                    with open("highscore.txt", "w") as f:
                        f.write(str(high_score))
                score = 0
                game_stopped = True
                return

        if pipe_timer <= 0 and bird.sprite.alive:
            x_pos = win_width
            y_top = random.randint(-600, -480)
            gap = random.randint(90, 130)
            y_bottom = y_top + gap + bottom_pipe_image.get_height()
            pipes.add(Pipe(x_pos, y_top, top_pipe_image, 'top'))
            pipes.add(Pipe(x_pos, y_bottom, bottom_pipe_image, 'bottom'))
            pipe_timer = random.randint(180, 250)
        pipe_timer -= 1

        pygame.display.update()
        clock.tick(60)


def menu():
    global game_stopped
    while game_stopped:
        quit_game()
        pygame.event.pump()
        user_input = pygame.key.get_pressed()

        window.blit(skyline_image, (0, 0))
        window.blit(ground_image, (0, 520))
        window.blit(bird_images[0], bird_start_position)
        window.blit(start_image, (
            win_width // 2 - start_image.get_width() // 2,
            win_height // 2 - start_image.get_height() // 2))

        if user_input[pygame.K_SPACE]:
            game_stopped = False
            main()

        pygame.display.update()


menu()
pygame.quit()













