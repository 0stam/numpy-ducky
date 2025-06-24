from controller.IViewManager import IViewManager
from view.utils.QCodeSection import InputFragment, TextFragment
from view.LevelView.ILevelView import ILevelView
from view.MainWindow import MainWindow
from model.factory.ControllerFactory import ControllerFactory

class Controller(IViewManager):
    def __init__(self) -> None:
        self.backend = ControllerFactory.create_level_controller()
        self.active_level = 0

        self.window = self._create_window()
        self.level_view = self._create_level_view()
        self.level_view.set_levels(self.backend.get_levels_amount())

        self.change_level(self.active_level)

    def change_level(self, idx: int) -> None:
        level = self.backend.get_level_detail(idx)
        self.level_view.update_level(
            idx,
            idx > 0,
            idx < self.backend.get_levels_amount() - 1,
            level.description,
            [[TextFragment("arr["), InputFragment(10), TextFragment("]")]]
        )

        self.level_view.update_user_selection(self.backend.get_solution_mask_array(idx), level.axis_order)
        self.window._update_responsive_labels()  # Can be removed if the code section regeneration logic is improved

    def on_level_selected(self, level: int) -> None:
        if level >= 0 and level < self.backend.get_levels_amount():
            self.active_level = level
            self.change_level(self.active_level)

    def on_previous_level_clicked(self) -> None:
        if self.active_level > 0:
            self.active_level -= 1
            self.change_level(self.active_level)

    def on_next_level_clicked(self) -> None:
        if self.active_level < self.backend.get_levels_amount() - 1:
            self.active_level += 1
            self.change_level(self.active_level)

    def on_code_submitted(self, code: list[str]) -> None:
        if len(code) != 1:
            raise ValueError("Incorrect number of labels")
        
        level = self.backend.get_level_detail(self.active_level)

        is_valid, choice_codes_array, error_msg = self.backend.check_user_solution(self.active_level, code[0])

        if choice_codes_array is None:
            self.level_view.update_user_selection(self.backend.get_solution_mask_array(self.active_level), level.axis_order)
        else:
            self.level_view.update_user_selection(choice_codes_array, level.axis_order)

        self.level_view.update_error()
        if error_msg:
            self.level_view.update_error(error_msg)
            self.level_view.update_is_level_correct()
        else:
            self.level_view.update_is_level_correct(is_valid)
        

    def _create_window(self) -> MainWindow:
        window = MainWindow()
        window.resize(1200, 800)
        
        window.show()
        

        return window

    def _create_level_view(self) -> ILevelView:
        level_view = self.window.init_level_view()
        level_view.update_level("1", True, True, "Some content here", [])
        level_view.previous_clicked.connect(self.on_previous_level_clicked)
        level_view.next_clicked.connect(self.on_next_level_clicked)
        level_view.level_selected.connect(self.on_level_selected)
        level_view.code_submitted.connect(self.on_code_submitted)

        return level_view
