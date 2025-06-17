from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget, QLabel
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt
from View.IViewManager import IViewManager
from Constants import Constants

from View.ILevelView import ILevelView
from View.LevelView.LevelView import LevelView
from Model.Levelmpl import LevelExample

from Utils.QResponsiveWindow import QResponsiveWindow
from Utils.QBetterLabel import QBetterLabel

from View.MainWindow.Header import Header

class MainWindow(QResponsiveWindow, IViewManager):
    
    def __init__(self):
        QResponsiveWindow.__init__(self)
        IViewManager.__init__(self)
        self.view: ILevelView = LevelView(self, level=LevelExample())
        
        self.setWindowTitle("Numpy Ducky")
        self.setStyleSheet(f"background-color: {Constants.BAKCGORUND_COLOR};")

        mainWidget = QWidget()
        mainWidget.setContentsMargins(10, 5, 10, 5)
        mainWidget.setLayout(self._createLayout())
        self.setCentralWidget(mainWidget)

    def _createLayout(self):
        mainLayout = QHBoxLayout()
        
        leftLayout = QVBoxLayout()
        leftLayout.setAlignment(Qt.AlignTop)
        leftLayout.addLayout(Header(self))
        leftLayout.addWidget(self.view.getContentArea())
        leftLayout.addWidget(self.view.getCodeArea())
        
        mainLayout.addLayout(leftLayout)
        mainLayout.addWidget(self.view.getVisualArea())

        return mainLayout
    
    def switchToPreviousView(self):
        print("Switching to the previous view...")

    def switchToNextMenu(self):
        print("Switching to the next menu...")

    def getCurrentLevel(self):
        return 1