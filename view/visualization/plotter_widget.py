

# Setting the Qt bindings for QtPy
import os

from view.visualization.plotter2d import Plotter2D
from view.visualization.plotter3d import Plotter3D
from constants import Constants
os.environ["QT_API"] = "pyside6"
from PySide6.QtWidgets import QStackedLayout, QWidget

import numpy as np


from typing import Any, Tuple, Sequence, Callable, Optional


class PlotterWidget(QWidget):

    def __init__(
        self,
        *args,
        **kwargs
    ) -> None:
        super().__init__(*args, **kwargs)

        self.plottedOnce = False
        self.active = False

        layout = QStackedLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.plotter2d = Plotter2D(Constants.VISUALISATION_BACKGROUND_COLOR)
        self.plotter3d = Plotter3D(Constants.VISUALISATION_BACKGROUND_COLOR)

        layout.addWidget(self.plotter2d)
        layout.addWidget(self.plotter3d)

        layout.setCurrentWidget(self.plotter3d)

    def plot(self, arr: np.ndarray, axis_order: Optional[Sequence[int]]=None) -> None:
        show_y_axis = True  # Distinguish between 1D and 2D

        if arr.ndim < 2:
            arr = np.expand_dims(arr, -1)
            show_y_axis = False

        size, axis_names, get_elem = self.get_axis_remap(arr, axis_order)

        if arr.ndim == 2:
            self.plotter2d.plot(size, axis_names, get_elem, show_y_axis)
            self.layout().setCurrentWidget(self.plotter2d)
        elif arr.ndim == 3:
            self.plotter3d.plot(size, axis_names, get_elem)
            self.layout().setCurrentWidget(self.plotter3d)

    @staticmethod
    def get_axis_remap(arr: np.ndarray, ax_order: Optional[Sequence[int]]=None, base_ax_names: Sequence[str]=["X", "Y", "Z"]) -> Tuple[Tuple[int, ...], Tuple[str, ...], Callable[..., Any]]:
        if not ax_order:
            ax_order = [i for i in range(arr.ndim)]

        if len(ax_order) != arr.ndim:
            raise ValueError("Incorrect axis count")

        if len(set(ax_order)) != len(ax_order):
            raise ValueError("Duplicate axis")
        
        if max(ax_order) >= arr.ndim or min(ax_order) < 0:
            raise ValueError("Axis idx out of bounds")

        if len(ax_order) > len(base_ax_names):
            raise ValueError("Not enough base axis names")

        new_shape = tuple(arr.shape[ax] for ax in ax_order)
        new_ax_names = tuple(base_ax_names[ax] for ax in ax_order)

        def getElement(*idx: int) -> Any:
            remapped_idx = tuple(idx[ax_order.index(i)] for i in range(len(idx)))

            return arr[remapped_idx]

        return new_shape, new_ax_names, getElement

