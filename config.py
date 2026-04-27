import pygame
import os

class GameConfig:
    SCREEN_WIDTH = 800
    SCREEN_HEIGHT = 600
    FPS = 60
    TITLE = "勇者传说 - 横版闯关"
    
    PLAYER_SPEED = 5
    JUMP_FORCE = -15
    GRAVITY = 0.8
    
    GROUND_Y = 500
    
    COLORS = {
        "white": (255, 255, 255),
        "black": (0, 0, 0),
        "red": (255, 0, 0),
        "green": (0, 255, 0),
        "blue": (0, 0, 255),
        "yellow": (255, 255, 0),
        "purple": (128, 0, 128),
        "orange": (255, 165, 0),
        "gray": (128, 128, 128),
        "dark_gray": (64, 64, 64),
        "light_gray": (192, 192, 192),
        "hp_red": (200, 50, 50),
        "mp_blue": (50, 100, 200),
        "exp_yellow": (255, 215, 0)
    }
    
    @staticmethod
    def get_font(size: int = 24) -> pygame.font.Font:
        pygame.font.init()
        font_paths = [
            "C:/Windows/Fonts/simhei.ttf",
            "C:/Windows/Fonts/msyh.ttc",
            "C:/Windows/Fonts/simsun.ttc",
        ]
        
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    return pygame.font.Font(font_path, size)
                except:
                    continue
        
        return pygame.font.SysFont(None, size)
    
    @staticmethod
    def draw_text(surface: pygame.Surface, text: str, x: int, y: int, 
                  color: tuple = None, size: int = 24, align: str = "left"):
        if color is None:
            color = GameConfig.COLORS["white"]
        
        font = GameConfig.get_font(size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        
        if align == "center":
            text_rect.center = (x, y)
        elif align == "right":
            text_rect.right = x
            text_rect.top = y
        else:
            text_rect.topleft = (x, y)
        
        surface.blit(text_surface, text_rect)
        return text_rect
