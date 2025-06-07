from PySide6.QtWidgets import QMainWindow

from Utils.QBetterLabel import QBetterLabel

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
        return self.windowScale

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

        self.windowScale = min(scaled_w, scaled_h, self.maxScale)



    def _updateResponsiveLabels(self):
        print(f"Window scale: {self.windowScale}")
        for label in self.findChildren(QBetterLabel):
            label._setScale(self.windowScale)