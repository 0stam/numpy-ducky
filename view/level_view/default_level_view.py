from typing import Optional, Sequence

from view.utils.qresponsive_label import QResponsiveLabel
from view.utils.qcode_section import QCodeSection
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget, QSplitter

from view.header import Header
from view.level_view.level_view_interface import ILevelView
from view.visualization.plotter_widget import PlotterWidget

import numpy as np

class DefaultLevelView(ILevelView):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)

        splitter = QSplitter(Qt.Horizontal, self)
        main_layout = QHBoxLayout(self)
        
        self.left_widget = QWidget(self)
        left_layout = QVBoxLayout(self.left_widget)
        left_layout.setAlignment(Qt.AlignTop)

        left_layout.addLayout(self._get_header())
        left_layout.addWidget(self._get_content_area())
        left_layout.addWidget(self._get_code_area())
        left_layout.addWidget(self._get_error_area())
        
        splitter.addWidget(self.left_widget)
        splitter.addWidget(self._get_visual_area())
        splitter.setSizes([self.width()//2, self.width()//2])
        main_layout.addWidget(splitter)

        self.setLayout(main_layout)

        self.content_area.setWordWrap(True)
        self.error_area.setWordWrap(True)


    def update_level(
        self,
        level_name: int|str,
        prev_available: bool,
        next_available: bool,
        html_description: str,
        code_section: list
    ) -> None:
        self.header.update_navigation_panel(level_name, prev_available, next_available)
        self.content_area.setText(html_description)
        self.code_area.update_fragments(code_section)
        self.update_error()

    def update_user_selection(self, arr: np.ndarray, axis_order: Optional[Sequence[int]]) -> None:
        self.visual_area.plot(arr, axis_order)

    def update_is_level_correct(self, is_correct: bool | None = None) -> None:
        if is_correct is None:
            self.code_area.reset_next_button()
        else:
            self.code_area.update_button(is_correct)

    def update_error(self, error_message: str = "") -> None:
        self.error_area.setText(error_message)

    def set_levels(self, levels_amount: int) -> None:
        self.header.set_levels(list(range(levels_amount)))

    def _get_header(self) -> Header:
        self.header = Header()
        self.header.previous_clicked.connect(self.previous_clicked.emit)
        self.header.next_clicked.connect(self.next_clicked.emit)
        self.header.level_selected.connect(self.level_selected.emit)

        return self.header

    def _get_content_area(self) -> QResponsiveLabel:
        self.content_area = QResponsiveLabel("")
        return self.content_area
    
    def _get_code_area(self) -> QCodeSection:
        self.code_area = QCodeSection([])
        self.code_area.code_submitted.connect(self.code_submitted.emit)
        self.code_area.next_clicked.connect(self.next_clicked.emit)

        return self.code_area

    def _get_visual_area(self) -> PlotterWidget:
        self.visual_area = PlotterWidget()

        return self.visual_area
    
    def _get_error_area(self) -> QResponsiveLabel:
        self.error_area = QResponsiveLabel("", font_size=10)
        self.error_area.set_text_color("red")

        return self.error_area
