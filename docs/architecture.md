# Architecture

Input Pattern Recorder Lab is a local-only educational sandbox. The project demonstrates how a timeline of input events can be captured and replayed without sending input to the operating system.

## Modules

### `main.py`

Defines the command-line interface with `argparse`.

- `record` starts the sandbox and records Pygame events.
- `replay` starts the sandbox and schedules events from JSON.
- `inspect` prints a readable summary of a pattern file.
- `manual` starts the sandbox without recording.

### `sandbox/player.py`

Contains the `Player` class. This is the only object that receives replayed input.

Important methods:

- `on_key_down("SPACE")`
- `on_key_up("SPACE")`
- `on_key_down("DOWN")`
- `on_key_up("DOWN")`

Replay calls these methods directly. It never sends keyboard events to Windows or another application.

### `sandbox/mini_runner_game.py`

Owns the Pygame window, frame loop, drawing, and mode-specific behavior.

The game supports three modes:

- `manual` - live play only
- `record` - live play plus event recording
- `replay` - ignore live gameplay keys and apply scheduled pattern events

### `recorder/input_recorder.py`

Listens for Pygame `KEYDOWN` and `KEYUP` events from the sandbox window.

It stores each event as:

```json
{
  "time": 0.5,
  "key": "SPACE",
  "type": "down"
}
```

The timestamp is relative to `time.perf_counter()` at recording start.

### `recorder/pattern_file.py`

Handles pattern JSON files.

- Saves metadata and events.
- Loads patterns.
- Sorts events by timestamp.
- Prints debug summaries for inspect mode.

### `replay/pattern_replayer.py`

Schedules timeline events during replay.

Each frame:

1. Measure elapsed time from replay start.
2. Trigger every event whose scheduled time has arrived.
3. Call internal player methods.
4. Advance the event index.

The core loop uses `while` instead of `if` so replay can catch up if several events become ready in the same frame.

## Data Flow

```text
Pygame KEYDOWN / KEYUP
        |
        v
InputRecorder.handle_event()
        |
        v
patterns/*.json
        |
        v
PatternReplayer.update()
        |
        v
Player.on_key_down() / Player.on_key_up()
```

## Safety Boundary

The safety boundary is simple: the project only accepts input from its own Pygame window and only replays input into its own `Player` object.

The project intentionally does not include:

- OS keyboard automation
- Mouse automation
- Window discovery
- External process control
- Real-game integration

This keeps the project useful for learning while avoiding real-world macro behavior.
