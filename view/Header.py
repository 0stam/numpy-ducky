from PySide6.QtWidgets import QHBoxLayout, QWidget, QPushButton
from utils.QBetterLabel import QBetterLabel
from PySide6.QtCore import QSize
from PySide6.QtGui import QIcon
from constants import Constants
from utils.QIconedPushButton import QIconedPushButton

from controller.IViewManager import IViewManager

class Header(QHBoxLayout):
    def __init__(self, viewManager: IViewManager):
        super().__init__()
        self.viewManager = viewManager
        
        self.setContentsMargins(10, 10, 10, 10)

        self.addWidget(QBetterLabel("Numpy Ducky", 20))
        self.addStretch(1)
        self.addLayout(self._getNavigationPanel())

    def _getNavigationPanel(self):
        levelLabel = QBetterLabel(f"Level {self.viewManager.getCurrentLevel()}", 16)
        
        leftButton = QIconedPushButton(QIcon("assets/images/previous.svg"), QSize(24, 24))
        leftButton.clicked.connect(self.viewManager.switchToPreviousLevel)
        rightButton = QIconedPushButton(QIcon("assets/images/next.svg"), QSize(24, 24))
        rightButton.clicked.connect(self.viewManager.switchToNextLevel)

        navigationLayout = QHBoxLayout()
        navigationLayout.addWidget(leftButton)
        navigationLayout.addWidget(levelLabel)
        navigationLayout.addWidget(rightButton)

        return navigationLayout
