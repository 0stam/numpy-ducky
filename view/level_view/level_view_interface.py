from typing import Optional, Sequence
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget
from abc import abstractmethod
import numpy as np

from view.utils.abstract_widget import AbstractWidget


class ILevelView(QWidget, AbstractWidget):
    code_submitted = Signal(list)
    previous_clicked = Signal()
    next_clicked = Signal()
    level_selected = Signal(int)

    @abstractmethod
    def update_level(self, level_name: int|str, prev_available: bool, next_available: bool, html_description: str, code_section: list) -> None:
        pass

    @abstractmethod
    def update_user_selection(self, arr: np.ndarray, axis_order: Optional[Sequence[int]]) -> None:
        pass

    @abstractmethod
    def update_is_level_correct(self, is_correct: bool) -> None:
        pass

    @abstractmethod
    def update_error(self, error_message: str = "") -> None:
        pass

    @abstractmethod
    def set_levels(self, levels_amount: int) -> None:
        pass
