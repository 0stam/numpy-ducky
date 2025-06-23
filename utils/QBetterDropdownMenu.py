from PySide6.QtWidgets import (
    QToolButton, QMenu, QWidgetAction, QWidget, QGridLayout,
    QGraphicsDropShadowEffect, QPushButton
)
from PySide6.QtCore import Qt, Signal, QPoint
from utils.IQResponsive import IQResponsive
from constants import Constants
from typing import List, Optional
from functools import partial


class QBetterDropdownMenu(QToolButton, IQResponsive):
    level_selected = Signal(int)

    _BTN_SIZE = 30
    _BTN_RADIUS = _BTN_SIZE // 2
    _GRID_COLUMNS = 4

    def __init__(self, text, font_size: int = 12, font_base = Constants.TEXT_FONT_BASE, parent=None):
        super().__init__(parent)
        self._levels: List[int] = []
        self._current: Optional[int] = None

        self.setText(text)
        self.setPopupMode(QToolButton.InstantPopup)
        self.setToolButtonStyle(Qt.ToolButtonTextOnly)
        self.window_scale = 1.0
        self._init_font(font_size, font_base)
        self._hide_menu_indicator()

        self._menu = QMenu(self)
        self._menu.setStyleSheet(f"""
            QMenu {{
                background-color: {Constants.BUTTON_COLOR};
            }}
        """
        )
        self.setMenu(self._menu)

        self._grid_widget = QWidget()
        self._grid_widget.setStyleSheet(
            "background-color: transparent;"
        )
        self._grid_layout = QGridLayout(self._grid_widget)
        self._grid_layout.setContentsMargins(10, 10, 10, 10)
        self._grid_layout.setSpacing(6)

        action = QWidgetAction(self._menu)
        action.setDefaultWidget(self._grid_widget)
        self._menu.addAction(action)


    def mousePressEvent(self, event):
        # Oblicz środek przycisku
        btn_rect = self.rect()
        global_pos = self.mapToGlobal(btn_rect.center())

        # Oblicz przesunięcie, żeby menu było wyśrodkowane względem przycisku
        menu_width = self._menu.sizeHint().width()
        popup_point = QPoint(global_pos.x() - menu_width // 2, global_pos.y() + self.height() // 2 + 5)

        # Otwórz menu ręcznie
        self._menu.popup(popup_point)


    def set_levels(self, levels: List[int]):
        self._clear_grid()
        self._levels = levels

        for idx, level in enumerate(levels):
            row, col = divmod(idx, self._GRID_COLUMNS)
            button = QPushButton(str(level), self._grid_widget)
            button.setFlat(True)
            button.setFixedSize(self._BTN_SIZE, self._BTN_SIZE)
            button.setStyleSheet(self._style_for_button(level))
            button.clicked.connect(partial(self._on_level_clicked, level))
            self._grid_layout.addWidget(button, row, col)


    def set_current_level(self, level: int):
        self._current = level
        self.setText(f"Level: {level}")
        self.set_levels(self._levels)


    def _on_level_clicked(self, level: int):
        self._menu.hide()
        self.set_current_level(level)
        self.level_selected.emit(level)


    def set_scale(self, scale: float):
        self.window_scale = scale
        self._update_font()


    def set_font_size(self, size: int):
        self.originalFontSize = size
        self._update_font()


    def _update_font(self):
        f = self.font()
        f.setPointSize(int(self.originalFontSize * self.window_scale))
        self.setFont(f)


    def _init_font(self, size: int, font_base) -> None:
        self.originalFontSize = size
        self.setFont(font_base)
        self._update_font()


    def _hide_menu_indicator(self):
        self.setStyleSheet("QToolButton::menu-indicator { width: 0px; height: 0px; image: none; }")


    def _clear_grid(self):
        while self._grid_layout.count():
            item = self._grid_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)

    
    def _style_for_button(self, level: int) -> str:
        bg_color = Constants.BAKCGORUND_COLOR if level == self._current else "#333333"
        fg_color = Constants.CODE_INPUT_BACKGROUND

        return (
            f"border-radius: {self._BTN_RADIUS}px;"
            f"background-color: {bg_color};"
            f"color: {fg_color};"
            "font-weight: bold;"
        )