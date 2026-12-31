import argparse
import sys

from src.chess_game_viewer.playthru_text import (
    DEFAULT_INTERVAL,
    load_default_game,
    play_game,
)
from src.chess_game_viewer.speech import SpeechError, create_speaker


def main(argv=None, output=None):
    parser = argparse.ArgumentParser(
        description="Play the default chess game in the terminal."
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=DEFAULT_INTERVAL,
        help="seconds between moves (default: %(default)s; use 0 for no delay)",
    )
    parser.add_argument(
        "--speak",
        action="store_true",
        help="speak each move using pyttsx3",
    )
    args = parser.parse_args(argv)
    if args.interval < 0:
        parser.error("--interval must be zero or greater")

    try:
        speaker = create_speaker() if args.speak else None
        play_game(
            load_default_game(), interval=args.interval, output=output, speaker=speaker
        )
    except SpeechError as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
