from typing import Optional, Sequence, List
from view.ILevelViewSrategy import ILevelViewSrategy

from utils.QBetterLabel import QBetterLabel
from utils.QCodeSection import QCodeSection
from PySide6.QtCore import Qt, QEvent
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget, QLabel

from view.Header import Header
from view.LevelView.ILevelView import ILevelView
from view.Visualization.PlotWidget import PlotterWidget

import numpy as np

class DefaultLevelView(ILevelView):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        mainLayout = QHBoxLayout(self)
        
        leftLayout = QVBoxLayout()
        leftLayout.setAlignment(Qt.AlignTop)

        leftLayout.addLayout(self._getHeader())
        leftLayout.addWidget(self._getContentArea())
        leftLayout.addWidget(self._getCodeArea())
        leftLayout.addWidget(self._getErrorArea())
        
        mainLayout.addLayout(leftLayout)
        mainLayout.addWidget(self._getVisualArea())

        self.setLayout(mainLayout)

    def updateLevel(
        self,
        levelName: int|str,
        prevAvailable: bool,
        nextAvailable: bool,
        htmlDescription: str,
        codeSection: list
    ) -> None:
        self.header.updateNavigationPanel(levelName, True, True)
        self.contentArea.setText(htmlDescription)
        self.codeArea.updateFragments(codeSection)
        self.updateError()

    def updateUserSelection(self, arr: np.ndarray, axisOrder: Optional[Sequence[int]]) -> None:
        self.visualArea.plot(arr, axisOrder)

    def updateIsLevelCorrect(self, isCorrect: bool) -> None:
        pass

    def updateError(self, errorMessage: str = "") -> None:
        self.errorArea.setText(errorMessage)

    def _getHeader(self) -> Header:
        self.header = Header()
        self.header.previousClicked.connect(self.previousClicked.emit)
        self.header.nextClicked.connect(self.nextClicked.emit)

        return self.header

    def _getContentArea(self) -> QBetterLabel:
        self.contentArea = QBetterLabel("")
        return self.contentArea
    
    def _getCodeArea(self) -> QCodeSection:
        self.codeArea = QCodeSection([])
        self.codeArea.codeSubmitted.connect(self.codeSubmitted.emit)
        self.codeArea.nextClicked.connect(self.nextClicked.emit)

        return self.codeArea

    def _getVisualArea(self) -> PlotterWidget:
        self.visualArea = PlotterWidget()

        return self.visualArea
    
    def _getErrorArea(self) -> QBetterLabel:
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
