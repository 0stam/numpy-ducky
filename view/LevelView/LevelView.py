from view.ILevelView import ILevelView

from utils.QBetterLabel import QBetterLabel
from utils.QCodeSection import QCodeSection
from PySide6.QtCore import Qt, QEvent

class LevelView(ILevelView):
    def __init__(self, viewManager, level):
        self.level = level
        self.viewManager = viewManager

    def applyLevel(self, level):
        self.level = level

    def getContentArea(self):
        label = QBetterLabel(self.level.getLevelDescriptionHTML())
        return label
    
    def getCodeArea(self):
        return QCodeSection()
        

    def getVisualArea(self):
        label = QBetterLabel("\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0Visual Area\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0", 28)
        return label
