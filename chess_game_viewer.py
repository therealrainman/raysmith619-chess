"""Simple PySide6 viewer that plays through the default chess game."""

import sys

import chess
import chess.svg
from PySide6.QtCore import QByteArray, Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.chess_game_viewer.playthru_text import DEFAULT_INTERVAL, load_default_game


BOARD_COLORS = {
    "square light": "#eeeed2",
    "square dark": "#769656",
    "square light lastmove": "#f6f669",
    "square dark lastmove": "#baca2b",
    "margin": "#1f2228",
    "coord": "#d7dae0",
}
STYLE_SHEET = """
QWidget { background: #1f2228; color: #e6e8ec; font-size: 14px; }
QLabel#title { font-size: 22px; font-weight: 600; }
QLabel#subtitle, QLabel#fen { color: #9aa0ab; }
QLabel#status { font-size: 17px; font-weight: 600; }
QPushButton {
    background: #343945; border: 1px solid #434957; border-radius: 8px;
    padding: 9px 14px;
}
QPushButton:hover { background: #414755; }
QPushButton:focus { border-color: #9bbf6f; }
QPushButton:disabled { color: #666c78; }
QTableWidget {
    background: #272b33; border: 1px solid #343945; border-radius: 8px;
    gridline-color: #343945;
}
QTableWidget::item:selected { background: #769656; color: white; }
QHeaderView::section {
    background: #272b33; color: #9aa0ab; border: none; padding: 6px;
}
"""


