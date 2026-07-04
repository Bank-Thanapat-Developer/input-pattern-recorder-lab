# Input Pattern Recorder Lab

An educational Python sandbox for learning how input recording and replay systems work.

This project does **not** automate real games, external apps, Windows input, or mouse/keyboard devices. It only records keyboard events that happen inside its own Pygame sandbox window, then replays those events by calling internal Python methods on the sandbox player object.

## What You Will Learn

The system has three core ideas:

1. **Capture** - listen for key down and key up events inside the sandbox window.
2. **Timeline** - store each event with a timestamp relative to the start of recording.
3. **Replay** - read the timeline and call internal sandbox functions at the same times.

```text
Manual Play Mode
        |
        v
Input Recorder
        |
        v
pattern.json
        |
        v
Replay Mode
        |
        v
Internal sandbox player methods only
```

## Install

Python 3.11 or newer is recommended.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Record For 5 Minutes

```bash
python main.py record --duration 300 --output patterns/recorded_pattern.json
```

Controls:

- `SPACE` jumps
- `DOWN` slides
- Close the window to stop early
- `ESC` stops early

The recorder saves `KEYDOWN` and `KEYUP` events with relative timestamps:

```json
{
  "version": "1.0",
  "duration": 300.0,
  "events": [
    {
      "time": 0.5,
      "key": "SPACE",
      "type": "down"
    },
    {
      "time": 0.62,
      "key": "SPACE",
      "type": "up"
    }
  ]
}
```

## Replay A Pattern

```bash
python main.py replay --input patterns/recorded_pattern.json
```

Replay starts the same sandbox mini runner game and applies the saved events to the internal player object:

```python
player.on_key_down("SPACE")
player.on_key_up("SPACE")
```

It does not send keyboard input to the operating system.

## Inspect A Pattern

```bash
python main.py inspect --input patterns/recorded_pattern.json
```

Inspect mode prints:

- Total duration
- Total number of events
- First 20 events
- Last 20 events

## How The Timing Works

Recording stores timestamps relative to the start time:

```python
relative_time = time.perf_counter() - start_time
```

Replay uses the same idea. It checks elapsed time every frame, then triggers all events whose scheduled time has arrived:

```python
while event_index < len(events) and events[event_index]["time"] <= elapsed:
    event = events[event_index]
    player.on_key_down(event["key"])
    event_index += 1
```

Using a `while` loop is important because more than one event may become ready during the same frame.

## Why This Is Not A Real-Game Macro

This project is intentionally limited:

- It only records Pygame events inside this sandbox window.
- It does not use `pyautogui`, `keyboard`, `pynput`, `win32api`, or OS-level automation.
- It does not interact with external windows.
- Replay calls Python methods on the local sandbox `Player` object.

The goal is computer science education: event capture, timelines, JSON data, and deterministic replay inside a controlled toy environment.

## Safe Extension Ideas

- Replay viewer with pause, scrub, and step controls
- Pattern editor for adjusting timestamps
- Timing accuracy report comparing target time vs actual trigger time
- Sandbox AI bot that produces patterns for this local mini runner only
- Unit tests for JSON loading, sorting, and replay scheduling

## Project Structure

```text
input-pattern-recorder-lab/
├── README.md
├── requirements.txt
├── main.py
├── recorder/
│   ├── __init__.py
│   ├── input_recorder.py
│   └── pattern_file.py
├── replay/
│   ├── __init__.py
│   └── pattern_replayer.py
├── sandbox/
│   ├── __init__.py
│   ├── mini_runner_game.py
│   └── player.py
├── patterns/
│   └── sample_pattern.json
└── docs/
    └── architecture.md
```
