from PySide6.QtWidgets import QPushButton
from view.utils.IQResponsive import IQResponsive
from constants import Constants
from PySide6.QtCore import QSize

class QIconedPushButton(QPushButton, IQResponsive):

    def __init__(self, icon, icon_size: QSize,  parent=None):
        super().__init__(parent)
        self.setIcon(icon)
        self.setIconSize(icon_size)
        self.original_icon_size = icon_size
        self.setStyleSheet(f"color: {Constants.TEXT_COLOR}; border: none; background-color: transparent;")

        self.window_scale = 1.0

    def set_scale(self, scale: float):
        self.window_scale = scale
        self._update_scale()

    def _update_scale(self):
        scaled_size = self.original_icon_size * self.window_scale
        self.setIconSize(scaled_size)
