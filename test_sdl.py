import pygame
import sys
import ctypes

print("Test starting...", flush=True)
sys.stdout.flush()

pygame.init()
print("pygame init done", flush=True)
sys.stdout.flush()

screen = pygame.display.set_mode((800, 600))
print("display set", flush=True)
sys.stdout.flush()

import SDL
print("SDL imported", flush=True)
sys.stdout.flush()

pygame.display.flip()

clock = pygame.time.Clock()
running = True

while running:
    events = pygame.event.get()
    for event in events:
        print(f"Event: {event.type}", flush=True)
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            print(f"KEY: {pygame.key.name(event.key)}", flush=True)
            sys.stdout.flush()

    pygame.display.flip()
    clock.tick(30)

pygame.quit()
print("Ended", flush=True)