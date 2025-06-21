from typing import Optional, Sequence
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget
from abc import ABC, abstractmethod
import numpy as np

from utils.QABC import AbstractWidget


class ILevelView(QWidget, AbstractWidget):
    codeSubmitted = Signal(list)
    previousClicked = Signal()
    nextClicked = Signal()

    @abstractmethod
    def updateLevel(self, levelName: int|str, prevAvailable: bool, nextAvailable: bool, htmlDescription: str, codeSection: list) -> None:
        pass

    @abstractmethod
    def updateUserSelection(self, arr: np.ndarray, axisOrder: Optional[Sequence[int]]) -> None:
        pass

    @abstractmethod
    def updateIsLevelCorrect(self, isCorrect: bool) -> None:
        pass

    @abstractmethod
    def updateError(self, errorMessage: str = "") -> None:
        pass
