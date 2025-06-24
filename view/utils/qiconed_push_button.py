from PySide6.QtWidgets import QPushButton, QWidget
from view.utils.qresponsive_interface import IQResponsive
from constants import Constants
from PySide6.QtCore import QSize
from PySide6.QtGui import QIcon

class QIconedPushButton(QPushButton, IQResponsive):

    def __init__(self, icon: QIcon, icon_size: QSize,  parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setIcon(icon)
        self.setIconSize(icon_size)
        self.original_icon_size = icon_size
        self.setStyleSheet(f"color: {Constants.TEXT_COLOR}; border: none; background-color: transparent;")

        self.window_scale = 1.0

    def set_scale(self, scale: float) -> None:
        self.window_scale = scale
        self._update_scale()

    def _update_scale(self) -> None:
        scaled_size = self.original_icon_size * self.window_scale
        self.setIconSize(scaled_size)
