from PySide6.QtWidgets import QMainWindow, QWidget

from view.utils.qresponsive_interface import IQResponsive
from PySide6.QtGui import QResizeEvent

class QResponsiveWindow(QMainWindow):

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.reference_window_hheight = 540
        self.reference_window_width = 960
        self.reference_dpi = 96.0
        self.min_scale = 0.75
        self.max_scale = 2

        self._update_window_scale()
        self._update_responsive_labels()

    def get_window_scale(self) -> float:
        return self.window_scale

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._update_window_scale()
        self._update_responsive_labels()

    def _update_window_scale(self) -> None:
        scale_h = self.height() / self.reference_window_hheight
        scale_w = self.width() / self.reference_window_width

        dpi_scale = self.screen().logicalDotsPerInch() / self.reference_dpi

        scaled_h = max(scale_h, self.min_scale) * dpi_scale
        scaled_w = max(scale_w, self.min_scale) * dpi_scale

        self.window_scale = min(scaled_w, scaled_h, self.max_scale)

    def _update_responsive_labels(self) -> None:
        for label in self.findChildren(IQResponsive):
            label.set_scale(self.window_scale)