class ChessGameViewer(QMainWindow):
    """Show a chess game and play through it one move at a time."""

    def __init__(self, game, interval=DEFAULT_INTERVAL):
        super().__init__()
        board = game.board()
        self.positions = [board.copy()]
        self.sans = []
        for move in game.mainline_moves():
            self.sans.append(board.san(move))
            board.push(move)
            self.positions.append(board.copy())
        self.result = game.headers.get("Result", "")
        self.ply = 0

        self.timer = QTimer(self)
        self.timer.setInterval(int(interval * 1000))
        self.timer.timeout.connect(self._advance)

        self.setWindowTitle("Chess Game Viewer")
        self.setStyleSheet(STYLE_SHEET)
        self._build_ui(game.headers)
        self._add_shortcuts()
        self.resize(1000, 720)
        self.show_ply(0)

    def _build_ui(self, headers):
        self.board_widget = QSvgWidget()
        self.board_widget.setMinimumSize(420, 420)
        self.board_widget.setAccessibleName("Chessboard")

        title = QLabel(
            f"{headers.get('White', 'White')} vs. {headers.get('Black', 'Black')}"
        )
        title.setObjectName("title")
        title.setWordWrap(True)
        subtitle = QLabel(
            f"{headers.get('Event', '')} · {headers.get('Date', '')}"
        )
        subtitle.setObjectName("subtitle")
        subtitle.setWordWrap(True)

        self.status_label = QLabel()
        self.status_label.setObjectName("status")

        self.move_table = QTableWidget((len(self.sans) + 1) // 2, 2)
        self.move_table.setAccessibleName("Move list")
        self.move_table.setHorizontalHeaderLabels(["White", "Black"])
        self.move_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.move_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.move_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        for index, san in enumerate(self.sans):
            self.move_table.setItem(index // 2, index % 2, QTableWidgetItem(san))
        self.move_table.currentCellChanged.connect(self._select_move)

        controls = QHBoxLayout()
        self.restart_button = self._add_button(controls, "Restart", self.restart)
        self.previous_button = self._add_button(controls, "Previous", self.previous)
        self.play_button = self._add_button(controls, "Play", self.toggle_play)
        self.next_button = self._add_button(controls, "Next", self.next)

        self.fen_label = QLabel()
        self.fen_label.setObjectName("fen")
        self.fen_label.setWordWrap(True)
        self.fen_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        side_panel = QWidget()
        side_panel.setFixedWidth(380)
        side = QVBoxLayout(side_panel)
        side.addWidget(title)
        side.addWidget(subtitle)
        side.addWidget(self.status_label)
        side.addWidget(self.move_table, stretch=1)
        side.addLayout(controls)
        side.addWidget(self.fen_label)

        central = QWidget()
        layout = QHBoxLayout(central)
        layout.addWidget(self.board_widget, stretch=1)
        layout.addWidget(side_panel)
        self.setCentralWidget(central)

    def _add_button(self, layout, text, slot):
        button = QPushButton(text)
        button.clicked.connect(slot)
        layout.addWidget(button)
        return button

    def _add_shortcuts(self):
        for key, slot in (
            (Qt.Key.Key_Space, self.toggle_play),
            (Qt.Key.Key_Left, self.previous),
            (Qt.Key.Key_Right, self.next),
            (Qt.Key.Key_Home, self.restart),
        ):
            QShortcut(QKeySequence(key), self, activated=slot)

    def show_ply(self, ply):
        """Display the position after the given number of half-moves."""
        self.ply = max(0, min(ply, len(self.sans)))
        board = self.positions[self.ply]

        svg = chess.svg.board(
            board,
            lastmove=board.peek() if self.ply else None,
            check=board.king(board.turn) if board.is_check() else None,
            colors=BOARD_COLORS,
        )
        self.board_widget.load(QByteArray(svg.encode()))
        self.board_widget.renderer().setAspectRatioMode(
            Qt.AspectRatioMode.KeepAspectRatio
        )

        status = self._describe_position()
        self.status_label.setText(status)
        self.fen_label.setText(f"FEN: {board.fen()}")
        self.board_widget.setAccessibleDescription(f"{status}. FEN: {board.fen()}")
        self._highlight_move()

        self.restart_button.setEnabled(self.ply > 0)
        self.previous_button.setEnabled(self.ply > 0)
        self.next_button.setEnabled(self.ply < len(self.sans))

    def _describe_position(self):
        if not self.ply:
            return "Starting position"
        number = self.positions[self.ply - 1].fullmove_number
        dots = "." if self.ply % 2 else "..."
        status = (
            f"Move {self.ply}/{len(self.sans)}: "
            f"{number}{dots} {self.sans[self.ply - 1]}"
        )
        if self.ply == len(self.sans) and self.result:
            status += f"  ({self.result})"
        return status

    def _highlight_move(self):
        self.move_table.blockSignals(True)
        if self.ply:
            row, column = divmod(self.ply - 1, 2)
            self.move_table.setCurrentCell(row, column)
            self.move_table.scrollToItem(self.move_table.item(row, column))
        else:
            self.move_table.setCurrentCell(-1, -1)
            self.move_table.clearSelection()
            self.move_table.scrollToTop()
        self.move_table.blockSignals(False)
        self.move_table.viewport().update()

    def _select_move(self, row, column):
        ply = row * 2 + column + 1
        if row >= 0 and column >= 0 and ply <= len(self.sans):
            self.pause()
            self.show_ply(ply)

    def _advance(self):
        self.show_ply(self.ply + 1)
        if self.ply == len(self.sans):
            self.pause()

    def play(self):
        """Start automatic playback, beginning again if the game is over."""
        if self.ply == len(self.sans):
            self.show_ply(0)
        self.timer.start()
        self.play_button.setText("Pause")

    def pause(self):
        self.timer.stop()
        self.play_button.setText("Play")

    def toggle_play(self):
        if self.timer.isActive():
            self.pause()
        else:
            self.play()

    def restart(self):
        self.pause()
        self.show_ply(0)

    def previous(self):
        self.pause()
        self.show_ply(self.ply - 1)

    def next(self):
        self.pause()
        self.show_ply(self.ply + 1)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    viewer = ChessGameViewer(load_default_game())
    viewer.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
