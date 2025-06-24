from PySide6.QtWidgets import QLineEdit, QWidget
from view.utils.qresponsive_interface import IQResponsive
from PySide6.QtGui import QFontMetrics, QColor, QPalette
from PySide6.QtCore import QTimer, Qt

class QInlineEdit(QLineEdit, IQResponsive):
    def __init__(self, length: int, font_size: int = 12, parent: QWidget | None = None, auto_focus: bool = True) -> None:
        super().__init__(parent)
        self.length = length
        self.originalFontSize = font_size
        self.window_scale = 1.0
        self._recalculate_width()
        self.setStyleSheet("""border-radius: 0px;""")
        self.setAlignment(Qt.AlignCenter)

        if auto_focus:
            QTimer.singleShot(0, self._focus)

    def _recalculate_width(self) -> None:
        font_metrics = QFontMetrics(self.font())
        self.char_width = font_metrics.horizontalAdvance("M" * self.length + "9") # dodajemy "9" żeby mieć trochę marginesu, nie jest to "M" bo za dlugie, a to zalezy od skali i czcionki, wiec tak jest najlepiej
        self.setTextMargins(0, 0, 0, 0)
        self.setFixedWidth(self.char_width)

    def set_font_size(self, size: int) -> None:
        self.originalFontSize = size
        self._update_font()

    def _update_font(self) -> None:
        font = self.font()
        font.setPointSize(int(self.originalFontSize * self.window_scale))
        self.setFont(font)
        self._recalculate_width()

    def _focus(self) -> None:
        self.setFocus(Qt.OtherFocusReason)

    def set_scale(self, scale: float) -> None:
        self.window_scale = scale
        self._update_font()

    def set_highlighted_colors(self, background_color: QColor, text_color: QColor) -> None:
        pal = self.palette()
        pal.setColor(QPalette.All, QPalette.Highlight, background_color)
        pal.setColor(QPalette.All, QPalette.HighlightedText, text_color)
        self.setPalette(pal)

