from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Qt
from utils.IQResponsive import IQResponsive
from constants import Constants


#why its better?
#1. It's responsive (if you use QResponsiveWindow)
#2. It adds option: setFontSize
class QBetterLabel(QLabel, IQResponsive):
    def __init__(self, text, fontSize: int = 12, font_base = Constants.TEXT_FONT_BASE,  parent=None):
        super().__init__(parent)
        self.setText(text)
        self.originalFontSize = fontSize
        self.windowScale = 1.0
        self.setTextFormat(Qt.RichText)
        self.setFont(font_base)
        self._updateFont()

    def setScale(self, scale: float):
        self.windowScale = scale
        self._updateFont()

    def setFontSize(self, size: int):
        self.originalFontSize = size
        self._updateFont()

    def _updateFont(self):
        font = self.font()
        font.setPointSize(int(self.originalFontSize * self.windowScale))
        self.setFont(font)

    def setTextColor(self, color: str):
        style = self.styleSheet()
        self.setStyleSheet(style + f"color: {color};")

    def setBackgroundColor(self, color: str):
        style = self.styleSheet()
        self.setStyleSheet(style + f"background-color: {color};")
