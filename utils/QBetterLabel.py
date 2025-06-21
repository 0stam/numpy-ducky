from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Qt
from utils.IQResponsive import IQResponsive
from constants import Constants


#why its better?
#1. It's responsive (if you use QResponsiveWindow)
#2. It adds option: setFontSize
class QBetterLabel(QLabel, IQResponsive):
    def __init__(self, text, font_size: int = 12, font_base = Constants.TEXT_FONT_BASE,  parent=None):
        super().__init__(parent)
        self.setText(text)
        self.originalFontSize = font_size
        self.window_scale = 1.0
        self.setTextFormat(Qt.RichText)
        self.setFont(font_base)
        self._update_font()

    def set_scale(self, scale: float):
        self.window_scale = scale
        self._update_font()

    def set_font_size(self, size: int):
        self.originalFontSize = size
        self._update_font()

    def _update_font(self):
        font = self.font()
        font.setPointSize(int(self.originalFontSize * self.window_scale))
        self.setFont(font)

    def set_text_color(self, color: str):
        style = self.styleSheet()
        self.setStyleSheet(style + f"color: {color};")

    def set_background_color(self, color: str):
        style = self.styleSheet()
        self.setStyleSheet(style + f"background-color: {color};")
