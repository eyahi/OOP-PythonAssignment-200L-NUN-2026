import pygame
import sys

# Initialize Pygame
pygame.init()

# Game Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors (RGB)
SKY_BLUE = (135, 206, 235)
MARIO_RED = (227, 38, 54)
GRASS_GREEN = (34, 139, 34)
BRICK_BROWN = (139, 69, 19)

# Setup Screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Python 2D Platformer")
clock = pygame.time.Clock()

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((40, 60))
        self.image.fill(MARIO_RED)
        self.rect = self.image.get_rect()
        self.rect.x = 100
        self.rect.y = 400
        
        # Movement physics variables
        self.change_x = 0
        self.change_y = 0
        self.speed = 6
        self.jump_power = -15
        self.gravity = 0.8

    def update(self, platforms):
        # Apply Gravity
        self.change_y += self.gravity
        if self.change_y > 15: # Terminal velocity
            self.change_y = 15

        # Move horizontally
        self.rect.x += self.change_x
        # Check horizontal collisions
        block_hit_list = pygame.sprite.spritecollide(self, platforms, False)
        for block in block_hit_list:
            if self.change_x > 0:
                self.rect.right = block.rect.left
            elif self.change_x < 0:
                self.rect.left = block.rect.right

        # Move vertically
        self.rect.y += self.change_y
        # Check vertical collisions
        block_hit_list = pygame.sprite.spritecollide(self, platforms, False)
        for block in block_hit_list:
            if self.change_y > 0:
                self.rect.bottom = block.rect.top
                self.change_y = 0
            elif self.change_y < 0:
                self.rect.top = block.rect.bottom
                self.change_y = 0

    def jump(self, platforms):
        # Check if standing on a platform before jumping
        self.rect.y += 2
        platform_hit_list = pygame.sprite.spritecollide(self, platforms, False)
        self.rect.y -= 2

        if len(platform_hit_list) > 0:
            self.change_y = self.jump_power

class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height):
        super().__init__()
        self.image = pygame.Surface((width, height))
        self.image.fill(GRASS_GREEN if y >= 500 else BRICK_BROWN)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

def main():
    # Create Sprite Groups
    all_sprites = pygame.sprite.Group()
    platforms = pygame.sprite.Group()

    # Create Player
    player = Player()
    all_sprites.add(player)

    # Level Design (X, Y, Width, Height)
    level_layout = [
        (0, 550, 2000, 50),     # Long floor ground
        (300, 420, 150, 40),    # Floating platform 1
        (550, 320, 200, 40),    # Floating platform 2
        (850, 220, 100, 40),    # Floating platform 3
        (1100, 420, 300, 40),   # Floating platform 4
    ]

    # Build Level
    for plat in level_layout:
        p = Platform(plat[0], plat[1], plat[2], plat[3])
        platforms.add(p)
        all_sprites.add(p)

    # Camera scroll offset
    world_shift_x = 0

    # Main Game Loop
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            # Key Presses
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    player.change_x = -player.speed
                if event.key == pygame.K_RIGHT:
                    player.change_x = player.speed
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    player.jump(platforms)

            # Key Releases
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_LEFT and player.change_x < 0:
                    player.change_x = 0
                if event.key == pygame.K_RIGHT and player.change_x > 0:
                    player.change_x = 0

        # Update Player
        player.update(platforms)

        # CAMERA SCROLLING (The Mario Effect)
        # If the player gets close to the right side, shift the world left
        if player.rect.right >= 500:
            diff = player.rect.right - 500
            player.rect.right = 500
            world_shift_x = -diff
            
        # If the player gets close to the left side, shift the world right
        elif player.rect.left <= 200:
            diff = 200 - player.rect.left
            player.rect.left = 200
            world_shift_x = diff
        else:
            world_shift_x = 0

        # Apply the world shift to all platforms
        if world_shift_x != 0:
            for plat in platforms:
                plat.rect.x += world_shift_x

        # Drawing
        screen.fill(SKY_BLUE)
        all_sprites.draw(screen)
        
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()