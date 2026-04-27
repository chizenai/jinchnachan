import sys
import os

def main():
    game_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(game_dir)
    
    from game_engine import GameEngine
    
    game = GameEngine()
    game.run()


if __name__ == "__main__":
    main()
