from View.ILevelView import ILevelView

from Utils.QBetterLabel import QBetterLabel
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

    def getVisualArea(self):
        label = QBetterLabel("\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0Visual Area\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0", 28)
        return label