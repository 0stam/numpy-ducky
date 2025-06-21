from PySide6.QtWidgets import QPushButton
from utils.IQResponsive import IQResponsive
from constants import Constants

class QBetterPushButton(QPushButton, IQResponsive):
    def __init__(self, text, font_size: int = 12, font_base=Constants.TEXT_FONT_BASE, parent=None):
        super().__init__(text, parent)
        self.original_font_size = font_size
        self.window_scale = 1.0
        self.setFont(font_base)

        # domyślne kolory
        self._base_color = Constants.BUTTON_COLOR
        self._hover_color = Constants.BUTTON_HOVER_COLOR
        self._pressed_color = Constants.BUTTON_PRESSED_COLOR
        self._text_color = Constants.TEXT_BUTTON_COLOR

        self._updateFont()
        self._updateStyle()

    def set_scale(self, scale: float):
        self.window_scale = scale
        self._updateFont()

    def setFontSize(self, size: int):
        self.original_font_size = size
        self._updateFont()

    def setText(self, text):
        super().setText(text)
        self._updateFont()

    def _updateFont(self):
        font = self.font()
        scaled_size = int(self.original_font_size * self.window_scale)
        font.setPointSize(scaled_size)
        self.setFont(font)

        padding = 10
        self.setFixedHeight(int(scaled_size * 2))
        self.setFixedWidth(int(scaled_size * len(self.text()) + padding))

    def setTextColor(self, color: str):
        self._text_color = color
        self._updateStyle()

    def setBackgroundColor(self, base: str, hover: str = None, pressed: str = None):
        self._base_color = base
        if hover:
            self._hover_color = hover
        if pressed:
            self._pressed_color = pressed
        self._updateStyle()

    def _updateStyle(self):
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
