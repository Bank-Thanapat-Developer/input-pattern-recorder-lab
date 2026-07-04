from __future__ import annotations

import json
from pathlib import Path
from typing import Any


PATTERN_VERSION = "1.0"


def save_pattern(path: Path, duration: float, events: list[dict[str, float | str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": PATTERN_VERSION,
        "duration": round(duration, 4),
        "events": events,
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def load_pattern(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Pattern file not found: {path}")

    payload = json.loads(path.read_text(encoding="utf-8"))
    events = payload.get("events", [])
    if not isinstance(events, list):
        raise ValueError("Pattern file must contain an events list.")

    payload["events"] = sorted(events, key=lambda event: float(event["time"]))
    return payload


def inspect_pattern(path: Path) -> None:
    pattern = load_pattern(path)
    events = pattern["events"]
    duration = float(pattern.get("duration", 0.0))

    print(f"Pattern: {path}")
    print(f"Version: {pattern.get('version', 'unknown')}")
    print(f"Duration: {duration:.2f}s")
    print(f"Total events: {len(events)}")
    print()

    print("First 20 events:")
    for event in events[:20]:
        print(format_event(event))

    print()
    print("Last 20 events:")
    for event in events[-20:]:
        print(format_event(event))


def format_event(event: dict[str, Any]) -> str:
    return f"{float(event['time']):8.4f}s  {str(event['key']):>5}  {event['type']}"
