import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 800, 600
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BROWN = (139, 69, 19)
DARK_BROWN = (101, 67, 33)
RED = (255, 0, 0)
GREEN = (34, 139, 34)
BLUE = (135, 206, 235)

# Game variables
GRAVITY = 0.8
JUMP_STRENGTH = -15
MOVE_SPEED = 5

class Horse(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 40), pygame.SRCALPHA)
        self.draw_horse()
        self.rect = self.image.get_rect()
        self.rect.x = 100
        self.rect.y = HEIGHT - 100
        self.vel_y = 0
        self.vel_x = 0
        self.on_ground = False
        
    def draw_horse(self):
        # Body
        pygame.draw.ellipse(self.image, BROWN, (10, 15, 35, 20))
        # Head
        pygame.draw.ellipse(self.image, BROWN, (35, 8, 15, 12))
        # Legs
        pygame.draw.rect(self.image, DARK_BROWN, (15, 30, 4, 10))
        pygame.draw.rect(self.image, DARK_BROWN, (25, 30, 4, 10))
        pygame.draw.rect(self.image, DARK_BROWN, (32, 30, 4, 10))
        # Mane
        pygame.draw.polygon(self.image, DARK_BROWN, [(35, 8), (30, 5), (35, 12)])
        # Eye
        pygame.draw.circle(self.image, BLACK, (43, 12), 2)
        # Tail
        pygame.draw.polygon(self.image, DARK_BROWN, [(12, 25), (5, 30), (10, 28)])
        
    def update(self, platforms):
        # Get keys
        keys = pygame.key.get_pressed()
        
        # Horizontal movement
        self.vel_x = 0
        if keys[pygame.K_a]:
            self.vel_x = -MOVE_SPEED
        if keys[pygame.K_d]:
            self.vel_x = MOVE_SPEED
            
        self.rect.x += self.vel_x
        
        # Keep horse on screen horizontally
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
        
        # Gravity
        self.vel_y += GRAVITY
        self.rect.y += self.vel_y
        
        # Check collision with platforms
        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                # Landing on top
                if self.vel_y > 0 and self.rect.bottom <= platform.rect.top + 20:
                    self.rect.bottom = platform.rect.top
                    self.vel_y = 0
                    self.on_ground = True
                # Hit from below
                elif self.vel_y < 0 and self.rect.top >= platform.rect.bottom - 20:
                    self.rect.top = platform.rect.bottom
                    self.vel_y = 0
        
        # Bottom boundary
        if self.rect.bottom >= HEIGHT:
            self.rect.bottom = HEIGHT
            self.vel_y = 0
            self.on_ground = True
            
    def jump(self):
        if self.on_ground:
            self.vel_y = JUMP_STRENGTH

class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height):
        super().__init__()
        self.image = pygame.Surface((width, height))
        self.image.fill(GREEN)
        pygame.draw.rect(self.image, DARK_BROWN, (0, 0, width, height), 2)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class Apple(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.circle(self.image, RED, (10, 10), 10)
        pygame.draw.rect(self.image, DARK_BROWN, (9, 0, 2, 5))
        pygame.draw.polygon(self.image, GREEN, [(12, 2), (18, 5), (15, 8)])
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Horse Parkour - Collect Apples!")
    clock = pygame.time.Clock()
    
    # Create sprite groups
    all_sprites = pygame.sprite.Group()
    platforms = pygame.sprite.Group()
    apples = pygame.sprite.Group()
    
    # Create horse
    horse = Horse()
    all_sprites.add(horse)
    
    # Create platforms (stairs going upward)
    platform_data = [
        (0, HEIGHT - 50, 200, 20),
        (250, HEIGHT - 120, 150, 20),
        (500, HEIGHT - 190, 150, 20),
        (300, HEIGHT - 260, 150, 20),
        (550, HEIGHT - 330, 150, 20),
        (200, HEIGHT - 400, 150, 20),
        (450, HEIGHT - 470, 150, 20),
        (100, HEIGHT - 540, 200, 20),
    ]
    
    for data in platform_data:
        platform = Platform(*data)
        platforms.add(platform)
        all_sprites.add(platform)
    
    # Create apples on platforms
    apple_positions = [
        (300, HEIGHT - 150),
        (550, HEIGHT - 220),
        (350, HEIGHT - 290),
        (600, HEIGHT - 360),
        (250, HEIGHT - 430),
        (500, HEIGHT - 500),
        (150, HEIGHT - 570),
    ]
    
    for pos in apple_positions:
        apple = Apple(*pos)
        apples.add(apple)
        all_sprites.add(apple)
    
    score = 0
    font = pygame.font.Font(None, 36)
    
    # Timer variables
    start_time = pygame.time.get_ticks()
    game_completed = False
    completion_time = 0
    
    running = True
    while running:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_w:
                    horse.jump()
        
        # Update
        horse.update(platforms)
        
        # Check apple collection
        collected = pygame.sprite.spritecollide(horse, apples, True)
        score += len(collected)
        
        # Check if game completed
        if score >= len(apple_positions) and not game_completed:
            game_completed = True
            completion_time = (pygame.time.get_ticks() - start_time) / 1000  # Convert to seconds
        
        # Draw
        screen.fill(BLUE)
        all_sprites.draw(screen)
        
        # Draw score
        score_text = font.render(f"Apples: {score}", True, BLACK)
        screen.blit(score_text, (10, 10))
        
        # Draw timer
        if not game_completed:
            elapsed_time = (pygame.time.get_ticks() - start_time) / 1000
            timer_text = font.render(f"Time: {elapsed_time:.2f}s", True, BLACK)
            screen.blit(timer_text, (10, 50))
        
        # Draw controls
        controls_font = pygame.font.Font(None, 24)
        controls_text = controls_font.render("W/Space: Jump | A: Left | D: Right", True, BLACK)
        screen.blit(controls_text, (WIDTH - 350, 10))
        
        # Win condition
        if game_completed:
            win_text = font.render("You collected all apples!", True, BLACK)
            time_text = font.render(f"Completion Time: {completion_time:.2f}s", True, BLACK)
            screen.blit(win_text, (WIDTH // 2 - 180, HEIGHT // 2 - 20))
            screen.blit(time_text, (WIDTH // 2 - 180, HEIGHT // 2 + 20))
        
        pygame.display.flip()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()