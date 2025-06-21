from typing import Optional, Sequence

from utils.QBetterLabel import QBetterLabel
from utils.QCodeSection import QCodeSection
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout

from view.Header import Header
from view.LevelView.ILevelView import ILevelView
from view.Visualization.PlotWidget import PlotterWidget

import numpy as np

class DefaultLevelView(ILevelView):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        main_layout = QHBoxLayout(self)
        
        left_layout = QVBoxLayout()
        left_layout.setAlignment(Qt.AlignTop)

        left_layout.addLayout(self._get_header())
        left_layout.addWidget(self._get_content_area())
        left_layout.addWidget(self._get_code_area())
        left_layout.addWidget(self._get_error_area())
        
        main_layout.addLayout(left_layout)
        main_layout.addWidget(self._get_visual_area())

        self.setLayout(main_layout)

    def updateLevel(
        self,
        level_name: int|str,
        prev_available: bool,
        next_available: bool,
        html_description: str,
        code_section: list
    ) -> None:
        self.header.updateNavigationPanel(level_name, True, True)
        self.content_area.setText(html_description)
        self.code_area.update_fragments(code_section)
        self.update_error()

    def update_user_selection(self, arr: np.ndarray, axis_order: Optional[Sequence[int]]) -> None:
        self.visualArea.plot(arr, axis_order)

    def update_is_level_correct(self, is_correct: bool) -> None:
        pass

    def update_error(self, error_message: str = "") -> None:
        self.errorArea.setText(error_message)

    def _get_header(self) -> Header:
        self.header = Header()
        self.header.previousClicked.connect(self.previousClicked.emit)
        self.header.nextClicked.connect(self.nextClicked.emit)

        return self.header

    def _get_content_area(self) -> QBetterLabel:
        self.content_area = QBetterLabel("")
        return self.content_area
    
    def _get_code_area(self) -> QCodeSection:
        self.code_area = QCodeSection([])
        self.code_area.codeSubmitted.connect(self.codeSubmitted.emit)
        self.code_area.nextClicked.connect(self.nextClicked.emit)

        return self.code_area

    def _get_visual_area(self) -> PlotterWidget:
        self.visualArea = PlotterWidget()

        return self.visualArea
    
    def _get_error_area(self) -> QBetterLabel:
        self.errorArea = QBetterLabel("", fontSize=10)
        self.errorArea.setTextColor("red")

        return self.errorArea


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
