import sys

# Setting the Qt bindings for QtPy
import os
os.environ["QT_API"] = "pyside6"

from PySide6 import QtWidgets
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PySide6.QtGui import QAction

import numpy as np

import pyvista as pv
from pyvistaqt import QtInteractor, MainWindow

from typing import Dict
from time import sleep


class PlotterWidget(QWidget):
    DEFAULT_COLORMAP = {
        0: "red",
        1: "blue",
        2: "orange",
        3: "brown"
    }

    def __init__(
        self,
        colorMap: Dict[int, str] = {},
        zSpacing: float = 3.0,  # Must be a float or it won't work
        *args,
        **kwargs
    ) -> None:
        super().__init__(*args, **kwargs)

        if colorMap:
            self.colorMap = colorMap
        else:
            self.colorMap = self.DEFAULT_COLORMAP.copy()

        self.zSpacing = zSpacing

        self.plotter = QtInteractor(self)
        self.plotter.background_color = "#dbca84"

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(self.plotter)

    def displayArray(self, arr: np.ndarray) -> None:
        # Create each flat 2D layer
        nRows, nCols, nLayers = arr.shape
        cellSize = 1.0

        for z in range(nLayers):
            points = []
            quads = []
            colors = []

            for i in range(nRows):
                for j in range(nCols):
                    x0 = j * cellSize
                    x1 = (j + 1) * cellSize
                    y0 = i * cellSize
                    y1 = (i + 1) * cellSize
                    z0 = z * self.zSpacing

                    p0 = [x0, y0, z0]
                    p1 = [x1, y0, z0]
                    p2 = [x1, y1, z0]
                    p3 = [x0, y1, z0]

                    start = len(points)
                    points.extend([p0, p1, p2, p3])
                    quads.append([4, start, start + 1, start + 2, start + 3])
                    colors.append(arr[i, j, z])

            mesh = pv.PolyData()
            mesh.points = np.array(points)
            mesh.faces = np.hstack(quads)
            mesh["values"] = np.array(colors)

            self.plotter.add_mesh(
                mesh,
                scalars="values",
                show_edges=True,
                edge_color="black",
                show_scalar_bar=False,
                cmap=list(self.colorMap.values()),
                clim=[0, max(self.colorMap)],
            )

        # Add custom X axis labels (center of each column at Y = -offset)
        x_labels = []
        x_points = []
        y_offset = -0.3  # Slightly below the grid

        for j in range(nCols):
            x = (j + 0.5) * cellSize
            x_labels.append(f"{j}")
            x_points.append([x, y_offset, 0])

        self.plotter.add_point_labels(
            x_points,
            x_labels,
            font_size=20,
            text_color="black",
            point_color=None,
            point_size=1,
            shape_opacity=0,
            always_visible=False

        )

        # Add custom Y axis labels (center of each row at X = -offset)
        y_labels = []
        y_points = []
        x_offset = -0.3  # Slightly to the left of the grid

        for i in range(nRows):
            y = (i + 0.5) * cellSize
            y_labels.append(f"{i}")
            y_points.append([x_offset, y, 0])

        self.plotter.add_point_labels(
            y_points,
            y_labels,
            font_size=20,
            text_color="black",
            point_color=None,
            point_size=1,
            shape_opacity=0,
            always_visible=False
        )

        # Compute total bounds
        x_length = nCols * cellSize
        y_length = nRows * cellSize
        z_length = (nLayers - 1) * self.zSpacing

        self.plotter.show_bounds(
            all_edges=False,
            xtitle="X",
            ytitle="Y",
            ztitle="Z",
            n_zlabels=nLayers,
            bounds=(0, x_length, 0, y_length, 0, z_length),
            axes_ranges=(0, x_length, 0, y_length, 0, z_length / self.zSpacing),
            grid="back",
            location='outer',
            use_2d=False,
            fmt=" ",
        )

        #self.plotter.reset_camera()
        self.plotter.enable_parallel_projection()
        self.plotter.view_isometric()
#        self.plotter.camera_position = [
#            (12.459318077281912, 13.112780889362607, 8.740836568797462),
#            (1.85, 1.85, 3.0),
#            (-0.2436533472503112, -0.2483560264262, 0.9375245759506827)
#        ]
        self.plotter.camera.elevation = -10
        self.plotter.camera.azimuth = -5
        self.plotter.camera.zoom(0.9)
        self.plotter.disable()
        self.plotter.show()


if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = PlotterWidget()
    array = np.random.randint(0, 4, (4, 4, 2))
    window.displayArray(array)
    window.plotter.key_press_event_signal.connect(lambda: print(window.plotter.camera.roll, window.plotter.camera.elevation, window.plotter.camera.azimuth))
    window.show()

    sys.exit(app.exec_())
