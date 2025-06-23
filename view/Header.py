from PySide6.QtWidgets import QHBoxLayout
from utils.QBetterLabel import QBetterLabel
from PySide6.QtCore import QSize, Signal
from PySide6.QtGui import QIcon
from utils.QIconedPushButton import QIconedPushButton
from utils.QBetterDropdownMenu import QBetterDropdownMenu
from constants import Constants
from utils.paths import get_asset_path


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
        if prev_available != self.left_button.isEnabled():
            self.left_button.setEnabled(prev_available)

            if prev_available:
                self.left_button.setIcon(QIcon(get_asset_path("images/previous.svg")))
            else:
                self.left_button.setIcon(QIcon(get_asset_path("images/previous_disabled.svg")))
        
        if next_available != self.right_button.isEnabled():
            self.right_button.setEnabled(next_available)

            if next_available:
                self.right_button.setIcon(QIcon(get_asset_path("images/next.svg")))
            else:
                self.right_button.setIcon(QIcon(get_asset_path("images/next_disabled.svg")))

        self.level_selector.set_current_level(level)

    def _get_navigation_panel(self):
        self.level_selector = QBetterDropdownMenu("", 12)

        self.level_selector.level_selected.connect(self.level_selected.emit)

        self.level_selector.setStyleSheet(f"""
            QToolButton {{
                color: white;
                border: none;
                padding: 3px;
                background-color: {Constants.BUTTON_COLOR};
            }}

            QToolButton::menu-indicator {{ 
                width: 0px; 
                height: 0px; 
                image: none; 
            }}

            QToolButton:hover {{
                background-color: {Constants.BUTTON_HOVER_COLOR};
            }}
        """)
        
        self.left_button = QIconedPushButton(QIcon(get_asset_path("images/previous.svg")), QSize(18, 18))
        self.left_button.clicked.connect(self.previous_clicked.emit)

        self.left_button.setStyleSheet(f"""
            QPushButton {{
                border: none; 
                background-color: {Constants.BUTTON_COLOR}; 
                color: white;
                padding: 3px;
                border-top-left-radius: 10px;
                border-bottom-left-radius: 10px;
                transition: all 0.3s;
            }}

            QPushButton:hover {{
                background-color: {Constants.BUTTON_HOVER_COLOR};
            }}        
        """)
        
        
        self.right_button = QIconedPushButton(QIcon(get_asset_path("images/next.svg")), QSize(18, 18))
        self.right_button.clicked.connect(self.next_clicked.emit)

        self.right_button.setStyleSheet(f"""
            QPushButton {{
                border: none; 
                background-color: {Constants.BUTTON_COLOR}; 
                color: white;
                padding: 3px;
                border-top-right-radius: 10px;
                border-bottom-right-radius: 10px;
                transition: all 0.3s;
            }}

            QPushButton:hover {{
                background-color: {Constants.BUTTON_HOVER_COLOR};
            }}        
        """)

        navigation_layout = QHBoxLayout()
        navigation_layout.addWidget(self.left_button)
        navigation_layout.addWidget(self.level_selector)
        navigation_layout.addWidget(self.right_button)

        return navigation_layout
