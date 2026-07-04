from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

from sandbox.player import Player


@dataclass
class PatternReplayer:
    """Schedules pattern events and applies them to the internal sandbox player."""

    events: list[dict[str, Any]]
    start_time: float = field(default_factory=time.perf_counter)
    event_index: int = 0
    replayed_events: int = 0

    @classmethod
    def from_pattern(cls, pattern: dict[str, Any]) -> "PatternReplayer":
        events = sorted(pattern.get("events", []), key=lambda event: float(event["time"]))
        return cls(events=events)

    def elapsed(self) -> float:
        return time.perf_counter() - self.start_time

    def update(self, player: Player) -> None:
        elapsed = self.elapsed()

        while self.event_index < len(self.events) and float(self.events[self.event_index]["time"]) <= elapsed:
            event = self.events[self.event_index]
            self.apply_event(player, event)
            self.event_index += 1
            self.replayed_events += 1

    def apply_event(self, player: Player, event: dict[str, Any]) -> None:
        key = str(event["key"])
        event_type = str(event["type"])

        if event_type == "down":
            player.on_key_down(key)
        elif event_type == "up":
            player.on_key_up(key)

    def is_finished(self) -> bool:
        return self.event_index >= len(self.events)

    def event_count(self) -> int:
        return self.replayed_events
