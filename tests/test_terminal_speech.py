import sys
import unittest
from io import StringIO
from unittest.mock import Mock, patch

import chess
import main as terminal_main

from src.chess_game_viewer.playthru_text import load_default_game, play_game
from src.chess_game_viewer.speech import (
    SpeechError,
    create_speaker,
    format_move_announcement,
)


class SpeechAnnouncementTest(unittest.TestCase):
    def test_formats_move_as_spoken_piece_description(self):
        board = chess.Board()
        move = board.parse_san("Nf3")

        self.assertEqual(
            "Move 3 of 82. White: knight to f3.",
            format_move_announcement(board, move, 3, 82),
        )

    def test_includes_checkmate(self):
        board = chess.Board()
        for san in ("f3", "e5", "g4"):
            board.push_san(san)
        move = board.parse_san("Qh4#")

        self.assertEqual(
            "Move 4 of 4. Black: queen to h4. Checkmate.",
            format_move_announcement(board, move, 4, 4),
        )

    def test_describes_castling(self):
        board = chess.Board("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
        move = board.parse_san("O-O")

        self.assertEqual(
            "Move 12 of 40. White: kingside castle.",
            format_move_announcement(board, move, 12, 40),
        )

    def test_speaker_creates_fresh_engine_for_each_announcement(self):
        first_engine = Mock()
        second_engine = Mock()
        pyttsx3 = Mock(init=Mock(side_effect=[first_engine, second_engine]))
        with patch.dict(sys.modules, {"pyttsx3": pyttsx3}):
            speaker = create_speaker()
            speaker.announce("Move one.")
            speaker.announce("Move two.")

        self.assertEqual(2, pyttsx3.init.call_count)
        first_engine.say.assert_called_once_with("Move one.")
        first_engine.runAndWait.assert_called_once_with()
        second_engine.say.assert_called_once_with("Move two.")
        second_engine.runAndWait.assert_called_once_with()

    def test_missing_optional_dependency_has_install_hint(self):
        with patch.dict(sys.modules, {"pyttsx3": None}):
            with self.assertRaisesRegex(SpeechError, "uv sync --extra speech"):
                create_speaker()

    def test_game_announces_each_move_when_speaker_is_supplied(self):
        speaker = Mock()
        with patch("src.chess_game_viewer.playthru_text.time.sleep"):
            play_game(
                load_default_game(), interval=0, output=StringIO(), speaker=speaker
            )

        self.assertEqual(82, speaker.announce.call_count)
        self.assertEqual(
            "Move 1 of 82. White: knight to f3.",
            speaker.announce.call_args_list[0].args[0],
        )
        self.assertIn("Checkmate", speaker.announce.call_args_list[-1].args[0])

    def test_speech_playback_uses_one_second_default_pause(self):
        speaker = Mock()
        with patch("src.chess_game_viewer.playthru_text.time.sleep") as sleep:
            play_game(load_default_game(), output=StringIO(), speaker=speaker)

        self.assertEqual(81, sleep.call_count)
        sleep.assert_called_with(1.0)

    def test_speak_flag_initializes_and_passes_speaker(self):
        speaker = Mock()
        with (
            patch("main.create_speaker", return_value=speaker) as create_speaker,
            patch("main.play_game") as play_game,
        ):
            result = terminal_main.main(["--speak"])

        self.assertEqual(0, result)
        create_speaker.assert_called_once_with()
        self.assertIs(play_game.call_args.kwargs["speaker"], speaker)
        self.assertEqual(1.0, play_game.call_args.kwargs["interval"])

    def test_default_cli_does_not_initialize_speech(self):
        with (
            patch("main.create_speaker") as create_speaker,
            patch("main.play_game") as play_game,
        ):
            terminal_main.main(["--interval", "0"])

        create_speaker.assert_not_called()
        self.assertIsNone(play_game.call_args.kwargs["speaker"])


if __name__ == "__main__":
    unittest.main()
