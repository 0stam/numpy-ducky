from PySide6.QtWidgets import QLineEdit
from utils.IQResponsive import IQResponsive
from PySide6.QtGui import QFont, QFontMetrics, QColor, QPalette
from PySide6.QtCore import Qt

class QInlineEdit(QLineEdit, IQResponsive):
    def __init__(self, expectedText, fontSize: int = 12, parent=None):
        super().__init__(parent)
        self.originalFontSize = fontSize
        self.windowScale = 1.0
        self.setMaxLength(len(expectedText))
        self.expectedText = expectedText
        self._recalculateWidth()
        self.setStyleSheet("""border-radius: 0px;""")
        self.setAlignment(Qt.AlignCenter)

    def _recalculateWidth(self):
        font_metrics = QFontMetrics(self.font())
        self.char_width = font_metrics.horizontalAdvance(self.expectedText+"9") # dodajemy "9" żeby mieć trochę marginesu, nie jest to "M" bo za dlugie, a to zalezy od skali i czcionki, wiec tak jest najlepiej
        self.setTextMargins(0, 0, 0, 0)
        self.setFixedWidth(self.char_width)

    def setFontSize(self, size: int):
        self.originalFontSize = size
        self._updateFont()

    def _updateFont(self):
        font = self.font()
        font.setPointSize(int(self.originalFontSize * self.windowScale))
        self.setFont(font)
        self._recalculateWidth()

    def setScale(self, scale: float):
        self.windowScale = scale
        self._updateFont()

    def setHighlightedColors(self, backgroundColor: QColor, textColor: QColor):
        pal = self.palette()
        pal.setColor(QPalette.All, QPalette.Highlight, backgroundColor)
        pal.setColor(QPalette.All, QPalette.HighlightedText, textColor)
        self.setPalette(pal)
