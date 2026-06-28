import pygame
import sys
import random
from words import word_list

# Configuration
pygame.init()
WIDTH, HEIGHT = 500, 700
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pygame Wordle")

# Colors
BG_COLOR = (18, 18, 19)
GRID_COLOR = (58, 58, 60)
TEXT_COLOR = (255, 255, 255)
CORRECT_COLOR = (83, 141, 78)
PRESENT_COLOR = (181, 159, 59)
ABSENT_COLOR = (58, 58, 60)
EMPTY_COLOR = (18, 18, 19)

# Fonts
TITLE_FONT = pygame.font.SysFont("helvetica", 48, bold=True)
GUESS_FONT = pygame.font.SysFont("helvetica", 40, bold=True)
SUB_FONT = pygame.font.SysFont("helvetica", 24)

# Tile Class
class Tile:
    def __init__(self, x, y, size):
        self.x = x
        self.y = y
        self.size = size
        self.letter = ""
        self.color = EMPTY_COLOR
        self.border_color = GRID_COLOR
        
        # Animation Variables
        self.scale_y = 1.0
        self.animating = False
        self.target_color = None

    def draw(self, surface):
        current_height = self.size * self.scale_y
        y_offset = (self.size - current_height) / 2
        
        rect = pygame.Rect(self.x, self.y + y_offset, self.size, current_height)
        
        pygame.draw.rect(surface, self.color, rect)
        pygame.draw.rect(surface, self.border_color, rect, 2)

        if self.letter and self.scale_y > 0.1:
            text_surface = GUESS_FONT.render(self.letter, True, TEXT_COLOR)
            text_rect = text_surface.get_rect(center=(self.x + self.size/2, self.y + self.size/2))
            surface.blit(text_surface, text_rect)

    def trigger_flip(self, target_color):
        self.animating = True
        self.target_color = target_color

    def update_animation(self):
        if not self.animating:
            return

        if self.target_color and self.scale_y > 0:
            self.scale_y -= 0.1
            if self.scale_y <= 0:
                self.scale_y = 0
                self.color = self.target_color
                self.border_color = self.target_color
                self.target_color = None 
                
        elif not self.target_color and self.scale_y < 1.0:
            self.scale_y += 0.1
            if self.scale_y >= 1.0:
                self.scale_y = 1.0
                self.animating = False

