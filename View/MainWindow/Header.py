from PySide6.QtWidgets import QHBoxLayout, QWidget, QPushButton
from Utils.QBetterLabel import QBetterLabel
from PySide6.QtCore import Qt

from View.IViewManager import IViewManager

class Header(QHBoxLayout):
    def __init__(self, viewManager: IViewManager):
        super().__init__()
        self.viewManager = viewManager
        
        self.setContentsMargins(10, 10, 10, 10)
        
        self.titleLabel = QBetterLabel("Numpy Froggy", 20)
        self.addWidget(self.titleLabel)
        self.addStretch(1)

        self.addLayout(self._getNavigationPanel())

    def _getNavigationPanel(self):
        otherLabel = QBetterLabel(f"Current level: {self.viewManager.getCurrentLevel()}", 16)
        
        leftButton = QPushButton("Previous")
        leftButton.clicked.connect(self.viewManager.switchToPreviousView)
        rightButton = QPushButton("Next")
        rightButton.clicked.connect(self.viewManager.switchToNextMenu)

        navigationLayout = QHBoxLayout()
        navigationLayout.addWidget(leftButton)
        navigationLayout.addWidget(otherLabel)
        navigationLayout.addWidget(rightButton)

        return navigationLayout