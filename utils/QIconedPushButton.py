from PySide6.QtWidgets import QPushButton
from utils.IQResponsive import IQResponsive
from constants import Constants
from PySide6.QtGui import QIcon
from PySide6.QtCore import QSize

class QIconedPushButton(QPushButton, IQResponsive):

    def __init__(self, icon, iconSize: QSize,  parent=None):
        super().__init__(parent)
        self.setIcon(icon)
        self.setIconSize(iconSize)
        self.originalIconSize = iconSize
        self.setStyleSheet(f"color: {Constants.TEXT_COLOR}")

        self.windowScale = 1.0

    def setScale(self, scale: float):
        self.windowScale = scale
        self._updateScale()

    def _updateScale(self):
        scaledSize = self.originalIconSize * self.windowScale
        self.setIconSize(scaledSize)
