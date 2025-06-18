from PySide6.QtWidgets import QPushButton
from utils.IQResponsive import IQResponsive
from constants import Constants

class QBetterPushButton(QPushButton, IQResponsive):
    def __init__(self, text, fontSize: int = 12, font_base = Constants.TEXT_FONT_BASE,  parent=None):
        super().__init__(parent)
        self.setText(text)
        self.originalFontSize = fontSize
        self.windowScale = 1.0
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
        scaledSize = int(self.originalFontSize * self.windowScale)
        font.setPointSize(scaledSize)
        self.setFont(font)

        # Skalowanie rozmiaru przycisku (szerokość i wysokość)
        padding = 10  # dodatkowe marginesy
        self.setFixedHeight(int(scaledSize * 2))
        self.setFixedWidth(int(scaledSize * len(self.text()) + padding))


    def setTextColor(self, color: str):
        style = self.styleSheet()
        self.setStyleSheet(style + f"color: {color};")

    def setBackgroundColor(self, color: str):
        style = self.styleSheet()
        self.setStyleSheet(style + f"background-color: {color};")
