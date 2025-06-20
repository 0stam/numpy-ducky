from PySide6.QtWidgets import QHBoxLayout, QWidget, QPushButton
from utils.QBetterLabel import QBetterLabel
from PySide6.QtCore import QSize, Signal
from PySide6.QtGui import QIcon
from constants import Constants
from utils.QIconedPushButton import QIconedPushButton

from controller.IViewManager import IViewManager

class Header(QHBoxLayout):
    nextClicked = Signal()
    previousClicked = Signal()

    def __init__(self):
        super().__init__()
        
        self.setContentsMargins(10, 10, 10, 10)

        self.addWidget(QBetterLabel("Numpy Ducky", 20))
        self.addStretch(1)
        self.addLayout(self._getNavigationPanel())

    def updateNavigationPanel(self, level: int|str, prevAvailable: bool, nextAvailable: bool) -> None:
        self.levelLabel.setText(f"Level: {level}")

    def _getNavigationPanel(self):
        self.levelLabel = QBetterLabel("", 16)
        
        self.leftButton = QIconedPushButton(QIcon("assets/images/previous.svg"), QSize(24, 24))
        self.leftButton.clicked.connect(self.previousClicked.emit)
        self.rightButton = QIconedPushButton(QIcon("assets/images/next.svg"), QSize(24, 24))
        self.rightButton.clicked.connect(self.nextClicked.emit)

        navigationLayout = QHBoxLayout()
        navigationLayout.addWidget(self.leftButton)
        navigationLayout.addWidget(self.levelLabel)
        navigationLayout.addWidget(self.rightButton)

        return navigationLayout
