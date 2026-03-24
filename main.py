import pygame
import sys
from config import *
from game import init_db, Game, menu_loop, input_name, victory_screen, save_score

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Memory Game")
    clock = pygame.time.Clock()
    
    init_db()
    
    running = True
    while running:
        if not menu_loop(screen):
            break
            
        name = input_name(screen)
        if not name:
            continue
            
        game = Game()
        play = True
        while play:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    play = False
                    running = False
                if event.type == pygame.MOUSEBUTTONDOWN:
                    game.click(event.pos)
            
            game.update()
            screen.fill(COLOR_BG)
            game.draw(screen)
            pygame.display.flip()
            clock.tick(FPS)
            
            if game.finished:
                save_score(name, game.final_time)
                if not victory_screen(screen, name, game.final_time):
                    play = False
                    running = False
                else:
                    play = False

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()