# Game Manager Class
class WordleGame:
    def __init__(self):
        self.state = "TITLE"
        self.target_word = random.choice(word_list).upper()
        self.guesses = [[] for _ in range(6)]
        self.current_attempt = 0
        self.clock = pygame.time.Clock()
        
        # Message System
        self.message = ""
        self.message_timer = 0
        
        # Keyboard Tracking
        self.keyboard_colors = {chr(i): GRID_COLOR for i in range(65, 91)}
        
        # Grid Generation
        self.tiles = []
        tile_size = 60
        margin = 10
        start_x = (WIDTH - (5 * tile_size + 4 * margin)) // 2
        start_y = 100
        
        for row in range(6):
            row_tiles = []
            for col in range(5):
                x = start_x + col * (tile_size + margin)
                y = start_y + row * (tile_size + margin)
                row_tiles.append(Tile(x, y, tile_size))
            self.tiles.append(row_tiles)

    def show_message(self, text):
        self.message = text
        self.message_timer = 120

    def handle_input(self, event):
        if self.state == "TITLE":
            if event.key == pygame.K_SPACE:
                self.state = "PLAYING"
                
        elif self.state == "PLAYING" and not self.is_animating():
            if event.key == pygame.K_RETURN:
                self.check_guess()
            elif event.key == pygame.K_BACKSPACE:
                if len(self.guesses[self.current_attempt]) > 0:
                    self.guesses[self.current_attempt].pop()
                    self.update_grid()
            elif event.unicode.isalpha():
                if len(self.guesses[self.current_attempt]) < 5:
                    self.guesses[self.current_attempt].append(event.unicode.upper())
                    self.update_grid()
                    
        elif self.state == "GAME_OVER":
            if event.key == pygame.K_SPACE:
                self.__init__()

    def update_grid(self):
        current_word = self.guesses[self.current_attempt]
        for i, tile in enumerate(self.tiles[self.current_attempt]):
            if i < len(current_word):
                tile.letter = current_word[i]
                tile.border_color = (100, 100, 100)
            else:
                tile.letter = ""
                tile.border_color = GRID_COLOR

    def check_guess(self):
        guess = self.guesses[self.current_attempt]
        
        # Validation Checks
        if len(guess) != 5:
            self.show_message("Not enough letters")
            return
            
        guess_str = "".join(guess)
        if guess_str not in word_list:
            self.show_message("Not in word list")
            return
        
        # Color Logic
        target_tally = {char: self.target_word.count(char) for char in self.target_word}
        row_tiles = self.tiles[self.current_attempt]
        
        # Greens
        for i in range(5):
            if guess[i] == self.target_word[i]:
                row_tiles[i].trigger_flip(CORRECT_COLOR)
                target_tally[guess[i]] -= 1
                self.keyboard_colors[guess[i]] = CORRECT_COLOR
                
        # Yellows and Greys
        for i in range(5):
            if row_tiles[i].animating: 
                continue
            
            if guess[i] in self.target_word and target_tally[guess[i]] > 0:
                row_tiles[i].trigger_flip(PRESENT_COLOR)
                target_tally[guess[i]] -= 1
                if self.keyboard_colors[guess[i]] != CORRECT_COLOR:
                    self.keyboard_colors[guess[i]] = PRESENT_COLOR
            else:
                row_tiles[i].trigger_flip(ABSENT_COLOR)
                if self.keyboard_colors[guess[i]] not in [CORRECT_COLOR, PRESENT_COLOR]:
                    self.keyboard_colors[guess[i]] = ABSENT_COLOR

        self.current_attempt += 1
        if guess_str == self.target_word or self.current_attempt == 6:
            self.state = "GAME_OVER"

    def is_animating(self):
        for row in self.tiles:
            for tile in row:
                if tile.animating: return True
        return False

    def draw_keyboard(self):
        layout = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
        key_w, key_h, margin = 40, 55, 6
        start_y = 520
        
        for row_idx, row_chars in enumerate(layout):
            row_width = len(row_chars) * (key_w + margin) - margin
            start_x = (WIDTH - row_width) // 2
            
            for col_idx, char in enumerate(row_chars):
                x = start_x + col_idx * (key_w + margin)
                y = start_y + row_idx * (key_h + margin)
                
                color = self.keyboard_colors[char]
                pygame.draw.rect(SCREEN, color, (x, y, key_w, key_h), border_radius=4)
                
                char_surface = SUB_FONT.render(char, True, TEXT_COLOR)
                char_rect = char_surface.get_rect(center=(x + key_w/2, y + key_h/2))
                SCREEN.blit(char_surface, char_rect)

    def draw(self):
        SCREEN.fill(BG_COLOR)
        
        if self.state == "TITLE":
            # Title Screen
            pygame.draw.rect(SCREEN, CORRECT_COLOR, (WIDTH/2 - 90, HEIGHT/2 - 120, 50, 50), border_radius=4)
            pygame.draw.rect(SCREEN, PRESENT_COLOR, (WIDTH/2 - 30, HEIGHT/2 - 120, 50, 50), border_radius=4)
            pygame.draw.rect(SCREEN, GRID_COLOR, (WIDTH/2 + 30, HEIGHT/2 - 120, 50, 50), border_radius=4)
            
            title = TITLE_FONT.render("WORDLE", True, TEXT_COLOR)
            sub = SUB_FONT.render("Press SPACE to Start", True, (150, 150, 150))
            SCREEN.blit(title, title.get_rect(center=(WIDTH/2, HEIGHT/2 - 20)))
            SCREEN.blit(sub, sub.get_rect(center=(WIDTH/2, HEIGHT/2 + 30)))
            
        else:
            # Header
            header = TITLE_FONT.render("WORDLE", True, TEXT_COLOR)
            SCREEN.blit(header, header.get_rect(center=(WIDTH/2, 40)))
            pygame.draw.line(SCREEN, GRID_COLOR, (0, 80), (WIDTH, 80), 1)
            
            # Grid
            for row in self.tiles:
                for tile in row:
                    tile.update_animation()
                    tile.draw(SCREEN)
            
            # Keyboard
            self.draw_keyboard()
            
            # Popup Message
            if self.message_timer > 0:
                msg_surf = SUB_FONT.render(self.message, True, (0, 0, 0))
                msg_rect = msg_surf.get_rect(center=(WIDTH/2, 100))
                
                bg_rect = msg_rect.inflate(20, 20)
                pygame.draw.rect(SCREEN, TEXT_COLOR, bg_rect, border_radius=4)
                SCREEN.blit(msg_surf, msg_rect)
                self.message_timer -= 1
                    
            # End Game Message
            if self.state == "GAME_OVER" and not self.is_animating():
                msg = "YOU WIN!" if "".join(self.guesses[self.current_attempt-1]) == self.target_word else f"WORD: {self.target_word}"
                end_text = SUB_FONT.render(f"{msg} - Press SPACE to restart", True, TEXT_COLOR)
                pygame.draw.rect(SCREEN, BG_COLOR, (0, HEIGHT-60, WIDTH, 60)) 
                SCREEN.blit(end_text, end_text.get_rect(center=(WIDTH/2, HEIGHT-30)))

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    self.handle_input(event)
                    
            self.draw()
            self.clock.tick(120)
            
        pygame.quit()
        sys.exit()

# Execution
if __name__ == "__main__":
    game = WordleGame()
    game.run()