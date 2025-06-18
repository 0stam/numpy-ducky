from PySide6.QtWidgets import QWidget
from view.IViewManager import IViewManager
from model.ILevel import ILevel

class ILevelView(QWidget):
    def __init__(self, viewManager: IViewManager, level: ILevel):
        raise NotImplementedError("This class should not be instantiated directly. Use a subclass instead.")

    def applyLevel(self, level: ILevel):
        raise NotImplementedError("This method should be overridden by subclasses.")

    def getContentArea(self) -> QWidget:
        raise NotImplementedError("This method should be overridden by subclasses.")
    
    def getCodeArea(self):
        raise NotImplementedError("This method should be overridden by subclasses.")
    
    def getVisualArea(self) -> QWidget:
        raise NotImplementedError("This method should be overridden by subclasses.")
