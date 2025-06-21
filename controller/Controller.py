from controller.IViewManager import IViewManager
from utils.QCodeSection import InputFragment, TextFragment
from view.LevelView.ILevelView import ILevelView
from view.MainWindow import MainWindow
from model.Levelmpl import LevelExample
from backend.factory.ControllerFactory import ControllerFactory
import sys
import numpy as np

class Controller(IViewManager):
    def __init__(self):
        self.backend = ControllerFactory.create_level_controller()
        self.active_level = 0

        self.window = self._create_window()
        self.level_view = self._create_level_view()

        self.change_level(self.active_level)

    def change_level(self, idx: int) -> None:
        level = self.backend.get_level_detail(idx)
        self.level_view.updateLevel(
            idx,
            True,
            True,
            level.description,
            [[TextFragment("arr["), InputFragment(10), TextFragment("]")]]
        )

        self.level_view.updateUserSelection(self.backend.get_solution_mask_array(idx), level.axis_order)
        self.window._updateResponsiveLabels()  # Can be removed if the code section regeneration logic is improved

    def on_previous_level_clicked(self):
        if self.active_level > 0:
            self.active_level -= 1
            self.change_level(self.active_level)

    def on_next_level_clicked(self):
        if self.active_level < self.backend.get_levels_amount() - 1:
            self.active_level += 1
            self.change_level(self.active_level)

    def on_code_submitted(self, code: list[str]):
        if len(code) != 1:
            raise ValueError("Incorrect number of labels")
        
        level = self.backend.get_level_detail(self.active_level)

        is_valid, choice_codes_array, error_msg = self.backend.check_user_solution(self.active_level, code[0])

        if choice_codes_array is None:
            self.level_view.updateUserSelection(self.backend.get_solution_mask_array(self.active_level), level.axis_order)
        else:
            self.level_view.updateUserSelection(choice_codes_array, level.axis_order)

        self.level_view.updateError()
        if error_msg:
            self.level_view.updateError(error_msg)
        
        # info czy rozwiązanie jest poprawne czy nie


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
