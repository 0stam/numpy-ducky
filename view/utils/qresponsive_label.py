from typing import Sequence
from PySide6.QtWidgets import QLabel, QWidget
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from view.utils.qresponsive_interface import IQResponsive
from constants import Constants

class QResponsiveLabel(QLabel, IQResponsive):
    def __init__(self, text: str, font_size: int = 12, font_base: QFont | str | Sequence[str] = Constants.TEXT_FONT_BASE, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setText(text)
        self.originalFontSize = font_size
        self.window_scale = 1.0
        self.setTextFormat(Qt.RichText)
        self.setFont(font_base)
        self.set_text_color(Constants.TEXT_COLOR)
        self._update_font()

    def set_scale(self, scale: float) -> None:
        self.window_scale = scale
        self._update_font()

    def set_font_size(self, size: int) -> None:
        self.originalFontSize = size
        self._update_font()

    def _update_font(self) -> None:
        font = self.font()
        font.setPointSize(int(self.originalFontSize * self.window_scale))
        self.setFont(font)

    def set_text_color(self, color: str) -> None:
        style = self.styleSheet()
        self.setStyleSheet(style + f"color: {color};")

    def set_background_color(self, color: str) -> None:
        style = self.styleSheet()
        self.setStyleSheet(style + f"background-color: {color};")
