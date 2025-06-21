from PySide6.QtWidgets import QPushButton
from utils.IQResponsive import IQResponsive
from constants import Constants
from PySide6.QtCore import QSize

class QIconedPushButton(QPushButton, IQResponsive):

    def __init__(self, icon, iconSize: QSize,  parent=None):
        super().__init__(parent)
        self.setIcon(icon)
        self.setIconSize(iconSize)
        self.original_icon_size = iconSize
        self.setStyleSheet(f"color: {Constants.TEXT_COLOR}")

        self.window_scale = 1.0

    def set_scale(self, scale: float):
        self.window_scale = scale
        self._updateScale()

    def _updateScale(self):
        scaledSize = self.original_icon_size * self.window_scale
        self.setIconSize(scaledSize)
