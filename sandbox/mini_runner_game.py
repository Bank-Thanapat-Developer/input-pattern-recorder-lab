from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import pygame

from recorder.input_recorder import InputRecorder, SUPPORTED_KEYS
from recorder.pattern_file import save_pattern
from replay.pattern_replayer import PatternReplayer
from sandbox.player import Player


class MiniRunnerGame:
    """Small local runner sandbox used for manual play, recording, and replay."""

    def __init__(
        self,
        mode: str,
        duration: float | None = None,
        output_path: Path | None = None,
        pattern: dict[str, Any] | None = None,
    ) -> None:
        self.mode = mode
        self.duration = duration
        self.output_path = output_path
        self.pattern = pattern
        self.width = 900
        self.height = 420
        self.ground_y = 330
        self.running = True
        self.start_time = time.perf_counter()
        self.recorder: InputRecorder | None = None
        self.replayer: PatternReplayer | None = None

    def run(self) -> None:
        pygame.init()
        pygame.display.set_caption("Input Pattern Recorder Lab")
        screen = pygame.display.set_mode((self.width, self.height))
        clock = pygame.time.Clock()
        font = pygame.font.SysFont("consolas", 22)
        small_font = pygame.font.SysFont("consolas", 16)
        player = Player(ground_y=self.ground_y)

        if self.mode == "record":
            self.recorder = InputRecorder()
            self.start_time = self.recorder.start_time

        if self.mode == "replay":
            self.replayer = PatternReplayer.from_pattern(self.pattern or {})
            self.start_time = self.replayer.start_time
            if self.duration is None:
                pattern_duration = float((self.pattern or {}).get("duration", 0.0))
                last_event_time = self.replayer.events[-1]["time"] if self.replayer.events else 0.0
                self.duration = max(pattern_duration, float(last_event_time)) + 1.0

        while self.running:
            dt = clock.tick(60) / 1000.0
            elapsed = time.perf_counter() - self.start_time

            self.handle_events(player)

            if self.replayer is not None:
                self.replayer.update(player)

            player.update(dt)

            if self.duration is not None and elapsed >= self.duration:
                self.running = False

            self.draw(screen, font, small_font, player, elapsed)

        final_duration = time.perf_counter() - self.start_time
        self.finish(final_duration)
        pygame.quit()

    def handle_events(self, player: Player) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                continue

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False
                continue

            if self.mode == "replay":
                # Replay mode deliberately ignores live gameplay keys.
                continue

            if self.recorder is not None:
                self.recorder.handle_event(event)

            self.apply_manual_event(player, event)

    def apply_manual_event(self, player: Player, event: pygame.event.Event) -> None:
        if event.type not in (pygame.KEYDOWN, pygame.KEYUP):
            return

        key_name = SUPPORTED_KEYS.get(event.key)
        if key_name is None:
            return

        if event.type == pygame.KEYDOWN:
            player.on_key_down(key_name)
        else:
            player.on_key_up(key_name)

    def draw(
        self,
        screen: pygame.Surface,
        font: pygame.font.Font,
        small_font: pygame.font.Font,
        player: Player,
        elapsed: float,
    ) -> None:
        screen.fill((246, 247, 242))
        self.draw_background(screen, elapsed)
        player.draw(screen)
        self.draw_hud(screen, font, small_font, elapsed)
        pygame.display.flip()

    def draw_background(self, screen: pygame.Surface, elapsed: float) -> None:
        pygame.draw.line(screen, (35, 47, 62), (0, self.ground_y), (self.width, self.ground_y), 4)
        pygame.draw.rect(screen, (220, 226, 214), pygame.Rect(0, self.ground_y + 4, self.width, 90))

        # Moving blocks provide visual feedback that the sandbox is running.
        speed = 160
        for index in range(6):
            x = self.width - ((elapsed * speed + index * 180) % (self.width + 160))
            block = pygame.Rect(int(x), self.ground_y - 38, 30, 38)
            pygame.draw.rect(screen, (202, 91, 73), block, border_radius=4)

    def draw_hud(
        self,
        screen: pygame.Surface,
        font: pygame.font.Font,
        small_font: pygame.font.Font,
        elapsed: float,
    ) -> None:
        count = 0
        if self.recorder is not None:
            count = self.recorder.event_count()
        if self.replayer is not None:
            count = self.replayer.event_count()

        lines = [
            f"Mode: {self.mode}",
            f"Elapsed: {elapsed:0.2f}s",
            f"Events: {count}",
        ]

        for index, line in enumerate(lines):
            text = font.render(line, True, (30, 41, 59))
            screen.blit(text, (24, 22 + index * 28))

        help_text = "SPACE jump | DOWN slide | ESC stop"
        if self.mode == "replay":
            help_text = "Replay mode uses internal Player methods only | ESC stop"
        text = small_font.render(help_text, True, (74, 85, 104))
        screen.blit(text, (24, self.height - 34))

    def finish(self, final_duration: float) -> None:
        if self.recorder is None or self.output_path is None:
            return

        save_pattern(self.output_path, final_duration, self.recorder.events)
        print(f"Saved {self.recorder.event_count()} events to {self.output_path}")
