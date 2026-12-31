import argparse
import sys

from src.chess_game_viewer.playthru_text import play_game, load_default_game


def main(argv=None, output=None):
    parser = argparse.ArgumentParser(
        description="Play the default chess game in the terminal."
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=1.0,
        help="seconds between moves (default: %(default)s; use 0 for no delay)",
    )
    args = parser.parse_args(argv)
    if args.interval < 0:
        parser.error("--interval must be zero or greater")

    play_game(load_default_game(), interval=args.interval, output=output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
