from controller.IViewManager import IViewManager
from view.MainWindow import MainWindow
from model.Levelmpl import LevelExample
import sys

class Controller(IViewManager):
    
    levels = [
        LevelExample(),
        LevelExample(),
        LevelExample()
    ]

    def __init__(self):
        self.activeLevel = 0
        self._initializeWindow()
        pass

    def _initializeWindow(self):
        self.window = MainWindow(viewManager=self ,level=self.levels[self.activeLevel])
        self.window.show()

    def switchToPreviousLevel(self):
        print("Switching to previous level...")
        self.activeLevel = max(0, self.activeLevel-1)
        self.window.applyLevel(self.levels[self.activeLevel])
    
    def switchToNextLevel(self):
        print("Switching to next level...")
        self.activeLevel = min(len(self.levels)-1, self.activeLevel+1)
        self.window.applyLevel(self.levels[self.activeLevel])
    
    def getCurrentLevel(self):
        return self.activeLevel+1
    
    def check(self, answers : list[str]) -> bool:
        print("checking...")
        if(answers[0] == "4"):
            return True
        else:
            return False
