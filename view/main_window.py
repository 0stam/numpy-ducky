from typing import Optional
from PySide6.QtWidgets import QWidget
from constants import Constants

from view.utils.qresponsive_window import QResponsiveWindow
from view.level_view.default_level_view import DefaultLevelView
from view.level_view.level_view_interface import ILevelView
from PySide6.QtGui import QIcon

class MainWindow(QResponsiveWindow):
    
    def __init__(self) -> None:
        QResponsiveWindow.__init__(self)
        
        self.setWindowTitle("Numpy Ducky")
        self.setStyleSheet(f"background-color: {Constants.BAKCGORUND_COLOR};")

        self.main_widget = QWidget()
        self.main_widget.setContentsMargins(5, 5, 5, 5)
        self.setCentralWidget(self.main_widget)

        self.setWindowIcon(QIcon("assets/images/logo.png"))

    def init_level_view(self, level_view: Optional[ILevelView]=None) -> ILevelView:
        if level_view:
            self.level_view = level_view
        else:
            self.level_view = DefaultLevelView()

        self.setCentralWidget(self.level_view)
        self.level_view.update()
        self._update_responsive_labels()

        return self.level_view
