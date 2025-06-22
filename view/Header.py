from PySide6.QtWidgets import QHBoxLayout
from utils.QBetterLabel import QBetterLabel
from PySide6.QtCore import QSize, Signal
from PySide6.QtGui import QIcon
from utils.QIconedPushButton import QIconedPushButton
from utils.QBetterDropdownMenu import QBetterDropdownMenu


class Header(QHBoxLayout):
    next_clicked = Signal()
    previous_clicked = Signal()
    level_selected = Signal(int)

    def __init__(self):
        super().__init__()
        
        self.setContentsMargins(10, 10, 10, 10)

        self.addWidget(QBetterLabel("Numpy Ducky", 20))
        self.addStretch(1)
        self.addLayout(self._get_navigation_panel())

    def set_levels(self, levels: list[int]):
        self.level_selector.set_levels(levels)
        self.level_selector.set_current_level(levels[0])

    def update_navigation_panel(self, level: int, prev_available: bool, next_available: bool) -> None:
        self.left_button.setEnabled(prev_available)
        self.right_button.setEnabled(next_available)
        self.level_selector.set_current_level(level)

    def _get_navigation_panel(self):
        self.level_selector = QBetterDropdownMenu("", 16)
        self.level_selector.level_selected.connect(self.level_selected.emit)
        
        self.left_button = QIconedPushButton(QIcon("assets/images/previous.svg"), QSize(24, 24))
        self.left_button.clicked.connect(self.previous_clicked.emit)
        self.right_button = QIconedPushButton(QIcon("assets/images/next.svg"), QSize(24, 24))
        self.right_button.clicked.connect(self.next_clicked.emit)

        navigation_layout = QHBoxLayout()
        navigation_layout.addWidget(self.left_button)
        navigation_layout.addWidget(self.level_selector)
        navigation_layout.addWidget(self.right_button)

        return navigation_layout
