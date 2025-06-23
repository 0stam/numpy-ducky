from PySide6.QtWidgets import QLineEdit
from utils.IQResponsive import IQResponsive
from PySide6.QtGui import QFocusEvent, QFontMetrics, QColor, QPalette
from PySide6.QtCore import QEvent, QTimer, Qt

class QInlineEdit(QLineEdit, IQResponsive):
    def __init__(self, length: int, font_size: int = 12, parent=None, auto_focus=True):
        super().__init__(parent)
        self.length = length
        self.originalFontSize = font_size
        self.window_scale = 1.0
        self._recalculate_width()
        self.setStyleSheet("""border-radius: 0px;""")
        self.setAlignment(Qt.AlignCenter)

        if auto_focus:
            QTimer.singleShot(0, self._focus)

    def _recalculate_width(self):
        font_metrics = QFontMetrics(self.font())
        self.char_width = font_metrics.horizontalAdvance("M" * self.length + "9") # dodajemy "9" żeby mieć trochę marginesu, nie jest to "M" bo za dlugie, a to zalezy od skali i czcionki, wiec tak jest najlepiej
        self.setTextMargins(0, 0, 0, 0)
        self.setFixedWidth(self.char_width)

    def set_font_size(self, size: int):
        self.originalFontSize = size
        self._update_font()

    def _update_font(self):
        font = self.font()
        font.setPointSize(int(self.originalFontSize * self.window_scale))
        self.setFont(font)
        self._recalculate_width()

    def _focus(self):
        self.setFocus(Qt.OtherFocusReason)

    def set_scale(self, scale: float):
        self.window_scale = scale
        self._update_font()

    def set_highlighted_colors(self, background_color: QColor, text_color: QColor):
        pal = self.palette()
        pal.setColor(QPalette.All, QPalette.Highlight, background_color)
        pal.setColor(QPalette.All, QPalette.HighlightedText, text_color)
        self.setPalette(pal)

