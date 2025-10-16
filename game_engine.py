import pygame
import time
import os
from .paddle import Paddle
from .ball import Ball

WHITE = (255, 255, 255)

class GameEngine:
    def __init__(self, width, height):
        pygame.mixer.init()  # Initialize sound system

        self.width = width
        self.height = height
        self.paddle_width = 10
        self.paddle_height = 100

        # Initialize paddles and ball
        self.player = Paddle(10, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ai = Paddle(width - 20, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ball = Ball(width // 2, height // 2, 7, 7, width, height)

        # Scores and font
        self.player_score = 0
        self.ai_score = 0
        self.font = pygame.font.SysFont("Arial", 30)

        # Sound loading (safe mode)
        self.load_sounds()

        # Default winning score (Best of 5)
        self.target_score = 5

    def load_sounds(self):
        """Safely load all sound effects."""
        def safe_load(file):
            if os.path.exists(file):
                try:
                    return pygame.mixer.Sound(file)
                except pygame.error:
                    print(f"[Warning] Invalid sound file: {file}")
                    return None
            else:
                print(f"[Warning] Sound not found: {file}")
                return None

        self.paddle_sound = safe_load("paddle_hit.wav")
        self.wall_sound = safe_load("wall_bounce.wav")
        self.score_sound = safe_load("score.wav")

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            self.player.move(-10, self.height)
        if keys[pygame.K_s]:
            self.player.move(10, self.height)

    def update(self):
        # Move the ball
        event = self.ball.move(self.player, self.ai)

        # Play sounds based on event type
        if event == "paddle" and self.paddle_sound:
            self.paddle_sound.play()
        elif event == "wall" and self.wall_sound:
            self.wall_sound.play()

        # Check scoring
        if self.ball.x <= 0:
            self.ai_score += 1
            self.ball.reset(direction=1)
            if self.score_sound:
                self.score_sound.play()

        elif self.ball.x >= self.width:
            self.player_score += 1
            self.ball.reset(direction=-1)
            if self.score_sound:
                self.score_sound.play()

        # AI movement
        self.ai.auto_track(self.ball, self.height)

    def render(self, screen):
        # Draw paddles, ball, and scores
        pygame.draw.rect(screen, WHITE, self.player.rect())
        pygame.draw.rect(screen, WHITE, self.ai.rect())
        pygame.draw.ellipse(screen, WHITE, self.ball.rect())
        pygame.draw.aaline(screen, WHITE, (self.width // 2, 0), (self.width // 2, self.height))

        player_text = self.font.render(str(self.player_score), True, WHITE)
        ai_text = self.font.render(str(self.ai_score), True, WHITE)
        screen.blit(player_text, (self.width // 4, 20))
        screen.blit(ai_text, (self.width * 3 // 4, 20))

    def check_game_over(self, screen):
        """Check if someone reached target score and offer replay options."""
        winner_text = ""
        if self.player_score >= self.target_score:
            winner_text = "Player Wins!"
        elif self.ai_score >= self.target_score:
            winner_text = "AI Wins!"
        else:
            return False

        font = pygame.font.SysFont("Arial", 60, bold=True)
        text = font.render(winner_text, True, (255, 0, 0))
        text_rect = text.get_rect(center=(self.width // 2, self.height // 3))

        # Display winner
        screen.fill((0, 0, 0))
        screen.blit(text, text_rect)

        # Replay options
        options_font = pygame.font.SysFont("Arial", 28)
        options = [
            "Press 3 for Best of 3",
            "Press 5 for Best of 5",
            "Press 7 for Best of 7",
            "Press ESC to Exit"
        ]
        for i, opt in enumerate(options):
            opt_text = options_font.render(opt, True, (255, 255, 255))
            screen.blit(opt_text, (self.width // 2 - 130, self.height // 2 + i * 40))

        pygame.display.flip()

        # Wait for user choice
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        exit()
                    elif event.key in [pygame.K_3, pygame.K_5, pygame.K_7]:
                        self.target_score = int(event.unicode)
                        self.player_score = 0
                        self.ai_score = 0
                        self.ball.reset()
                        waiting = False
                        return False  # Restart the game

        time.sleep(1)
        return True
