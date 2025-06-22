from PySide6.QtWidgets import QHBoxLayout
from utils.QBetterLabel import QBetterLabel
from PySide6.QtCore import QSize, Signal
from PySide6.QtGui import QIcon
from utils.QIconedPushButton import QIconedPushButton


class Header(QHBoxLayout):
    next_clicked = Signal()
    previous_clicked = Signal()

    def __init__(self):
        super().__init__()
        
        self.setContentsMargins(10, 10, 10, 10)

        self.addWidget(QBetterLabel("Numpy Ducky", 20))
        self.addStretch(1)
        self.addLayout(self._get_navigation_panel())

    def update_navigation_panel(self, level: int|str, prev_available: bool, next_available: bool) -> None:
        self.level_label.setText(f"Level: {level}")
        self.left_button.setEnabled(prev_available)
        self.right_button.setEnabled(next_available)

    def _get_navigation_panel(self):
        self.level_label = QBetterLabel("", 16)
        
        self.left_button = QIconedPushButton(QIcon("assets/images/previous.svg"), QSize(24, 24))
        self.left_button.clicked.connect(self.previous_clicked.emit)
        self.right_button = QIconedPushButton(QIcon("assets/images/next.svg"), QSize(24, 24))
        self.right_button.clicked.connect(self.next_clicked.emit)

        navigation_layout = QHBoxLayout()
        navigation_layout.addWidget(self.left_button)
        navigation_layout.addWidget(self.level_label)
        navigation_layout.addWidget(self.right_button)

        return navigation_layout
