from typing import Optional
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget, QLabel
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt
from constants import Constants

from utils.QResponsiveWindow import QResponsiveWindow
from utils.QBetterLabel import QBetterLabel
from view.LevelView.DefaultLevelView import DefaultLevelView
from view.ILevelViewSrategy import ILevelViewSrategy

from view.Header import Header
from view.LevelView.ILevelView import ILevelView

class MainWindow(QResponsiveWindow):
    
    def __init__(self):
        QResponsiveWindow.__init__(self)
        
        self.setWindowTitle("Numpy Ducky")
        self.setStyleSheet(f"background-color: {Constants.BAKCGORUND_COLOR};")

        self.mainWidget = QWidget()
        self.mainWidget.setContentsMargins(5, 5, 5, 5)
        self.setCentralWidget(self.mainWidget)

    def initLevelView(self, levelView: Optional[ILevelView]=None) -> ILevelView:
        if levelView:
            self.levelView = levelView
        else:
            self.levelView = DefaultLevelView()

        self.setCentralWidget(self.levelView)
        self.levelView.update()
        self._updateResponsiveLabels()

        return self.levelView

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
