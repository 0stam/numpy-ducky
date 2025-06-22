from typing import Optional, Sequence

from utils.QBetterLabel import QBetterLabel
from utils.QCodeSection import QCodeSection
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget, QSplitter

from view.Header import Header
from view.LevelView.ILevelView import ILevelView
from view.Visualization.PlotWidget import PlotterWidget

import numpy as np

class DefaultLevelView(ILevelView):
    def __init__(self, *args, **kwargs):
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

    def _get_content_area(self) -> QBetterLabel:
        self.content_area = QBetterLabel("")
        return self.content_area
    
    def _get_code_area(self) -> QCodeSection:
        self.code_area = QCodeSection([])
        self.code_area.code_submitted.connect(self.code_submitted.emit)
        self.code_area.next_clicked.connect(self.next_clicked.emit)

        return self.code_area

    def _get_visual_area(self) -> PlotterWidget:
        self.visual_area = PlotterWidget()

        return self.visual_area
    
    def _get_error_area(self) -> QBetterLabel:
        self.error_area = QBetterLabel("", font_size=10)
        self.error_area.set_text_color("red")

        return self.error_area


#class DefaultLevelView(ILevelViewSrategy):
#    def __init__(self, viewManager, level):
#        self.level = level
#        self.viewManager = viewManager
#
#    def applyLevel(self, level):
#        self.level = level
#
#    def getView(self):
#        mainLayout = QHBoxLayout()
#        
#        leftLayout = QVBoxLayout()
#        leftLayout.setAlignment(Qt.AlignTop)
#
#        leftLayout.addLayout(Header(self.viewManager))
#        leftLayout.addWidget(self._getContentArea())
#        leftLayout.addWidget(self._getCodeArea())
#        
#        mainLayout.addLayout(leftLayout)
#        mainLayout.addWidget(self._getVisualArea())
#
#        return mainLayout
#
#    def _getContentArea(self):
#        label = QBetterLabel(self.level.getLevelDescriptionHTML())
#        return label
#    
#    def _getCodeArea(self):
#        return QCodeSection(self.viewManager, self.level.getCodeTask())
#        
#    def _getVisualArea(self):
#        plotter = PlotterWidget()
#        array = np.random.randint(0, 4, (3, 7))  # Remove after testing
#        plotter.plot(array)
#        #label = QBetterLabel("\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0Visual Area\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0", 28)
#        return plotter
