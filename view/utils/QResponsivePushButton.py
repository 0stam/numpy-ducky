from PySide6.QtWidgets import QPushButton
from PySide6.QtCore import Qt
from view.utils.IQResponsive import IQResponsive

class QResponsivePushButton(QPushButton, IQResponsive):
    def __init__(self, text, font_size: int = 12, parent=None):
        super().__init__(text, parent)
        self.originalFontSize = font_size
        self.window_scale = 1.0
        self.setTextFormat(Qt.RichText)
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
