from __future__ import annotations

import time
from dataclasses import dataclass, field

import pygame


SUPPORTED_KEYS = {
    pygame.K_SPACE: "SPACE",
    pygame.K_DOWN: "DOWN",
}


@dataclass
class InputRecorder:
    """Records Pygame key events with timestamps relative to a start time."""

    start_time: float = field(default_factory=time.perf_counter)
    events: list[dict[str, float | str]] = field(default_factory=list)

    def elapsed(self) -> float:
        return time.perf_counter() - self.start_time

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type not in (pygame.KEYDOWN, pygame.KEYUP):
            return

        key_name = SUPPORTED_KEYS.get(event.key)
        if key_name is None:
            return

        event_type = "down" if event.type == pygame.KEYDOWN else "up"
        self.events.append(
            {
                "time": round(self.elapsed(), 4),
                "key": key_name,
                "type": event_type,
            }
        )

    def event_count(self) -> int:
        return len(self.events)
