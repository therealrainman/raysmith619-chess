"""Play the default game in the terminal."""

import argparse
from io import StringIO
import sys
import time

import chess
import chess.pgn


DEFAULT_INTERVAL = 1.0
DEFAULT_GAME_PGN = """
[Event "Third Rosenwald Trophy"]
[Site "New York, NY USA"]
[Date "1956.10.17"]
[EventDate "1956.10.07"]
[Round "8"]
[Result "0-1"]
[White "Donald Byrne"]
[Black "Robert James Fischer"]

1.Nf3 Nf6 2.c4 g6 3.Nc3 Bg7 4.d4 O-O
5.Bf4 d5 6.Qb3 dxc4 7.Qxc4 c6 8.e4 Nbd7
9.Rd1 Nb6 10.Qc5 Bg4 11.Bg5 Na4 12.Qa3 Nxc3
13.bxc3 Nxe4 14.Bxe7 Qb6 15.Bc4 Nxc3 16.Bc5 Rfe8+
17.Kf1 Be6 18.Bxb6 Bxc4+ 19.Kg1 Ne2+ 20.Kf1 Nxd4+
21.Kg1 Ne2+ 22.Kf1 Nc3+ 23.Kg1 axb6 24.Qb4 Ra4
25.Qxb6 Nxd1 26.h3 Rxa2 27.Kh2 Nxf2 28.Re1 Rxe1
29.Qd8+ Bf8 30.Nxe1 Bd5 31.Nf3 Ne4 32.Qb8 b5
33.h4 h5 34.Ne5 Kg7 35.Kg1 Bc5+ 36.Kf1 Ng3+
37.Ke1 Bb4+ 38.Kd1 Bb3+ 39.Kc1 Ne2+ 40.Kb1
Nc3+ 41.Kc1 Rc2# 0-1
"""


def load_default_game():
    """Parse the Game of the Century PGN used by the existing app."""
    game = chess.pgn.read_game(StringIO(DEFAULT_GAME_PGN))
    if game is None:
        raise ValueError("The default game PGN is empty or invalid.")
    if game.errors:
        raise ValueError(f"Could not parse the default game PGN: {game.errors}")
    return game


def print_position(board, description, output):
    """Print a position as FEN and an ASCII board."""
    print(f"\n{description}", file=output)
    print(f"FEN: {board.fen()}", file=output)
    print("   a b c d e f g h", file=output)
    for rank in range(7, -1, -1):
        row = []
        for file_index in range(8):
            piece = board.piece_at(chess.square(file_index, rank))
            row.append(piece.symbol() if piece is not None else ".")
        print(f"{rank + 1}  {' '.join(row)}", file=output)


def play_game(game, interval=DEFAULT_INTERVAL, output=None):
    """Print each position in a PGN game, pausing between moves."""
    if interval < 0:
        raise ValueError("The move interval cannot be negative.")

    white = game.headers.get("White", "White")
    black = game.headers.get("Black", "Black")
    date = game.headers.get("Date", "")
    game_title = f"{white} vs. {black}"
    if date:
        game_title += f" ({date})"
    print(game_title, file=output)

    board = game.board()
    moves = list(game.mainline_moves())
    print_position(board, "Starting position", output)

    for index, move in enumerate(moves):
        print("-" * 40, file=output)
        san = board.san(move)
        if board.turn == chess.WHITE:
            notation = f"After {board.fullmove_number}. {san}"
        else:
            notation = f"After {board.fullmove_number}... {san}"
        move_description = f"Move {index + 1}/{len(moves)}: {notation}"
        board.push(move)
        print_position(board, move_description, output)
        print()
        if interval and index + 1 < len(moves):
            time.sleep(interval)

    result = game.headers.get("Result")
    if result:
        print(f"\nResult: {result}", file=output)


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
    args = parser.parse_args(argv)
    if args.interval < 0:
        parser.error("--interval must be zero or greater")

    play_game(load_default_game(), interval=args.interval, output=output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
