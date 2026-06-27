import os
import random
import math
import pygame
from os import listdir
from os.path import isfile, join

# Generates procedural sound effects using numpy to avoid needing external audio files.
# Creates different waveforms (sine, square, noise) for actions like jumping, taking damage, or winning.
def create_sounds():
    import numpy as np
    sounds = {}
    sample_rate = 44100
    pygame.mixer.init(sample_rate, -16, 2, 512)

    def make_sound(frequency, duration, volume=0.3, wave_type="sine"):
        frames = int(duration * sample_rate)
        arr = []
        for i in range(frames):
            t = i / sample_rate
            if wave_type == "sine":
                val = math.sin(2 * math.pi * frequency * t)
            elif wave_type == "square":
                val = 1.0 if math.sin(2 * math.pi * frequency * t) > 0 else -1.0
            elif wave_type == "noise":
                val = random.uniform(-1, 1)
            else:
                val = math.sin(2 * math.pi * frequency * t)
            val *= max(0, 1 - (i / frames)) 
            val = int(val * volume * 32767)
            arr.append([val, val])
        return pygame.sndarray.make_sound(np.array(arr, dtype='int16'))

    sounds["jump"]        = make_sound(300, 0.15, 0.3, "sine")
    sounds["double_jump"] = make_sound(450, 0.15, 0.3, "sine")
    sounds["collect"]     = make_sound(600, 0.2,  0.4, "sine")
    sounds["damage"]      = make_sound(150, 0.3,  0.4, "square")
    sounds["death"]       = make_sound(100, 0.5,  0.4, "square")
    sounds["heal"]        = make_sound(500, 0.25, 0.3, "sine")
    sounds["land"]        = make_sound(80,  0.1,  0.2, "noise")
    sounds["win"]         = make_sound(700, 0.4,  0.4, "sine")

    return sounds

# Synthesizes a continuous, soft background melody using layered sine waves.
def create_background_music():
    import numpy as np
    sample_rate = 44100
    pygame.mixer.init(sample_rate, -16, 2, 512)
    
    melody = [261, 293, 329, 293, 261, 246, 261, 293,
              329, 349, 329, 293, 261, 246, 261, 220]
    
    beat_duration = 0.5 
    frames_per_beat = int(beat_duration * sample_rate)
    total_frames = frames_per_beat * len(melody)
    
    arr = np.zeros((total_frames, 2), dtype='float64')
    
    for i, freq in enumerate(melody):
        start = i * frames_per_beat
        for j in range(frames_per_beat):
            t = j / sample_rate
            val = (math.sin(2 * math.pi * freq * t) * 0.5 +
                   math.sin(2 * math.pi * freq * 0.5 * t) * 0.3 + 
                   math.sin(2 * math.pi * freq * 3 * t) * 0.05)    
            attack = min(1.0, j / 1000)
            decay = max(0, 1 - (j - frames_per_beat + 1000) / 1000)
            val *= attack * decay * 0.05 
            arr[start + j] = [val * 32767, val * 32767]
    
    sound = pygame.sndarray.make_sound(arr.astype('int16'))
    return sound

# Initialize Pygame engine and set up main display constants
pygame.init()
pygame.display.set_caption("platformer")

WIDTH, HEIGHT = 1000, 1000
FPS = 60
PLAYER_VEL = 5

window = pygame.display.set_mode((WIDTH, HEIGHT))

# Utility function to reverse sprites horizontally for left-facing animations
def flip(sprites):
    return [pygame.transform.flip(sprite, True, False) for sprite in sprites]

