"""Optional text-to-speech support for terminal game playback."""

import chess


class SpeechError(Exception):
    """Raised when speech synthesis cannot be started or used."""


class Pyttsx3Speaker:
    """Speak announcements with a pyttsx3 engine."""

    def __init__(self, engine_factory):
        self._engine_factory = engine_factory

    def announce(self, text):
        try:
            engine = self._engine_factory()
        except Exception as exc:
            raise SpeechError(f"Could not initialize pyttsx3: {exc}") from exc

        try:
            engine.say(text)
            engine.runAndWait()
        except Exception as exc:
            raise SpeechError(f"Speech playback failed: {exc}") from exc


def create_speaker():
    """Load pyttsx3 only when speech is requested."""
    try:
        import pyttsx3
    except ImportError as exc:
        raise SpeechError(
            "Speech requires pyttsx3; install it with 'uv sync --extra speech'."
        ) from exc

    return Pyttsx3Speaker(pyttsx3.init)


def format_move_announcement(board, move, move_number, total_moves):
    """Describe a chess move in concise, screen-reader-friendly language."""
    color = "White" if board.turn == chess.WHITE else "Black"
    san = board.san(move)

    if board.is_castling(move):
        direction = "kingside" if board.is_kingside_castling(move) else "queenside"
        description = f"{direction} castle"
    else:
        piece = board.piece_at(move.from_square)
        if piece is None:
            raise ValueError(f"No piece on the source square for move {move}.")
        name = chess.piece_name(piece.piece_type)
        action = "takes" if board.is_capture(move) else "to"
        description = f"{name} {action} {chess.square_name(move.to_square)}"
        if move.promotion:
            promoted_piece = chess.piece_name(move.promotion)
            description += f", promotes to {promoted_piece}"

    if san.endswith("#"):
        ending = " Checkmate."
    elif san.endswith("+"):
        ending = " Check."
    else:
        ending = ""

    return f"Move {move_number} of {total_moves}. {color}: {description}.{ending}"
