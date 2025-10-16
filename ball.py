import pygame
import random

class Ball:
    def __init__(self, x, y, width, height, screen_width, screen_height):
        self.original_x = x
        self.original_y = y
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.velocity_x = random.choice([-5, 5])
        self.velocity_y = random.choice([-3, 3])

    def move(self, player, ai):
        """Move ball and return an event name if something happens."""
        self.x += self.velocity_x
        self.y += self.velocity_y

        event = None  # for sound trigger

        # Bounce on top/bottom
        if self.y <= 0 or self.y + self.height >= self.screen_height:
            self.velocity_y *= -1
            event = "wall"

        # Paddle collisions
        ball_rect = self.rect()
        if ball_rect.colliderect(player.rect()) and self.velocity_x < 0:
            self.velocity_x = abs(self.velocity_x)
            self.x = player.x + player.width
            event = "paddle"

        elif ball_rect.colliderect(ai.rect()) and self.velocity_x > 0:
            self.velocity_x = -abs(self.velocity_x)
            self.x = ai.x - self.width
            event = "paddle"

        return event

    def reset(self, direction=None):
        """Reset ball position and optionally direction."""
        self.x = self.original_x
        self.y = self.original_y

        if direction == 1:
            self.velocity_x = abs(random.choice([4, 5]))
        elif direction == -1:
            self.velocity_x = -abs(random.choice([4, 5]))
        else:
            self.velocity_x *= -1

        self.velocity_y = random.choice([-3, 3])

    def rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

