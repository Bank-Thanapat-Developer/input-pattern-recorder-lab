from __future__ import annotations

import argparse
from pathlib import Path

from recorder.pattern_file import inspect_pattern, load_pattern


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="Input Pattern Recorder Lab",
        description="Record and replay input patterns inside a local Pygame sandbox.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    record_parser = subparsers.add_parser("record", help="Record inputs in the sandbox game.")
    record_parser.add_argument("--duration", type=float, default=300.0, help="Record duration in seconds.")
    record_parser.add_argument(
        "--output",
        type=Path,
        default=Path("patterns/recorded_pattern.json"),
        help="Path to save the JSON pattern.",
    )

    replay_parser = subparsers.add_parser("replay", help="Replay a saved pattern in the sandbox game.")
    replay_parser.add_argument(
        "--input",
        type=Path,
        required=True,
        help="Path to a JSON pattern file.",
    )

    inspect_parser = subparsers.add_parser("inspect", help="Print a summary of a saved pattern.")
    inspect_parser.add_argument(
        "--input",
        type=Path,
        required=True,
        help="Path to a JSON pattern file.",
    )

    manual_parser = subparsers.add_parser("manual", help="Play the sandbox without recording.")
    manual_parser.add_argument("--duration", type=float, default=120.0, help="Manual play duration in seconds.")

    return parser


def main() -> None:
    args = build_parser().parse_args()

    if args.command == "record":
        from sandbox.mini_runner_game import MiniRunnerGame

        game = MiniRunnerGame(mode="record", duration=args.duration, output_path=args.output)
        game.run()
        return

    if args.command == "replay":
        from sandbox.mini_runner_game import MiniRunnerGame

        pattern = load_pattern(args.input)
        game = MiniRunnerGame(mode="replay", pattern=pattern)
        game.run()
        return

    if args.command == "inspect":
        inspect_pattern(args.input)
        return

    if args.command == "manual":
        from sandbox.mini_runner_game import MiniRunnerGame

        game = MiniRunnerGame(mode="manual", duration=args.duration)
        game.run()
        return

    raise ValueError(f"Unknown command: {args.command}")


if __name__ == "__main__":
    main()
