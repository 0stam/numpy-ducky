from PySide6.QtWidgets import QWidget, QLayout
from controller.IViewManager import IViewManager
from model.ILevel import ILevel

class ILevelViewSrategy(QWidget):
    def __init__(self, viewManager: IViewManager, level: ILevel):
        raise NotImplementedError("This class should not be instantiated directly. Use a subclass instead.")

    def applyLevel(self, level: ILevel):
        raise NotImplementedError("This method should be overridden by subclasses.")

    def getView(self) -> QLayout:
        raise NotImplementedError("This method should be overridden by subclasses.")
