from PySide6.QtWidgets import QPushButton
from utils.IQResponsive import IQResponsive
from constants import Constants
from PySide6.QtGui import QFont

class QBetterPushButton(QPushButton, IQResponsive):
    def __init__(self, text, fontSize: int = 12, font_base=Constants.TEXT_FONT_BASE, parent=None):
        super().__init__(text, parent)
        self.originalFontSize = fontSize
        self.windowScale = 1.0
        self.setFont(font_base)

        # domyślne kolory
        self._baseColor = Constants.BUTTON_COLOR
        self._hoverColor = Constants.BUTTON_HOVER_COLOR
        self._pressedColor = Constants.BUTTON_PRESSED_COLOR
        self._textColor = Constants.TEXT_BUTTON_COLOR

        self._updateFont()
        self._updateStyle()

    def setScale(self, scale: float):
        self.windowScale = scale
        self._updateFont()

    def setFontSize(self, size: int):
        self.originalFontSize = size
        self._updateFont()

    def setText(self, text):
        super().setText(text)
        self._updateFont()

    def _updateFont(self):
        font = self.font()
        scaledSize = int(self.originalFontSize * self.windowScale)
        font.setPointSize(scaledSize)
        self.setFont(font)

        padding = 10
        self.setFixedHeight(int(scaledSize * 2))
        self.setFixedWidth(int(scaledSize * len(self.text()) + padding))

    def setTextColor(self, color: str):
        self._textColor = color
        self._updateStyle()

    def setBackgroundColor(self, base: str, hover: str = None, pressed: str = None):
        self._baseColor = base
        if hover:
            self._hoverColor = hover
        if pressed:
            self._pressedColor = pressed
        self._updateStyle()

    def _updateStyle(self):
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self._baseColor};
                color: {self._textColor};
                border-radius: 0px;
                padding: 0px 0px;
            }}
            QPushButton:hover {{
                background-color: {self._hoverColor};
            }}
            QPushButton:pressed {{
                background-color: {self._pressedColor};
            }}
        """)
