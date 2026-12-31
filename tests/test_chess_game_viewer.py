import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
except ImportError:
    raise unittest.SkipTest("PySide6 is not installed; use 'uv run --extra qt'.")

from chess_game_viewer import ChessGameViewer
from src.chess_game_viewer.playthru_text import load_default_game


class ChessGameViewerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.viewer = ChessGameViewer(load_default_game(), interval=0.001)
        self.viewer.show()
        self.viewer.activateWindow()
        self.app.processEvents()

    def tearDown(self):
        self.viewer.pause()
        self.viewer.close()

    def test_starts_at_initial_position(self):
        self.assertEqual(0, self.viewer.ply)
        self.assertEqual("Starting position", self.viewer.status_label.text())
        self.assertTrue(self.viewer.board_widget.renderer().isValid())

    def test_plays_whole_game_then_stops(self):
        self.viewer.play()
        for _ in range(500):
            if not self.viewer.timer.isActive():
                break
            QTest.qWait(10)

        self.assertEqual(82, self.viewer.ply)
        self.assertEqual("Play", self.viewer.play_button.text())
        self.assertEqual(
            "Move 82/82: 41... Rc2#  (0-1)", self.viewer.status_label.text()
        )

    def test_selecting_a_move_shows_it_and_pauses(self):
        self.viewer.play()
        self.viewer.move_table.setCurrentCell(1, 0)

        self.assertEqual(3, self.viewer.ply)
        self.assertFalse(self.viewer.timer.isActive())

    def test_keyboard_controls(self):
        table = self.viewer.move_table
        table.setFocus()

        QTest.keyClick(table, Qt.Key.Key_Right)
        QTest.keyClick(table, Qt.Key.Key_Right)
        self.assertEqual(2, self.viewer.ply)
        QTest.keyClick(table, Qt.Key.Key_Left)
        self.assertEqual(1, self.viewer.ply)
        QTest.keyClick(table, Qt.Key.Key_Space)
        self.assertTrue(self.viewer.timer.isActive())
        QTest.keyClick(table, Qt.Key.Key_Home)
        self.assertEqual(0, self.viewer.ply)


if __name__ == "__main__":
    unittest.main()
