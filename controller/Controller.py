from controller.IViewManager import IViewManager
from utils.QCodeSection import InputFragment, TextFragment
from view.LevelView.ILevelView import ILevelView
from view.MainWindow import MainWindow
from model.Levelmpl import LevelExample
import sys
import numpy as np

class Controller(IViewManager):
    def __init__(self):
        self.active_level = 0

        self.window = self._create_window()
        self.level_view = self._create_level_view()

        self.change_level(self.active_level)

    def change_level(self, idx: int) -> None:
        # TODO: level from backend
        # TODO: array from backend

        self.level_view.updateLevel(
            idx,
            True,
            True,
            "Some excellent content here",
            [[TextFragment("arr["), InputFragment(10), TextFragment("]")]]
        )

        self.level_view.updateUserSelection(np.random.randint(0, 4, (4, 4, 4)), None)
        self.window._updateResponsiveLabels()  # Can be removed if the code section regeneration logic is improved

    def on_previous_level_clicked(self):
        if self.active_level > 0:
            self.active_level -= 1
            self.change_level(self.active_level)

    def on_next_level_clicked(self):
        # TODO: check max valid level from backend
        self.active_level += 1
        self.change_level(self.active_level)

    def on_code_submitted(self, code: list[str]):
        # TODO: validate user code and update selection
        pass

    def _create_window(self) -> MainWindow:
        window = MainWindow()
        window.show()

        return window

    def _create_level_view(self) -> ILevelView:
        level_view = self.window.initLevelView()
        level_view.updateLevel("1", True, True, "Some content here", [])
        level_view.previousClicked.connect(self.on_previous_level_clicked)
        level_view.nextClicked.connect(self.on_next_level_clicked)
        level_view.codeSubmitted.connect(self.on_code_submitted)

        return level_view
