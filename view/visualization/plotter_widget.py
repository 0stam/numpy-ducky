import os

from typing import Any, Tuple, Sequence, Callable, Optional

from view.visualization.plotter2d import Plotter2D
from view.visualization.plotter3d import Plotter3D
from view.visualization.utils import get_axis_remap
from constants import Constants

os.environ["QT_API"] = "pyside6"  # Setting the Qt bindings for QtPy
from PySide6.QtWidgets import QStackedLayout, QWidget
import numpy as np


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

        size, axis_names, get_elem = get_axis_remap(arr, axis_order)

        if arr.ndim == 2:
            self.plotter2d.plot(size, axis_names, get_elem, show_y_axis)
            self.layout().setCurrentWidget(self.plotter2d)
        elif arr.ndim == 3:
            self.plotter3d.plot(size, axis_names, get_elem)
            self.layout().setCurrentWidget(self.plotter3d)

