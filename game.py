import pygame
import random
import time
import sqlite3
from config import *

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS scores 
                        (name TEXT, time_seconds INTEGER)''')

def save_score(name, seconds):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute('INSERT INTO scores VALUES (?, ?)', (name, seconds))

def get_top_scores(limit=5):
    with sqlite3.connect(DB_NAME) as conn:
        return conn.execute('SELECT name, time_seconds FROM scores ORDER BY time_seconds LIMIT ?', (limit,)).fetchall()

class Card:
    def __init__(self, symbol, x, y):
        self.symbol = symbol
        self.rect = pygame.Rect(x, y, CARD_WIDTH, CARD_HEIGHT)
        self.revealed = False
        self.matched = False
        self.font = pygame.font.SysFont(FONT_CARD, FONT_SIZE)

    def draw(self, surface):
        color = COLOR_MATCH if self.matched else (COLOR_CARD_FRONT if self.revealed else COLOR_CARD_BACK)
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, (0, 0, 0), self.rect, width=2, border_radius=10)
        
        if self.revealed or self.matched:
            text = self.font.render(self.symbol, True, COLOR_TEXT)
            surface.blit(text, text.get_rect(center=self.rect.center))


class Game:
    def __init__(self):
        self.cards = []
        self.first_card = None
        self.second_card = None
        self.lock = False
        self.flip_timer = 0
        self.matches = 0
        self.start_time = time.time()
        self.finished = False
        self.final_time = 0
        
        deck = SYMBOLS * 2
        random.shuffle(deck)
        idx = 0
        for r in range(GRID_ROWS):
            for c in range(GRID_COLS):
                x = MARGIN + c * (CARD_WIDTH + MARGIN)
                y = MARGIN + r * (CARD_HEIGHT + MARGIN) + 80
                self.cards.append(Card(deck[idx], x, y))
                idx += 1

    def click(self, pos):
        if self.lock or self.finished:
            return
        for card in self.cards:
            if card.rect.collidepoint(pos) and not card.revealed and not card.matched:
                card.revealed = True
                if not self.first_card:
                    self.first_card = card
                else:
                    self.second_card = card
                    self.lock = True
                    self.flip_timer = pygame.time.get_ticks()
                break

    def update(self):
        if self.lock and self.first_card and self.second_card:
            if pygame.time.get_ticks() - self.flip_timer > 1000:
                if self.first_card.symbol == self.second_card.symbol:
                    self.first_card.matched = True
                    self.second_card.matched = True
                    self.matches += 1
                    if self.matches == len(SYMBOLS):
                        self.finished = True
                        self.final_time = int(time.time() - self.start_time)
                else:
                    self.first_card.revealed = False
                    self.second_card.revealed = False
                self.first_card = None
                self.second_card = None
                self.lock = False
        return self.finished

    def draw(self, surface):
        t = int(time.time() - self.start_time) if not self.finished else self.final_time
        info = pygame.font.SysFont(FONT_NAME, FONT_SIZE).render(f"Время: {t}", True, COLOR_TEXT)
        surface.blit(info, (SCREEN_WIDTH//2 - info.get_width()//2, 10))
        for card in self.cards:
            card.draw(surface)

def draw_button(screen, rect, text, hover):
    color = COLOR_BUTTON_HOVER if hover else COLOR_BUTTON
    pygame.draw.rect(screen, color, rect, border_radius=10)
    txt = pygame.font.SysFont(FONT_NAME, FONT_SIZE, bold=True).render(text, True, COLOR_TEXT)
    screen.blit(txt, txt.get_rect(center=rect.center))

def menu_loop(screen):
    btn_play = pygame.Rect(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2, 200, 50)
    btn_quit = pygame.Rect(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 + 70, 200, 50)
    clock = pygame.time.Clock()
    
    while True:
        m_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if btn_play.collidepoint(m_pos):
                    return True
                if btn_quit.collidepoint(m_pos):
                    return False
        
        screen.fill(COLOR_BG)
        title = pygame.font.SysFont(FONT_NAME, FONT_LARGE, bold=True).render("MEMORY GAME", True, COLOR_HIGHLIGHT)
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, SCREEN_HEIGHT//2 - 100))
        
        draw_button(screen, btn_play, "ИГРАТЬ", btn_play.collidepoint(m_pos))
        draw_button(screen, btn_quit, "ВЫХОД", btn_quit.collidepoint(m_pos))
        
        scores = get_top_scores(3)
        y = SCREEN_HEIGHT - 150
        for i, (name, t) in enumerate(scores):
            txt = pygame.font.SysFont(FONT_NAME, 20).render(f"{i+1}. {name}: {t}s", True, COLOR_HIGHLIGHT if i==0 else COLOR_TEXT)
            screen.blit(txt, (SCREEN_WIDTH//2 - txt.get_width()//2, y + i*25))
            
        pygame.display.flip()
        clock.tick(FPS)

def input_name(screen):
    box = pygame.Rect(SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2, 300, 40)
    text = ''
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(FONT_NAME, FONT_SIZE, bold=True)
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and text:
                    return text
                if event.key == pygame.K_BACKSPACE:
                    text = text[:-1]
                elif len(text) < 10:
                    text += event.unicode
        
        screen.fill(COLOR_BG)
        lbl = pygame.font.SysFont(FONT_NAME, FONT_LARGE, bold=True).render("ВВЕДИТЕ ИМЯ", True, COLOR_HIGHLIGHT)
        screen.blit(lbl, (SCREEN_WIDTH//2 - lbl.get_width()//2, SCREEN_HEIGHT//2 - 80))
        
        pygame.draw.rect(screen, COLOR_HIGHLIGHT, box, border_radius=5)
        txt_surf = font.render(text, True, COLOR_TEXT)
        screen.blit(txt_surf, (box.x + 5, box.y + 5))
        
        hint = pygame.font.SysFont(FONT_NAME, 20).render("(Enter - начать)", True, (200, 200, 200))
        screen.blit(hint, (SCREEN_WIDTH//2 - hint.get_width()//2, SCREEN_HEIGHT//2 + 60))
        
        pygame.display.flip()
        clock.tick(FPS)

def victory_screen(screen, name, time_sec):
    clock = pygame.time.Clock()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return True
                if event.key == pygame.K_ESCAPE:
                    return False
        
        screen.fill(COLOR_WIN_BG)
        t1 = pygame.font.SysFont(FONT_NAME, FONT_LARGE, bold=True).render(f"ПОБЕДА, {name}!", True, COLOR_TEXT)
        t2 = pygame.font.SysFont(FONT_NAME, FONT_SIZE).render(f"Время: {time_sec} сек.", True, COLOR_TEXT)
        t3 = pygame.font.SysFont(FONT_NAME, 20).render("R - Рестарт, ESC - Меню", True, (200, 200, 200))
        
        screen.blit(t1, (SCREEN_WIDTH//2 - t1.get_width()//2, 100))
        screen.blit(t2, (SCREEN_WIDTH//2 - t2.get_width()//2, 160))
        screen.blit(t3, (SCREEN_WIDTH//2 - t3.get_width()//2, 220))
        
        scores = get_top_scores(5)
        y = 300
        for i, (s_name, s_time) in enumerate(scores):
            txt = pygame.font.SysFont(FONT_NAME, 25).render(f"{i+1}. {s_name}: {s_time}s", True, COLOR_HIGHLIGHT if i==0 else COLOR_TEXT)
            screen.blit(txt, (SCREEN_WIDTH//2 - txt.get_width()//2, y + i*35))
            
        pygame.display.flip()
        clock.tick(FPS)