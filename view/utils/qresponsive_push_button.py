from typing import Sequence
from PySide6.QtWidgets import QPushButton, QWidget
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from view.utils.qresponsive_interface import IQResponsive
from constants import Constants

class QResponsivePushButton(QPushButton, IQResponsive):
    def __init__(self, text: str, font_size: int = 12, font_base: QFont | str | Sequence[str] = Constants.TEXT_FONT_BASE, parent: QWidget | None = None) -> None:
        super().__init__(text, parent)
        self.original_font_size = font_size
        self.window_scale = 1.0
        self.setFont(font_base)

        self.setFocusPolicy(Qt.NoFocus)

        # domyślne kolory
        self._base_color = Constants.BUTTON_COLOR
        self._hover_color = Constants.BUTTON_HOVER_COLOR
        self._pressed_color = Constants.BUTTON_PRESSED_COLOR
        self._text_color = Constants.TEXT_BUTTON_COLOR

        self._update_font()
        self._update_style()

    def set_scale(self, scale: float) -> None:
        self.window_scale = scale
        self._update_font()

    def set_font_size(self, size: int) -> None:
        self.original_font_size = size
        self._update_font()

    def setText(self, text: str) -> None:
        super().setText(text)
        self._update_font()

    def _update_font(self) -> None:
        font = self.font()
        scaled_size = int(self.original_font_size * self.window_scale)
        font.setPointSize(scaled_size)
        self.setFont(font)

        padding = 10
        self.setFixedHeight(int(scaled_size * 2))
        self.setFixedWidth(int(scaled_size * len(self.text()) + padding))

    def set_text_color(self, color: str) -> None:
        self._text_color = color
        self._update_style()

    def set_background_color(self, base: str, hover: str = None, pressed: str = None) -> None:
        self._base_color = base
        if hover:
            self._hover_color = hover
        if pressed:
            self._pressed_color = pressed
        self._update_style()

    def _update_style(self) -> None:
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self._base_color};
                color: {self._text_color};
                border-radius: 0px;
                padding: 0px 0px;
            }}
            QPushButton:hover {{
                background-color: {self._hover_color};
            }}
            QPushButton:pressed {{
                background-color: {self._pressed_color};
            }}
        """)
