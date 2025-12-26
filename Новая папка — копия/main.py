import pygame

pygame.init()

bg = pygame.image.load("фон (1).jpg")
ground = pygame.image.load("платформа.jpg")

width = 600
height = 600

screen = pygame.display.set_mode((width, height))
running = True

FPS = 15
clock = pygame.time.Clock()

while running:
    screen.blit(bg, (0, 0))
    screen.blit(ground, (0, 500))

    pygame.display.flip()











    clock.tick(FPS)

pygame.quit()