# Loads sprite sheets from an asset directory, slices them into individual frames,
# and scales them up by 2x for better visibility in-game.
# Accepts an optional dir3 parameter for a third subdirectory level.
def load_sprite_sheets(dir1, dir2, width, height, direction=False, dir3=None):
    if dir3:
        path = join("assets", dir1, dir2, dir3)
    else:
        path = join("assets", dir1, dir2)
    images = [f for f in listdir(path) if isfile(join(path, f))]
    all_sprites = {}
    for image in images:
        sprite_sheet = pygame.image.load(join(path, image)).convert_alpha()
        sprites = []
        for i in range(sprite_sheet.get_width() // width):
            surface = pygame.Surface((width, height), pygame.SRCALPHA, 32)
            rect = pygame.Rect(i * width, 0, width, height)
            surface.blit(sprite_sheet, (0, 0), rect)
            sprites.append(pygame.transform.scale2x(surface))
        if direction:
            all_sprites[image.replace(".png", "") + "_right"] = sprites
            all_sprites[image.replace(".png", "") + "_left"] = flip(sprites)
        else:
            all_sprites[image.replace(".png", "")] = sprites
    return all_sprites

def load_sprite_sheets_3(dir1, dir2, dir3, width, height, direction=False):
    """Wrapper kept for compatibility — delegates to load_sprite_sheets with dir3."""
    return load_sprite_sheets(dir1, dir2, width, height, direction, dir3=dir3)

# Extracts a specific terrain tile from the master terrain sprite sheet.
def get_block(size):
    path = join("assets", "Terrain", "Terrain.png")
    image = pygame.image.load(path).convert_alpha()
    surface = pygame.Surface((size, size), pygame.SRCALPHA, 32)
    rect = pygame.Rect(96, 64.5, size, size)
    surface.blit(image, (0, 0), rect)
    return pygame.transform.scale2x(surface)

# Main Player class handling movement, animation states, collision logic, and health.
class Player(pygame.sprite.Sprite):
    """Represents the player character with movement physics, health, lives, and animation."""
    COLOR = (255, 0, 0)
    GRAVITY = 1
    SPRITES = load_sprite_sheets("MainCharacters", "PinkMan", 32, 32, True)
    ANIMATION_DELAY = 3

    def __init__(self, x, y, width, height):
        super().__init__()
        appear_sheet = pygame.image.load(join("assets", "MainCharacters", "Appearing (96x96).png")).convert_alpha()
        disappear_sheet = pygame.image.load(join("assets", "MainCharacters", "Desappearing (96x96).png")).convert_alpha()

        self.appear_sprites = []
        self.disappear_sprites = []

        # Pre-load spawn and death animations
        for i in range(appear_sheet.get_width() // 96):
            surface = pygame.Surface((96, 96), pygame.SRCALPHA, 32)
            surface.blit(appear_sheet, (0, 0), pygame.Rect(i * 96, 0, 96, 96))
            self.appear_sprites.append(pygame.transform.scale2x(surface))

        for i in range(disappear_sheet.get_width() // 96):
            surface = pygame.Surface((96, 96), pygame.SRCALPHA, 32)
            surface.blit(disappear_sheet, (0, 0), pygame.Rect(i * 96, 0, 96, 96))
            self.disappear_sprites.append(pygame.transform.scale2x(surface))
            
        self.rect = pygame.Rect(x, y, width, height)
        self.x_vel = 0
        self.y_vel = 0
        self.mask = None
        self.direction = "left"
        self.animation_count = 0
        self.fall_count = 0
        self.jump_count = 0
        self.hit = False
        self.hit_count = 0
        self.spawn_x = x
        self.spawn_y = y
        self.respawning = False
        self.respawn_count = 0
        self.disappearing = False
        self.disappear_count = 0
        self.health = 100
        self.lives = 3
        self.game_over = False
        self.just_landed = False
        self.speed_boost = 0        
        self.size_change = 0     
        self.size_timer = 0        
        self.base_vel = PLAYER_VEL  
        self.effect_message = ""
        self.effect_color = (255, 255, 255)
        self.effect_timer = 0

    def jump(self):
        self.y_vel = -self.GRAVITY * 8
        self.animation_count = 0
        self.jump_count += 1
        if self.jump_count == 1:
            self.fall_count = 0 

        # Manages countdowns for temporary power-ups
        if self.speed_boost > 0:
            self.speed_boost -= 1
        if self.size_timer > 0:
            self.size_timer -= 1
        else:
            self.size_change = 0
         
    def move(self, dx, dy):
        self.rect.x += dx
        self.rect.y += dy

    def make_hit(self):
        self.hit = True
        self.hit_count = 0

    def move_left(self, vel):
        self.x_vel =- vel
        if self.direction != "left":
            self.direction = "left"
            self.animation_count = 0

    def move_right(self, vel):
        self.x_vel = vel
        if self.direction != "right":
            self.direction = "right"
            self.animation_count = 0

    # Updates physics, gravity, and temporary states like invincibility frames every tick
    def loop(self, fps):
        self.y_vel += min(1, (self.fall_count / fps) * self.GRAVITY)
        self.move(self.x_vel, self.y_vel)

        if self.hit:
            self.hit_count += 1
            if self.hit_count > fps * 2:
                self.hit = False
                self.hit_count = 0

        self.fall_count += 1
        self.update_sprite()

    # Resets vertical velocity and jump counters when touching the ground
    def landed(self):
        if self.y_vel > 2:
            self.just_landed = True
        self.fall_count = 0
        self.y_vel = 0
        self.jump_count = 0

    # Bounces the player down if they hit a ceiling block
    def hithead(self):
        self.fall_count = 0 
        self.y_vel = 2      

    def start_disappear(self):
        self.disappearing = True
        self.disappear_count = 0
        self.x_vel = 0
        self.y_vel = 0

    # Handles repositioning the player after a death sequence
    def respawn(self):
        self.rect.x = self.spawn_x
        self.rect.y = self.spawn_y
        self.x_vel = 0 
        self.y_vel = 0
        self.fall_count = 0
        self.jump_count = 0
        self.hit = False
        self.hit_count = 0
        self.disappearing = False
        self.disappear_count = 0
        self.respawning = True
        self.respawn_count = 0

    # Determines which sprite to draw based on the player's current action (running, falling, hit, etc.)
    def update_sprite(self):
        if self.disappearing:
            sprites = self.disappear_sprites
            sprite_index = (self.disappear_count // 
                            self.ANIMATION_DELAY) % len(sprites)
            self.sprite = sprites[sprite_index]
            self.disappear_count += 1 
            self.update()
            return
        
        if self.respawning:
            sprites = self.appear_sprites  
            sprite_index = (self.respawn_count //
                            self.ANIMATION_DELAY) % len(sprites)
            self.sprite = sprites[sprite_index]
            self.respawn_count += 1
            if self.respawn_count // self.ANIMATION_DELAY >= len(sprites):
                self.respawning = False
                self.respawn_count = 0
            self.update()
            return

        sprite_sheet = "idle"
        if self.hit:
            sprite_sheet = "hit"
        if self.y_vel < 0:
            if self.jump_count == 1:
                sprite_sheet = "jump"
            elif self.jump_count == 2:
                sprite_sheet = "double_jump"
        elif self.y_vel > self.GRAVITY * 2:
            sprite_sheet = "fall"    
        elif self.x_vel != 0:
            sprite_sheet = "run"

        sprite_sheet_name = sprite_sheet + "_" + self.direction
        sprites = self.SPRITES[sprite_sheet_name]
        sprite_index = (self.animation_count // 
                        self.ANIMATION_DELAY) % len(sprites)
        self.sprite = sprites[sprite_index]
        self.animation_count += 1 
        self.update()

    # Subtracts health and handles life loss / game over logic
    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.health = 0
            self.lives -= 1
            if self.lives > 0:
                self.health = 100
                self.start_disappear()
            else:
                self.game_over = True 

    def heal(self, amount):
        self.health = min(100, self.health + amount)
        
    # Recalculates the collision mask to exactly match the current animation frame
    def update(self):
        self.rect = self.sprite.get_rect(topleft=(self.rect.x, self.rect.y))
        self.mask = pygame.mask.from_surface(self.sprite)

    def draw(self, win, offset_x):
        win.blit(self.sprite, (self.rect.x - offset_x, self.rect.y))

    # Interprets power-up data when a fruit is collected, triggering UI messages and stat changes
    def apply_fruit(self, fruit_type):
        effects = Fruit.EFFECTS.get(fruit_type, (0, 0, 0, 0, 0))
        heal, damage, speed, size, duration = effects

        if heal > 0:
            self.heal(heal)
            self.effect_message = f"+ {heal} HP"
            self.effect_color = (100, 255, 100) 
            self.effect_timer = 90

        if damage > 0:
            self.take_damage(damage)
            self.effect_message = f"- {damage} HP"
            self.effect_color = (255, 80, 80)    
            self.effect_timer = 90

        if speed > 0:
            self.speed_boost = duration
            self.effect_message = "SPEED BOOST!"
            self.effect_color = (255, 165, 0)    
            self.effect_timer = 90

        if size == -1:
            self.size_change = size
            self.size_timer = duration
            self.effect_message = "SHRUNK!"
            self.effect_color = (100, 200, 255)  
            self.effect_timer = 90

        if size == 1:
            self.size_change = size
            self.size_timer = duration
            self.effect_message = "GROWN!"
            self.effect_color = (180, 100, 255)  
            self.effect_timer = 90


# Base class for all interactive and static entities in the level
class Object(pygame.sprite.Sprite):
    """Base class for all game objects; provides position, image surface, and drawing."""
    def __init__(self, x, y, width, height,name=None):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, height)
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.width = width
        self.height = height
        self.name = name

    def draw(self, win, offset_x):
        win.blit(self.image, (self.rect.x - offset_x, self.rect.y))

# Static platform tiles
class Block(Object):
    """A static terrain tile that the player and enemies can stand on."""
    def __init__ (self, x, y, size):
        super().__init__(x, y, size, size)
        block = get_block(size)
        self.image.blit(block, (0, 0))
        self.mask = pygame.mask.from_surface(self.image)
        
# Animated hazard object that hurts the player on collision
class Fire(Object):
    """Animated fire trap that deals continuous damage to the player on contact."""
    ANIMATION_DELAY = 3

    def __init__(self, x, y, width, height):
        super().__init__(x, y, width, height, "fire")
        self.fire = load_sprite_sheets("Traps", "Fire", width, height)
        self.image = self.fire["off"][0]
        self.mask = pygame.mask.from_surface(self.image)
        self.animation_count = 0
        self.animation_name = "off"

    def on(self):
        self.animation_name = "on"

    def off(self):
        self.animation_name = "off"

    def loop(self):
        sprites = self.fire[self.animation_name]
        sprite_index = (self.animation_count // 
                        self.ANIMATION_DELAY) % len(sprites)
        self.image = sprites[sprite_index]
        self.animation_count += 1 

        self.rect = self.image.get_rect(topleft=(self.rect.x, self.rect.y))
        self.mask = pygame.mask.from_surface(self.image)

        if self.animation_count // self.ANIMATION_DELAY > len(sprites):
            self.animation_count = 0


# Level initiation marker
class Start(Object):
    ANIMATION_DELAY = 3
    
    def __init__(self, x, y, width, height):
        super().__init__(x, y, width, height, "start")
        self.start = load_sprite_sheets_3("Items", "Checkpoints", "Start", width, height)
        self.image = self.start["Start (Idle)"][0]
        self.mask = pygame.mask.from_surface(self.image)
        self.animation_count = 0
        self.animation_name = "Start (Idle)"
        self.done = False

    def activate(self):
        self.animation_name = "Start (Moving) (64x64)"

    def loop(self):
        sprites = self.start[self.animation_name]
        sprite_index = (self.animation_count //
                        self.ANIMATION_DELAY) % len(sprites)
        self.image = sprites[sprite_index]
        self.animation_count += 1
        self.rect = self.image.get_rect(topleft=(self.rect.x, self.rect.y))
        self.mask = pygame.mask.from_surface(self.image)

# Sets the player's new spawn point when passed
class Checkpoint(Object):
    ANIMATION_DELAY = 3

    def __init__(self, x, y, width, height):
        super().__init__(x, y, width, height, "checkpoint")
        self.checkpoint = load_sprite_sheets_3("Items", "Checkpoints", "Checkpoint", width, height)
        self.keys = list(self.checkpoint.keys())
        self.image = self.checkpoint[self.keys[0]][0]
        self.mask = pygame.mask.from_surface(self.image)
        self.animation_count = 0
        self.animation_name = self.keys[0]
        self.activated = False

    def activate(self):
        if not self.activated:
            self.activated = True
            self.animation_name = self.keys[1]

    def loop(self):
     
        sprites = self.checkpoint[self.animation_name]
        
        
        sprite_index = (self.animation_count // self.ANIMATION_DELAY) % len(sprites)
        
       
        self.image = sprites[sprite_index]
        self.animation_count += 1

       
        if self.activated and self.animation_name == self.keys[1]:
          
            if self.animation_count // self.ANIMATION_DELAY >= len(sprites):
                self.animation_name = self.keys[2]
                self.animation_count = 0

        # 5. Update collision boundaries
        self.rect = self.image.get_rect(topleft=(self.rect.x, self.rect.y))
        self.mask = pygame.mask.from_surface(self.image)

# Level completion trigger
class End(Object):
    ANIMATION_DELAY = 3

    def __init__(self, x, y, width, height):
        super().__init__(x, y, width, height, "end")
        self.end = load_sprite_sheets_3("Items", "Checkpoints", "End", width, height)
        self.image = self.end["End (Idle)"][0]
        self.mask = pygame.mask.from_surface(self.image)
        self.animation_count = 0
        self.animation_name = "End (Idle)"
        self.activated = False

    def activate(self):
        if not self.activated:
            self.activated = True
            self.animation_name = "End (Pressed) (64x64)"

    def loop(self):
        sprites = self.end[self.animation_name]
        sprite_index = (self.animation_count //
                        self.ANIMATION_DELAY) % len(sprites)
        self.image = sprites[sprite_index]
        self.animation_count += 1
        self.rect = self.image.get_rect(topleft=(self.rect.x, self.rect.y))
        self.mask = pygame.mask.from_surface(self.image)

# Collectibles that dynamically alter player stats or health based on the Fruit type dictionary
class Fruit(Object):
    """Collectible item that applies a stat effect (heal, damage, speed, size) when touched."""
    ANIMATION_DELAY = 5
    
    EFFECTS = {
        "Apple":      (20, 0,  0,    0,   0),   
        "Strawberry": (30, 0,  0,    0,   0),   
        "Kiwi":       (0,  20, 0,    0,   0),   
        "Pineapple":  (0,  15, 0,    0,   0),   
        "Orange":     (0,  0,  3,    0,   300), 
        "Bananas":    (0,  0,  2,    0,   300), 
        "Cherries":   (0,  0,  0,   -1,   300), 
        "Melon":      (10, 0,  0,    1,   300), 
    }

    def __init__(self, x, y, fruit_type):
        super().__init__(x, y, 32 * 2, 32 * 2, "fruit")
        self.fruit_type = fruit_type
        self.sprites = load_sprite_sheets("Items", "Fruits", 32, 32)
        self.collected_sprites = self.sprites["Collected"]
        self.fruit_sprites = self.sprites[fruit_type]
        self.image = self.fruit_sprites[0]
        self.mask = pygame.mask.from_surface(self.image)
        self.animation_count = 0
        self.collected = False
        self.collect_count = 0
        self.done = False

    def collect(self):
        if not self.collected:
            self.collected = True
            self.collect_count = 0

    def loop(self):
        if self.done:
            return

        if self.collected:
            sprite_index = (self.collect_count //
                           self.ANIMATION_DELAY) % len(self.collected_sprites)
            self.image = self.collected_sprites[sprite_index]
            self.collect_count += 1
            if self.collect_count // self.ANIMATION_DELAY >= len(self.collected_sprites):
                self.done = True
        else:
            sprite_index = (self.animation_count //
                           self.ANIMATION_DELAY) % len(self.fruit_sprites)
            self.image = self.fruit_sprites[sprite_index]
            self.animation_count += 1

        self.rect = self.image.get_rect(topleft=(self.rect.x, self.rect.y))
        self.mask = pygame.mask.from_surface(self.image)

    def draw(self, win, offset_x):
        if not self.done:
            win.blit(self.image, (self.rect.x - offset_x, self.rect.y))

# AI character that patrols a set range, jumps randomly, and shoots projectiles
class Enemy(Object):
    """Patrolling AI enemy that shoots projectiles and can be defeated by stomping."""
    def __init__(self, x, y, width, height, patrol_left, patrol_right):
        super().__init__(x, y, width, height, "enemy")
        self.rect = pygame.Rect(x, y, width, height)
        self.x_vel = 2
        self.y_vel = 0
        self.fall_count = 0
        self.gravity = 1
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        self.direction = 1  
        self.on_ground = False
        self.alive = True
        self.death_timer = 0
        self.animation_count = 0

        self.shoot_timer = 0
        self.shoot_interval = 120  
        self.projectiles = []

        self.jump_timer = 0
        self.jump_interval = 180  

        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self._draw_enemy()
        self.mask = pygame.mask.from_surface(self.image)

    # Procedurally draws the enemy model using Pygame shape primitives
    def _draw_enemy(self):
        self.image.fill((0, 0, 0, 0))
        w, h = self.rect.width, self.rect.height
        color = (220, 50, 50) if self.alive else (150, 150, 150)

        pygame.draw.ellipse(self.image, color, (w//4, h//3, w//2, h//2))
        pygame.draw.circle(self.image, color, (w//2, h//4), h//5)
        eye_x = w//2 + (6 if self.direction == 1 else -6)
        pygame.draw.circle(self.image, (255, 255, 255), (eye_x, h//4 - 2), 4)
        pygame.draw.circle(self.image, (0, 0, 0), (eye_x, h//4 - 2), 2)
        leg_offset = int(math.sin(self.animation_count * 0.2) * 5)
        pygame.draw.line(self.image, color, (w//2 - 8, h * 2//3),
                         (w//2 - 8, h - 5 + leg_offset), 4)
        pygame.draw.line(self.image, color, (w//2 + 8, h * 2//3),
                         (w//2 + 8, h - 5 - leg_offset), 4)

    # Generates a bullet projectile traveling in the enemy's facing direction
    def shoot(self):
        proj_x = self.rect.right if self.direction == 1 else self.rect.left
        proj_y = self.rect.centery
        self.projectiles.append({
            "rect": pygame.Rect(proj_x, proj_y, 10, 10),
            "vel": 5 * self.direction,
            "alive": True
        })

    def jump(self):
        if self.on_ground:
            self.y_vel = -10

    def die(self):
        self.alive = False
        self.death_timer = 30
        self.x_vel = 0
        self._draw_enemy()
        self.mask = pygame.mask.from_surface(self.image)

    # Enemy logic loop handling patrol routes, physics, and combat actions
    def loop(self, objects, player):
        if not self.alive:
            self.death_timer -= 1
            return

        self.animation_count += 1
        self.on_ground = False

        self.rect.x += self.x_vel * self.direction
        if self.rect.left <= self.patrol_left:
            self.direction = 1
        if self.rect.right >= self.patrol_right:
            self.direction = -1

        self.fall_count += 1
        self.y_vel += min(1, (self.fall_count / 60) * self.gravity)
        self.rect.y += int(self.y_vel)

        for obj in objects:
            if obj.name in ("enemy", "fire", "fruit", "box"):
                continue
            if pygame.sprite.collide_mask(self, obj):
                if self.y_vel > 0:
                    self.rect.bottom = obj.rect.top
                    self.y_vel = 0
                    self.fall_count = 0
                    self.on_ground = True
                elif self.y_vel < 0:
                    self.rect.top = obj.rect.bottom
                    self.y_vel = 0

        self.shoot_timer += 1
        if self.shoot_timer >= self.shoot_interval:
            self.shoot_timer = 0
            self.shoot()

        self.jump_timer += 1
        if self.jump_timer >= self.jump_interval:
            self.jump_timer = 0
            self.jump()

        # Moves bullets and checks for collisions with screen edges or the player
        for proj in self.projectiles:
            if proj["alive"]:
                proj["rect"].x += proj["vel"]
                if proj["rect"].x < -100 or proj["rect"].x > WIDTH * 10:
                    proj["alive"] = False
                if proj["rect"].colliderect(player.rect):
                    proj["alive"] = False
                    if not player.hit:
                        player.make_hit()
                        player.take_damage(10)

        self.projectiles = [p for p in self.projectiles if p["alive"]]

        self._draw_enemy()
        self.mask = pygame.mask.from_surface(self.image)

    def draw(self, win, offset_x):
        if not self.alive and self.death_timer <= 0:
            return
        win.blit(self.image, (self.rect.x - offset_x, self.rect.y))

        for proj in self.projectiles:
            pygame.draw.circle(win, (255, 150, 0),
                (proj["rect"].centerx - offset_x, proj["rect"].centery), 6)
            pygame.draw.circle(win, (255, 255, 0),
                (proj["rect"].centerx - offset_x, proj["rect"].centery), 3)

# Tiling function to map a small background image repeatedly across the game window
def get_background(name):
    image = pygame.image.load(join("assets", "Background", name))
    _, _, width,height = image.get_rect()
    tiles = []

    for i in range(WIDTH // width + 1):
        for j in range(HEIGHT // height + 1):
            pos = (i * width, j * height)
            tiles.append(pos)

    return tiles, image

# Main rendering loop to blit all objects and the player onto the camera view
def draw(window, background, bg_image, player, objects, offset_x):
    for tile in background:
        window.blit(bg_image, tile)


    for obj in objects:
        obj.draw(window, offset_x)

    player.draw(window, offset_x)

# Detects and resolves Y-axis collisions between the player and terrain
def handle_vertical_collision(player, objects, dy):
    collided_objects = []
    for obj in objects:
        if pygame.sprite.collide_mask(player, obj):
            if dy > 0:
                player.rect.bottom = obj.rect.top
                player.landed()
            elif dy < 0:
                player.rect.top = obj.rect.bottom + 1
                player.hithead()
            collided_objects.append(obj)
    return collided_objects

# Looks ahead linearly for horizontal collisions to prevent clipping into walls
def collide(player, objects, dx):
    player.move(dx, 0)
    player.update()
    collided_object = None
    for obj in objects:
        if pygame.sprite.collide_mask(player, obj):
            collided_object = obj
            break
    player.move(-dx, 0)
    player.update()
    return collided_object

# Reads keyboard input, calculates horizontal movement, and handles damage from fire traps
def handle_move(player, objects, sounds):
    keys = pygame.key.get_pressed()
    player.x_vel = 0

    vel = PLAYER_VEL
    if player.speed_boost > 0:
        vel = PLAYER_VEL + 3
    if player.size_change == -1:
        vel = PLAYER_VEL - 1  
    if player.size_change == 1:
        vel = PLAYER_VEL + 1  

    collide_left = collide(player, objects, -vel * 2)
    collide_right = collide(player, objects, vel * 2)

    if keys[pygame.K_LEFT]:
        if not collide_left:
            player.move_left(vel)
        elif collide_left.name == "box":
            player.move_left(vel)
            collide_left.push(-1)

    if keys[pygame.K_RIGHT]:
        if not collide_right:
            player.move_right(vel)
        elif collide_right.name == "box":
            player.move_right(vel)
            collide_right.push(1)

    vertical_collide = handle_vertical_collision(player, objects, player.y_vel)
    to_check = [collide_left, collide_right, *vertical_collide]
    for obj in to_check:
        if obj and obj.name == "fire":
            if not player.hit: 
                sounds["damage"].play()
            player.make_hit()
            player.take_damage(1)

# Renders a full-screen overlay for end-of-level progression
def draw_win_screen(window, current_level):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    window.blit(overlay, (0, 0))

    font_big = pygame.font.SysFont("Arial", 80, bold=True)
    font_small = pygame.font.SysFont("Arial", 40)

    title = font_big.render(f"Level {current_level} Complete!", True, (255, 215, 0))
    button = font_small.render("Click to Continue", True, (255, 255, 255))

    window.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 100))
    window.blit(button, (WIDTH // 2 - button.get_width() // 2, HEIGHT // 2 + 50))

    pygame.display.update()

# Displays player health statistics
def draw_health_bar(window, player):
    max_health = 100
    bar_width = 200
    bar_height = 20
    bar_x = 20
    bar_y = 20
    heart_size = 30
    font_effect = pygame.font.SysFont("Arial", 14, bold=True)
    # === RENDER POWER-UP AND STATUS TEXT OVERLAYS ===
    if player.speed_boost > 0:
        txt = font_effect.render("SPEED BOOST!", True, (255, 165, 0))
        window.blit(txt, (bar_x, bar_y + 30))
    if player.size_change == -1:
        txt = font_effect.render("SHRUNK!", True, (100, 200, 255))
        window.blit(txt, (bar_x, bar_y + 30))
    if player.size_change == 1:
        txt = font_effect.render("GROWN!", True, (100, 255, 100))
        window.blit(txt, (bar_x, bar_y + 30))

    # === DRAW HEALTH BAR INTERFACE ===
    # Background bar (dark red)
    pygame.draw.rect(window, (80, 0, 0), (bar_x, bar_y, bar_width, bar_height), border_radius=5)
    
    # Current health overlay (bright red, scaled dynamically)
    health_width = int((player.health / max_health) * bar_width)
    pygame.draw.rect(window, (220, 50, 50), (bar_x, bar_y, health_width, bar_height), border_radius=5)
    
    # Outer white border
    pygame.draw.rect(window, (255, 255, 255), (bar_x, bar_y, bar_width, bar_height), 2, border_radius=5)

    # Numerical health text centered inside the bar
    font = pygame.font.SysFont("Arial", 14, bold=True)
    health_text = font.render(f"{player.health}/{max_health}", True, (255, 255, 255))
    window.blit(health_text, (bar_x + bar_width // 2 - health_text.get_width() // 2, bar_y + 2))

    # === DRAW PLAYER LIVES AS HEART ICONS ===
    heart_x = bar_x + bar_width + 10
    for i in range(player.lives):
        pygame.draw.polygon(window, (255, 50, 100), [
            (heart_x + heart_size // 2, bar_y + heart_size - 5),
            (heart_x, bar_y + heart_size // 3),
            (heart_x + heart_size // 4, bar_y),
            (heart_x + heart_size // 2, bar_y + heart_size // 4),
            (heart_x + heart_size * 3 // 4, bar_y),
            (heart_x + heart_size, bar_y + heart_size // 3),
        ])
        heart_x += heart_size + 5
   

def draw_effect_notification(window, player):
    """Displays fading announcements for power-ups or item pickups on-screen."""
    if not hasattr(player, 'effect_message') or player.effect_timer <= 0:
        return
    
    # Handle transparency fade calculation based on remaining timer frames
    alpha = min(255, player.effect_timer * 5)
    font = pygame.font.SysFont("Arial", 28, bold=True)
    color = player.effect_color if hasattr(player, 'effect_color') else (255, 255, 255)
    
    # Render text with drop-shadow element for better visibility
    text = font.render(player.effect_message, True, color)
    shadow = font.render(player.effect_message, True, (0, 0, 0))
    window.blit(shadow, (WIDTH // 2 - text.get_width() // 2 + 2, 72))
    window.blit(text, (WIDTH // 2 - text.get_width() // 2, 70))
    
    player.effect_timer -= 1


def game_over_screen(window, sounds=None):
    """Halts the main game loop to present the game over screen, options, and play death audio."""
    clock = pygame.time.Clock()
    background, bg_image = get_background("Brown.png")
    bg_offset = 0

    if sounds is None:
        sounds = create_sounds()
    sounds["death"].play()

    run = True
    while run:
        clock.tick(FPS)
        bg_offset = (bg_offset + 1) % 64

        # Menu navigation and action events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse = pygame.mouse.get_pos()

                retry_btn = pygame.Rect(WIDTH // 2 - 100, 480, 200, 50)
                menu_btn  = pygame.Rect(WIDTH // 2 - 100, 550, 200, 50)
                quit_btn  = pygame.Rect(WIDTH // 2 - 100, 620, 200, 50)

                if retry_btn.collidepoint(mouse):
                    main(window)
                    return
                if menu_btn.collidepoint(mouse):
                    main_menu(window)
                    return
                if quit_btn.collidepoint(mouse):
                    pygame.quit()
                    quit()

        # Render scrolling backdrop
        bg_w = bg_image.get_width()
        bg_h = bg_image.get_height()
        offset = bg_offset % bg_w
        for y in range(0, HEIGHT, bg_h):
            for x in range(-offset, WIDTH + bg_w, bg_w):
                window.blit(bg_image, (x, y))

        # Semi-transparent dark overlay to pop text graphics
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        window.blit(overlay, (0, 0))

        font_big   = pygame.font.SysFont("Arial", 90, bold=True)
        font_small = pygame.font.SysFont("Arial", 30)
        font_btn   = pygame.font.SysFont("Arial", 28, bold=True)

        # Title headers
        title  = font_big.render("GAME OVER", True, (220, 50, 50))
        shadow = font_big.render("GAME OVER", True, (100, 0, 0))
        window.blit(shadow, (WIDTH // 2 - title.get_width() // 2 + 3, 253))
        window.blit(title,  (WIDTH // 2 - title.get_width() // 2, 250))

        sub = font_small.render("You ran out of lives!", True, (200, 200, 200))
        window.blit(sub, (WIDTH // 2 - sub.get_width() // 2, 380))

        # Dynamic color states based on mouse position (Hover state engine)
        mouse = pygame.mouse.get_pos()
        btn_data = [
            (pygame.Rect(WIDTH // 2 - 100, 480, 200, 50), "Retry",     (50, 180, 50),  (30, 140, 30)),
            (pygame.Rect(WIDTH // 2 - 100, 550, 200, 50), "Main Menu",(80, 80, 180),  (50, 50, 140)),
            (pygame.Rect(WIDTH // 2 - 100, 620, 200, 50), "Quit",      (180, 50, 50),  (140, 30, 30)),
        ]

        for btn, label, color, hover_color in btn_data:
            c = hover_color if btn.collidepoint(mouse) else color
            pygame.draw.rect(window, c, btn, border_radius=10)
            pygame.draw.rect(window, (255, 255, 255), btn, 2, border_radius=10)
            text = font_btn.render(label, True, (255, 255, 255))
            window.blit(text, (btn.x + btn.width // 2 - text.get_width() // 2,
                               btn.y + btn.height // 2 - text.get_height() // 2))

        pygame.display.update()


def handle_pause(window, bg_music):
    """Halts gameplay action loops to display a pause menu interface overlay."""
    clock = pygame.time.Clock()
    
    # Darken the background screen visually
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 140))
    window.blit(overlay, (0, 0))

    font_big = pygame.font.SysFont("Arial", 80, bold=True)
    font_btn = pygame.font.SysFont("Arial", 28, bold=True)

    title = font_big.render("GAME PAUSED", True, (255, 215, 0))
    window.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 180))

    button_width = 200
    button_height = 50
    button_x = WIDTH // 2 - button_width // 2

    buttons = {
        "resume": pygame.Rect(button_x, HEIGHT // 2 - 50, button_width, button_height),
        "menu":   pygame.Rect(button_x, HEIGHT // 2 + 20, button_width, button_height),
        "quit":   pygame.Rect(button_x, HEIGHT // 2 + 90, button_width, button_height),
    }

    paused = True
    while paused:
        clock.tick(FPS)
        mouse = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_p, pygame.K_ESCAPE):
                    return "resume"

            if event.type == pygame.MOUSEBUTTONDOWN:
                if buttons["resume"].collidepoint(mouse):
                    return "resume"
                if buttons["menu"].collidepoint(mouse):
                    bg_music.stop()
                    return "menu"
                if buttons["quit"].collidepoint(mouse):
                    pygame.quit()
                    quit()

        # Render active button configurations with hovers
        btn_data = [
            ("resume", "Resume", (50, 180, 50), (30, 140, 30)),
            ("menu",   "Main Menu", (80, 80, 180), (50, 50, 140)),
            ("quit",   "Quit", (180, 50, 50), (140, 30, 30)),
        ]

        for key, label, color, hover_color in btn_data:
            btn = buttons[key]
            c = hover_color if btn.collidepoint(mouse) else color
            pygame.draw.rect(window, c, btn, border_radius=10)
            pygame.draw.rect(window, (255, 255, 255), btn, 2, border_radius=10)
            text = font_btn.render(label, True, (255, 255, 255))
            window.blit(text, (btn.x + btn.width // 2 - text.get_width() // 2,
                               btn.y + btn.height // 2 - text.get_height() // 2))

        pygame.display.update()


def main_menu(window):
    """Initial game setup state controlling preferences, settings panels, and soundtrack looping."""
    clock = pygame.time.Clock()
    background, bg_image = get_background("Brown.png")
    bg_offset = 0
    
    button_width = 200
    button_height = 50
    button_x = WIDTH // 2 - button_width // 2
    
    buttons = {
        "play":     pygame.Rect(button_x, 450, button_width, button_height),
        "settings": pygame.Rect(button_x, 520, button_width, button_height),
        "quit":     pygame.Rect(button_x, 590, button_width, button_height),
    }

    show_settings = False
    music_on = True
    sounds_on = True

    sounds = create_sounds()
    bg_music = create_background_music()
    bg_music.play(-1)

    run = True
    while run:
        clock.tick(FPS)
        bg_offset = (bg_offset + 1) % 64

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse = pygame.mouse.get_pos()

                if show_settings:
                    music_btn = pygame.Rect(WIDTH // 2 - 100, 400, 200, 45)
                    sound_btn = pygame.Rect(WIDTH // 2 - 100, 460, 200, 45)
                    back_btn  = pygame.Rect(WIDTH // 2 - 100, 540, 200, 45)

                    if music_btn.collidepoint(mouse):
                        music_on = not music_on
                        bg_music.play(-1) if music_on else bg_music.stop()

                    if sound_btn.collidepoint(mouse):
                        sounds_on = not sounds_on
                        pygame.mixer.set_num_channels(8 if sounds_on else 0)

                    if back_btn.collidepoint(mouse):
                        show_settings = False

                else:
                    if buttons["play"].collidepoint(mouse):
                        bg_music.stop()
                        main(window)
                        return
                    if buttons["settings"].collidepoint(mouse):
                        show_settings = True
                    if buttons["quit"].collidepoint(mouse):
                        pygame.quit()
                        quit()

            # Hotkey toggle for music
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_m:
                    music_on = not music_on
                    bg_music.play(-1) if music_on else bg_music.stop()

        # Render background frame loops
        bg_w = bg_image.get_width()
        bg_h = bg_image.get_height()
        offset = bg_offset % bg_w

        for y in range(0, HEIGHT, bg_h):
            for x in range(-offset, WIDTH + bg_w, bg_w):
                window.blit(bg_image, (x, y))

        # === OPTIONS / SETTINGS LAYER ===
        if show_settings:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            window.blit(overlay, (0, 0))

            font_title = pygame.font.SysFont("Arial", 50, bold=True)
            font_btn   = pygame.font.SysFont("Arial", 28, bold=True)

            title = font_title.render("Settings", True, (255, 215, 0))
            window.blit(title, (WIDTH // 2 - title.get_width() // 2, 320))

            # Audio switches
            music_btn = pygame.Rect(WIDTH // 2 - 100, 400, 200, 45)
            music_color = (50, 200, 50) if music_on else (200, 50, 50)
            pygame.draw.rect(window, music_color, music_btn, border_radius=8)
            pygame.draw.rect(window, (255, 255, 255), music_btn, 2, border_radius=8)
            music_text = font_btn.render(f"Music: {'ON' if music_on else 'OFF'}", True, (255, 255, 255))
            window.blit(music_text, (WIDTH // 2 - music_text.get_width() // 2, 410))

            sound_btn = pygame.Rect(WIDTH // 2 - 100, 460, 200, 45)
            sound_color = (50, 200, 50) if sounds_on else (200, 50, 50)
            pygame.draw.rect(window, sound_color, sound_btn, border_radius=8)
            pygame.draw.rect(window, (255, 255, 255), sound_btn, 2, border_radius=8)
            sound_text = font_btn.render(f"Sounds: {'ON' if sounds_on else 'OFF'}", True, (255, 255, 255))
            window.blit(sound_text, (WIDTH // 2 - sound_text.get_width() // 2, 470))

            back_btn = pygame.Rect(WIDTH // 2 - 100, 540, 200, 45)
            pygame.draw.rect(window, (80, 80, 180), back_btn, border_radius=8)
            pygame.draw.rect(window, (255, 255, 255), back_btn, 2, border_radius=8)
            back_text = font_btn.render("Back", True, (255, 255, 255))
            window.blit(back_text, (WIDTH // 2 - back_text.get_width() // 2, 550))

        # === CORE LANDING WINDOW ===
        else:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            window.blit(overlay, (0, 0))

            font_title = pygame.font.SysFont("Arial", 90, bold=True)
            font_sub   = pygame.font.SysFont("Arial", 25)
            font_btn   = pygame.font.SysFont("Arial", 28, bold=True)

            title = font_title.render("PLATFORMER", True, (255, 215, 0))
            shadow = font_title.render("PLATFORMER", True, (100, 80, 0))
            window.blit(shadow, (WIDTH // 2 - title.get_width() // 2 + 3, 253))
            window.blit(title,  (WIDTH // 2 - title.get_width() // 2, 250))

            sub = font_sub.render("Use arrow keys to move, SPACE to jump, P to Pause", True, (200, 200, 200))
            window.blit(sub, (WIDTH // 2 - sub.get_width() // 2, 370))

            # Menu navigation buttons setup
            mouse = pygame.mouse.get_pos()
            btn_data = [
                ("play",     "Play",     (50, 180, 50),  (30, 140, 30)),
                ("settings", "Settings", (80, 80, 180),  (50, 50, 140)),
                ("quit",     "Quit",     (180, 50, 50),  (140, 30, 30)),
            ]

            for key, label, color, hover_color in btn_data:
                btn = buttons[key]
                c = hover_color if btn.collidepoint(mouse) else color
                pygame.draw.rect(window, c, btn, border_radius=10)
                pygame.draw.rect(window, (255, 255, 255), btn, 2, border_radius=10)
                text = font_btn.render(label, True, (255, 255, 255))
                window.blit(text, (btn.x + btn.width // 2 - text.get_width() // 2,
                                   btn.y + btn.height // 2 - text.get_height() // 2))

            hint = font_sub.render("Press M to toggle music", True, (150, 150, 150))
            window.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 660))

        pygame.display.update()


def main(window, current_level=1):
    """The foundational gameplay state managing level design, asset spawns, physics loops, and game logic rules."""
    clock = pygame.time.Clock()
    sounds = create_sounds()
    bg_music = create_background_music()
    bg_music.play(-1)  
    background, bg_image = get_background("Brown.png")
    block_size = 96

    # Instantiate the interactive character and structural hazards (Fires)
    player = Player(100, 100, 50, 50)
    fire1 = Fire(300, HEIGHT - block_size - 255, 16, 32)
    fire1.on()

    fire2 = Fire(11.5 * block_size, HEIGHT - block_size * 4 - 64, 16, 32)
    fire2.on()

    fire3 = Fire(23.7 * block_size, HEIGHT - block_size * 1 - 64, 16, 32)
    fire3.on()

    fire4 = Fire(25.7 * block_size, HEIGHT - block_size * 8 - 64, 16, 32)
    fire4.on()

    fire5 = Fire(42 * block_size, HEIGHT - block_size * 1 - 64, 16, 32)
    fire5.on()

    # Instantiate collectible reward items
    fruits = [
        Fruit(2 * block_size, HEIGHT - block_size * 4 - 67, "Apple"),
        Fruit(11 * block_size, HEIGHT - block_size * 4 - 64, "Strawberry"),
        Fruit(16 * block_size, HEIGHT - block_size * 1 - 64, "Orange"),
        Fruit(19 * block_size, HEIGHT - block_size * 3 - 64, "Kiwi"),
        Fruit(24 * block_size, HEIGHT - block_size * 4 - 64, "Bananas"),
        Fruit(27 * block_size, HEIGHT - block_size * 6 - 64, "Melon"),
        Fruit(32 * block_size, HEIGHT - block_size * 3 - 64, "Cherries"),
        Fruit(35 * block_size, HEIGHT - block_size * 5 - 64, "Pineapple"),
        Fruit(38 * block_size, HEIGHT - block_size * 3 - 64, "Apple"),
        Fruit(46 * block_size, HEIGHT - block_size * 6 - 64, "Strawberry"),
    ]
   
    # Instantiate roaming enemy objects
    enemies = [
        Enemy(6 * block_size, HEIGHT - block_size * 2 - 48, 48, 48, 5 * block_size, 8 * block_size),
        Enemy(11 * block_size, HEIGHT - block_size * 5 - 48, 48, 48, 10 * block_size, 13 * block_size),
        Enemy(24 * block_size, HEIGHT - block_size * 5 - 48, 48, 48, 23 * block_size, 27 * block_size),
        Enemy(35 * block_size, HEIGHT - block_size * 6 - 48, 48, 48, 34 * block_size, 37 * block_size),
        Enemy(43 * block_size, HEIGHT - block_size * 2 - 48, 48, 48, 42 * block_size, 46 * block_size),
    ]
   
    # Create interactive milestone flags
    start_flag = Start(25, HEIGHT - block_size * 5.294, 64, 64) 
    checkpoint1 = Checkpoint(15 * block_size, HEIGHT - block_size * 2.3, 64, 64)
    checkpoint2 = Checkpoint(32 * block_size, HEIGHT - block_size * 4.294, 64, 64)
    end_flag = End(50 * block_size, HEIGHT - block_size * 2.294, 64, 64)

    start_flag.activate()  

    # Build map geometry containing terrain segments and barriers
    objects = [
        # === LEFT BARRIER (invisible wall) ===
        Block(-1 * block_size, HEIGHT - block_size * 10, block_size),
        Block(-1 * block_size, HEIGHT - block_size * 9, block_size),
        Block(-1 * block_size, HEIGHT - block_size * 8, block_size),
        Block(-1 * block_size, HEIGHT - block_size * 7, block_size),
        Block(-1 * block_size, HEIGHT - block_size * 6, block_size),
        Block(-1 * block_size, HEIGHT - block_size * 5, block_size),
        Block(-1 * block_size, HEIGHT - block_size * 4, block_size),
        Block(-1 * block_size, HEIGHT - block_size * 3, block_size),
        Block(-1 * block_size, HEIGHT - block_size * 2, block_size),
        Block(-1 * block_size, HEIGHT - block_size * 1, block_size),

        # === SECTION 1: LEFT STEPS ===
        Block(0 * block_size, HEIGHT - block_size * 4, block_size),
        Block(1 * block_size, HEIGHT - block_size * 4, block_size),
        Block(2 * block_size, HEIGHT - block_size * 3, block_size),
        Block(3 * block_size, HEIGHT - block_size * 3, block_size),
        Block(4 * block_size, HEIGHT - block_size * 2, block_size),
        Block(5 * block_size, HEIGHT - block_size * 2, block_size),
        Block(6 * block_size, HEIGHT - block_size * 1, block_size),
        Block(7 * block_size, HEIGHT - block_size * 1, block_size),

        # === SECTION 2: FLAT + PLATFORMS ===
        Block(10 * block_size, HEIGHT - block_size * 1, block_size),
        Block(11 * block_size, HEIGHT - block_size * 1, block_size),
        Block(12 * block_size, HEIGHT - block_size * 1, block_size),
        Block(10 * block_size, HEIGHT - block_size * 4, block_size),
        Block(11 * block_size, HEIGHT - block_size * 4, block_size),
        Block(12 * block_size, HEIGHT - block_size * 4, block_size),

        # === SECTION 3: STEPS UP ===
        Block(15 * block_size, HEIGHT - block_size * 1, block_size),
        Block(16 * block_size, HEIGHT - block_size * 1, block_size),
        Block(17 * block_size, HEIGHT - block_size * 2, block_size),
        Block(18 * block_size, HEIGHT - block_size * 2, block_size),
        Block(19 * block_size, HEIGHT - block_size * 3, block_size),
        Block(20 * block_size, HEIGHT - block_size * 3, block_size),
        Block(18 * block_size, HEIGHT - block_size * 5, block_size),
        Block(19 * block_size, HEIGHT - block_size * 5, block_size),
        Block(20 * block_size, HEIGHT - block_size * 5, block_size),

        # === SECTION 4: LONG FLAT + STAGGERED PLATFORMS ===
        *[Block(i * block_size, HEIGHT - block_size * 1, block_size) for i in range(23, 30)],
        Block(24 * block_size, HEIGHT - block_size * 4, block_size),
        Block(25 * block_size, HEIGHT - block_size * 4, block_size),
        Block(27 * block_size, HEIGHT - block_size * 6, block_size),
        Block(28 * block_size, HEIGHT - block_size * 6, block_size),
        Block(25 * block_size, HEIGHT - block_size * 8, block_size),
        Block(26 * block_size, HEIGHT - block_size * 8, block_size),

        # === SECTION 5: FLOATING ONLY ===
        Block(32 * block_size, HEIGHT - block_size * 3, block_size),
        Block(33 * block_size, HEIGHT - block_size * 3, block_size),
        Block(35 * block_size, HEIGHT - block_size * 5, block_size),
        Block(36 * block_size, HEIGHT - block_size * 5, block_size),
        Block(38 * block_size, HEIGHT - block_size * 3, block_size),
        Block(39 * block_size, HEIGHT - block_size * 3, block_size),

        # === SECTION 6: FINAL STRETCH ===
        *[Block(i * block_size, HEIGHT - block_size * 1, block_size) for i in range(42, 52)],
        Block(43 * block_size, HEIGHT - block_size * 4, block_size),
        Block(44 * block_size, HEIGHT - block_size * 4, block_size),
        Block(46 * block_size, HEIGHT - block_size * 6, block_size),
        Block(47 * block_size, HEIGHT - block_size * 6, block_size),
        Block(49 * block_size, HEIGHT - block_size * 4, block_size),
        Block(50 * block_size, HEIGHT - block_size * 4, block_size),

        # === RIGHT BARRIER ===
        Block(52 * block_size, HEIGHT - block_size * 10, block_size),
        Block(52 * block_size, HEIGHT - block_size * 9, block_size),
        Block(52 * block_size, HEIGHT - block_size * 8, block_size),
        Block(52 * block_size, HEIGHT - block_size * 7, block_size),
        Block(52 * block_size, HEIGHT - block_size * 6, block_size),
        Block(52 * block_size, HEIGHT - block_size * 5, block_size),
        Block(52 * block_size, HEIGHT - block_size * 4, block_size),
        Block(52 * block_size, HEIGHT - block_size * 3, block_size),
        Block(52 * block_size, HEIGHT - block_size * 2, block_size),
        Block(52 * block_size, HEIGHT - block_size * 1, block_size),
        
        # Hazard attachments
        fire1, fire2, fire3, fire4, fire5,
    ]

    level_complete = False
    win_timer = 0
    offset_x = 0
    scroll_area_width = 200

    run = True
    while run:
        clock.tick(FPS)

        # === INPUT / KEYBOARD HANDLING ===
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                break
    
            if event.type == pygame.KEYDOWN:  
                # Jump and double-jump engine
                if event.key == pygame.K_SPACE and player.jump_count < 2:
                    if not player.respawning and not player.disappearing:
                        if player.jump_count == 0:
                            sounds["jump"].play()
                        else:
                            sounds["double_jump"].play()
                        player.jump()
                
                # In-game audio mute toggle
                if event.key == pygame.K_m:
                    if pygame.mixer.get_busy():
                        bg_music.stop()
                    else:
                        bg_music.play(-1)

                # Trigger Pause Menu on 'P' or 'ESCAPE'
                if event.key in (pygame.K_p, pygame.K_ESCAPE) and not level_complete:
                    action = handle_pause(window, bg_music)
                    if action == "menu":
                        main_menu(window)
                        return

            # Move to next phase if level is won
            if level_complete:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if current_level < 3:
                        main(window, current_level + 1)
                    else:
                        bg_music.stop()
                        main_menu(window) # Return back to title screen when game is finished
                    return

        # === CORE GAMEPLAY ACTIONS ===
        if not level_complete:
            # Drop/Void death check
            if player.rect.top > HEIGHT and not player.disappearing:
                player.start_disappear()
                sounds["death"].play()

            # Disappearing/Respawn lifecycle tracker
            if player.disappearing:
                if player.disappear_count // player.ANIMATION_DELAY >= len(player.disappear_sprites):
                    player.respawn()
                    offset_x = player.spawn_x - WIDTH // 2

            # Flag checkpoints processing
            for obj in [checkpoint1, checkpoint2]:
                if obj.mask and player.mask and pygame.sprite.collide_mask(player, obj):
                    obj.activate()
                    player.spawn_x = obj.rect.x
                    player.spawn_y = obj.rect.y - player.rect.height - 10

            # Fruit collision engine
            for fruit in fruits:
                if not fruit.collected and fruit.mask and player.mask:
                    if pygame.sprite.collide_mask(player, fruit):
                        fruit.collect()
                        player.apply_fruit(fruit.fruit_type)

            # Animate active fruits
            for fruit in fruits:
                fruit.loop()

            # End line/Goal post processing
            if end_flag.mask and player.mask and pygame.sprite.collide_mask(player, end_flag):
                end_flag.activate()
                level_complete = True
                sounds["win"].play()

        # Update entity loop states
        player.loop(FPS)
        fire1.loop()
        fire2.loop()
        fire3.loop()
        fire4.loop()
        fire5.loop()    
        start_flag.loop()
        checkpoint1.loop()
        checkpoint2.loop()
        end_flag.loop()

        # Route to death state if player has zero health/lives
        if player.game_over:
            game_over_screen(window, sounds)
            return

        # Play impact audio upon ground connection
        if player.just_landed:
            sounds["land"].play()
            player.just_landed = False  

        # Process movement physics if character is alive
        if not player.disappearing and not player.respawning:
            handle_move(player, objects, sounds)

        # AI tracking processing for opponents
        for enemy in enemies:
            enemy.loop(objects, player)

            # Combat calculations (Stomping vs getting hit)
            if enemy.alive and player.mask and enemy.mask:
                if pygame.sprite.collide_mask(player, enemy):
                    if player.y_vel > 3 and player.rect.bottom <= enemy.rect.centery:
                        enemy.die()
                        player.y_vel = -8  
                        sounds["collect"].play()
                    elif not player.hit:
                        player.make_hit()
                        player.take_damage(15)
                        sounds["damage"].play()

        # === WINDOW DRAWING AND BLITTING PROCEDURES ===
        draw(window, background, bg_image, player, objects, offset_x)

        start_flag.draw(window, offset_x)
        checkpoint1.draw(window, offset_x)
        checkpoint2.draw(window, offset_x)
        end_flag.draw(window, offset_x)
        
        # Draw fruits
        for fruit in fruits:
            fruit.draw(window, offset_x)
                    
        for enemy in enemies:
            enemy.draw(window, offset_x)

        if level_complete:
            draw_win_screen(window, current_level)

        draw_health_bar(window, player)
        draw_effect_notification(window, player)

        pygame.display.update()

        # === DYNAMIC CAMERA SCROLLING CONTROL ===
        if ((player.rect.right - offset_x >= WIDTH - scroll_area_width) and player.x_vel > 0) or (
            (player.rect.left - offset_x <= scroll_area_width) and player.x_vel < 0):
            offset_x += player.x_vel

    pygame.quit()
    quit()


if __name__ == "__main__":
    main_menu(window)