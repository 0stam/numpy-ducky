from PySide6.QtWidgets import QPushButton
from PySide6.QtCore import Qt
from utils.IQResponsive import IQResponsive

class QResponsivePushButton(QPushButton, IQResponsive):
    def __init__(self, text, fontSize: int = 12, parent=None):
        super().__init__(text, parent)
        self.originalFontSize = fontSize
        self.window_scale = 1.0
        self.setTextFormat(Qt.RichText)
        self._updateFont()

    def set_scale(self, scale: float):
        self.window_scale = scale
        self._updateFont()

    def setFontSize(self, size: int):
        self.originalFontSize = size
        self._updateFont()

    def _updateFont(self):
        font = self.font()
        font.setPointSize(int(self.originalFontSize * self.window_scale))
        self.setFont(font)
