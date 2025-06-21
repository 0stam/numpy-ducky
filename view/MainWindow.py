from typing import Optional
from PySide6.QtWidgets import QWidget
from constants import Constants

from utils.QResponsiveWindow import QResponsiveWindow
from view.LevelView.DefaultLevelView import DefaultLevelView
from view.LevelView.ILevelView import ILevelView

class MainWindow(QResponsiveWindow):
    
    def __init__(self):
        QResponsiveWindow.__init__(self)
        
        self.setWindowTitle("Numpy Ducky")
        self.setStyleSheet(f"background-color: {Constants.BAKCGORUND_COLOR};")

        self.main_widget = QWidget()
        self.main_widget.setContentsMargins(5, 5, 5, 5)
        self.setCentralWidget(self.main_widget)

    def init_level_view(self, level_view: Optional[ILevelView]=None) -> ILevelView:
        if level_view:
            self.level_view = level_view
        else:
            self.level_view = DefaultLevelView()

        self.setCentralWidget(self.level_view)
        self.level_view.update()
        self._update_responsive_labels()

        return self.level_view

#    def _updateLayout(self):
#        old_layout = self.mainWidget.layout()
#        if old_layout:
#            QWidget().setLayout(old_layout)
#
#        new_layout = self.levelView.getView()
#        self.mainWidget.setLayout(new_layout)
#        self.setCentralWidget(self.mainWidget)
#        self.mainWidget.update()
#        self._updateResponsiveLabels()
#
#    
#    def applyLevelViewStrategy(self, level, levelViewStrategy: ILevelViewSrategy = DefaultLevelView):
#        self.levelView = levelViewStrategy(self.viewManager, level)
#        self._updateLayout()
#
#    def applyLevel(self, level):
#        self.levelView.applyLevel(level)
#        self._updateLayout()
#
