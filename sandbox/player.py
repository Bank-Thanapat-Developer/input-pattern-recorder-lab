from __future__ import annotations

import pygame


class Player:
    """Tiny runner player controlled only by internal key methods."""

    def __init__(self, ground_y: int) -> None:
        self.width = 44
        self.height = 64
        self.x = 120
        self.ground_y = ground_y
        self.y = ground_y - self.height
        self.velocity_y = 0.0
        self.gravity = 1800.0
        self.jump_speed = -720.0
        self.is_sliding = False
        self.is_jumping = False
        self.held_keys: set[str] = set()

    def on_key_down(self, key: str) -> None:
        self.held_keys.add(key)

        if key == "SPACE" and self.on_ground():
            self.velocity_y = self.jump_speed
            self.is_jumping = True

        if key == "DOWN" and self.on_ground():
            self.is_sliding = True

    def on_key_up(self, key: str) -> None:
        self.held_keys.discard(key)

        if key == "DOWN":
            self.is_sliding = False

    def update(self, dt: float) -> None:
        self.velocity_y += self.gravity * dt
        self.y += self.velocity_y * dt

        floor_y = self.ground_y - self.current_height()
        if self.y >= floor_y:
            self.y = floor_y
            self.velocity_y = 0.0
            self.is_jumping = False

    def current_height(self) -> int:
        return 34 if self.is_sliding else self.height

    def on_ground(self) -> bool:
        return abs(self.y - (self.ground_y - self.current_height())) < 0.5

    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x, int(self.y), self.width, self.current_height())

    def draw(self, surface: pygame.Surface) -> None:
        body_color = (65, 137, 230) if not self.is_sliding else (42, 176, 130)
        pygame.draw.rect(surface, body_color, self.rect(), border_radius=6)
        pygame.draw.rect(surface, (23, 38, 59), self.rect(), width=2, border_radius=6)
