import pygame
import sys

print("测试键盘轮询...")
sys.stdout.flush()

pygame.init()
screen = pygame.display.set_mode((400, 300))
pygame.display.set_caption("键盘测试")

clock = pygame.time.Clock()
running = True

while running:
    pygame.event.pump()
    keys = pygame.key.get_pressed()
    
    if keys[pygame.K_ESCAPE]:
        running = False
    
    if keys[pygame.K_RETURN]:
        print("检测到 ENTER")
        sys.stdout.flush()
    
    if keys[pygame.K_SPACE]:
        print("检测到 SPACE")
        sys.stdout.flush()
    
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        print("检测到 LEFT/A")
        sys.stdout.flush()
    
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        print("检测到 RIGHT/D")
        sys.stdout.flush()
    
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        print("检测到 UP/W")
        sys.stdout.flush()
    
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        print("检测到 DOWN/S")
        sys.stdout.flush()
    
    pygame.display.flip()
    clock.tick(30)

pygame.quit()
print("测试结束")