import random

import pygame

pygame.init()

width = 600
height = 600

highscore = 0

# ДИНАМИЧЕСКОЕ СОЗДАНИЕ ТРУБ 3

levels = {
    1: "back.jpg",
    2: "back2.png",
    3: "back3.jpg"
}

current_level = 1

bg = pygame.image.load("фон (1).jpg")
bg = pygame.transform.scale(bg, (1200, height))
ground = pygame.image.load("платформа.jpg")
ground = pygame.transform.scale(ground, (width + 200, 100))

screen = pygame.display.set_mode((width, height))
running = True

FPS = 30
clock = pygame.time.Clock()

ground_scroll = 0
scroll_speed = 3
score = 0
pass_pipe = False
pipe_gap = 300
pipe_frequence = 750
last_pipe = pygame.time.get_ticks() - pipe_frequence

# Создаем шрифт для отображения счета
font = pygame.font.SysFont('Arial', 36)


class Bird(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.images = []
        for num in range(1, 13):
            img = pygame.image.load("bird/%s.png" % num)
            self.images.append(img)
        self.index = 0
        self.counter = 0
        self.velocity = 0
        self.image = self.images[self.index]
        self.image = pygame.transform.rotate(self.images[self.index], self.velocity * 3)
        self.image = pygame.transform.flip(self.image, True, False)
        self.rect = self.image.get_rect(center=(x, y))
        self.clicked = False
        self.passed_pipes = []  # Новое: список пройденных труб

    def update(self):
        self.velocity += 1
        if self.rect.bottom < 500:
            self.rect.y += self.velocity
        if pygame.mouse.get_pressed()[0] == 1 and not self.clicked:
            self.clicked = True
            self.velocity = -10
        if pygame.mouse.get_pressed()[0] == 0:
            self.clicked = False
        self.counter += 1
        flap_cooldown = 5
        if self.counter > flap_cooldown:
            self.counter = 0
            self.index += 1
            if self.index >= len(self.images):
                self.index = 0
            self.image = self.images[self.index]
            self.image = pygame.transform.flip(self.image, True, False)


class Pipe(pygame.sprite.Sprite):
    def __init__(self, x, y, position, pipe_id):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("трубо.jpg")
        self.image = pygame.transform.scale(self.image, (70, 300))
        if position == "top":
            self.image = pygame.transform.flip(self.image, False, True)
            self.rect = self.image.get_rect(bottomleft=(x, y - pipe_gap // 2))
        elif position == "bottom":
            self.rect = self.image.get_rect(topleft=(x, y + pipe_gap // 2))
        self.pipe_id = pipe_id  # Новое: идентификатор пары труб
        self.passed = False  # Новое: флаг пройденности

    def update(self):
        self.rect.x -= scroll_speed * 3
        if self.rect.right < 0:
            self.kill()

class Button():
    def __init__(self, x, y, image):
        pygame.sprite.Sprite.__init__(self)
        self.image = image
        self.rect = self.image.get_rect(center=(x, y))

    def draw(self):
        action = False
        mouse_position = pygame.mouse.get_pos()
        if self.rect.collidepoint(mouse_position):
            if pygame.mouse.get_pressed()[0] == 1:
                action = True
        screen.blit(self.image, self.rect)
        return action

    def reset_game(self):
        global score
        pipe_group.empty()
        bird.rect.x = 100
        bird.rect.y = height // 2
        score = 0

button_img = pygame.image.load("reset.jpg")
button = Button(width // 2, height // 2, button_img)
bird = Bird(100, height // 2)
bird_group = pygame.sprite.Group()
bird_group.add(bird)
pipe_group = pygame.sprite.Group()
pipe_counter = 0  # Новое: счетчик для ID труб

game_over = False

while running:
    if game_over == True:
        highscore_file = open("highscore.txt", "r")
        highscore = int(highscore_file.read())
        highscore_file.close()

    if score > highscore:
        highscore_file = open("highscore.txt", "w")
        highscore_file.write(str(score))
        highscore_file.close()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.blit(bg, (0, 0))
    pipe_group.draw(screen)
    bird_group.draw(screen)
    screen.blit(ground, (ground_scroll, 500))

    # Отображаем счет на экране (белым цветом)
    score_text = font.render(f'Score: {score}', True, (255, 255, 255))
    screen.blit(score_text, (20, 20))

    if not game_over:
        # Обновление игровых объектов
        bird_group.update()
        pipe_group.update()

        # Прокрутка земли
        ground_scroll -= scroll_speed
        if abs(ground_scroll) > 56:
            ground_scroll = 0

        # Создание новых труб с БОЛЬШИМ расстоянием
        time_now = pygame.time.get_ticks()
        if time_now - last_pipe > pipe_frequence:
            # Увеличил диапазон случайной высоты для лучшего отображения
            pipe_height = random.randint(-150, 150)
            pipe_counter += 1

            # Создаем пару труб
            bottom_pipe = Pipe(width, height // 2 + pipe_height, "bottom", pipe_counter)
            top_pipe = Pipe(width, height // 2 + pipe_height, "top", pipe_counter)

            # Отладочный вывод для проверки позиций
            print(f"Созданы трубы ID {pipe_counter}:")
            print(f"  Центральная точка: {height // 2 + pipe_height}")
            print(f"  Верхняя труба (низ): {top_pipe.rect.bottom}")
            print(f"  Нижняя труба (верх): {bottom_pipe.rect.top}")
            print(f"  Расстояние между трубами: {bottom_pipe.rect.top - top_pipe.rect.bottom}")

            pipe_group.add(bottom_pipe)
            pipe_group.add(top_pipe)
            last_pipe = time_now



        # Подсчет очков
        for pipe in pipe_group:
            if not pipe.passed and bird.rect.left > pipe.rect.right:
                pipe.passed = True
                # Проверяем, прошла ли птица обе трубы с этим ID
                pipes_with_same_id = [p for p in pipe_group if p.pipe_id == pipe.pipe_id]
                if all(p.passed for p in pipes_with_same_id):
                    score += 1
                    print(f"Счет: {score}")

        # Проверка столкновений
        if pygame.sprite.groupcollide(bird_group, pipe_group, False, False) or bird.rect.bottom >= 500:
            game_over = True

        # Смена уровня
        if score == 2 and current_level == 1:
            current_level = 2
            bg = pygame.image.load(levels[current_level])
            bg = pygame.transform.scale(bg, (1200, height))
        elif score == 10 and current_level == 2:
            current_level = 3
            bg = pygame.image.load(levels[current_level])
            bg = pygame.transform.scale(bg, (1200, height))
        elif score == 0:
            current_level = 1
            bg = pygame.image.load(levels[current_level])
            bg = pygame.transform.scale(bg, (1200, height))

    else:  #game_over == True
        if button.draw():
            game_over = False
            button.reset_game()

    pygame.display.flip()
    clock.tick(FPS)


pygame.quit()