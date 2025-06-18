from view.ILevelViewSrategy import ILevelViewSrategy

from utils.QBetterLabel import QBetterLabel
from utils.QCodeSection import QCodeSection
from PySide6.QtCore import Qt, QEvent
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget, QLabel

from view.Header import Header
from view.Visualization.PlotWidget import PlotterWidget

import numpy as np

class DefaultLevelView(ILevelViewSrategy):
    def __init__(self, viewManager, level):
        self.level = level
        self.viewManager = viewManager

    def applyLevel(self, level):
        self.level = level

    def getView(self):
        mainLayout = QHBoxLayout()
        
        leftLayout = QVBoxLayout()
        leftLayout.setAlignment(Qt.AlignTop)

        leftLayout.addLayout(Header(self.viewManager))
        leftLayout.addWidget(self._getContentArea())
        leftLayout.addWidget(self._getCodeArea())
        
        mainLayout.addLayout(leftLayout)
        mainLayout.addWidget(self._getVisualArea())

        return mainLayout

    def _getContentArea(self):
        label = QBetterLabel(self.level.getLevelDescriptionHTML())
        return label
    
    def _getCodeArea(self):
        return QCodeSection(self.viewManager, self.level.getCodeTask())
        
    def _getVisualArea(self):
        plotter = PlotterWidget()
        array = np.random.randint(0, 4, (4, 4, 4))  # Remove after testing
        plotter.displayArray(array)
        #label = QBetterLabel("\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0Visual Area\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0", 28)
        return plotter
