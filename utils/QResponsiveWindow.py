from PySide6.QtWidgets import QMainWindow

from utils.IQResponsive import IQResponsive

class QResponsiveWindow(QMainWindow):
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.referenceWindowHeight = 540
        self.referenceWindowWidth = 960
        self.referenceDPI = 96.0
        self.minScale = 0.75
        self.maxScale = 2

        self._updateWindowScale()
        self._updateResponsiveLabels()

    def getWindowScale(self):
        return self.window_scale

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._updateWindowScale()
        self._updateResponsiveLabels()
    
    def _updateWindowScale(self):
        scale_h = self.height() / self.referenceWindowHeight
        scale_w = self.width() / self.referenceWindowWidth

        dpi_scale = self.screen().logicalDotsPerInch() / self.referenceDPI

        scaled_h = max(scale_h, self.minScale) * dpi_scale
        scaled_w = max(scale_w, self.minScale) * dpi_scale

        self.window_scale = min(scaled_w, scaled_h, self.maxScale)

    def _updateResponsiveLabels(self):
        for label in self.findChildren(IQResponsive):
            label.set_scale(self.window_scale)
