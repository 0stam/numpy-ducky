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
from pathlib import Path


class PlotterWidget(QWidget):
    DEFAULT_COLORMAP = {
        0: "green",
        1: "blue",
        2: "green",
        3: "blue"
    }

    IMAGE_ROOT = Path("assets/images")
    IMAGE_PATHS = {
        0: "tile_grass.jpg",
        1: "tile_water.jpg",
        2: "tile_grass_duck.jpg",
        3: "tile_water_duck.jpg"
    }
    IMAGE_OFFSET = 499

    MODEL_ROOT = Path("assets/models")
    DUCK_MODEL_PATH = Path("duck.obj")
    DUCK_TEXTURE_PATH = Path("duck.png")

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

        self._setupPlotter()
        self._loadMeshes()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(self.plotter)

    def plot(self, arr: np.ndarray) -> None:
        self.plotter.clear()

        while arr.ndim < 2:
            arr = np.expand_dims(arr, -1)

        if arr.ndim == 2:
            self._plot2D(arr)
        elif arr.ndim == 3:
            self._plot3D(arr)
        else:
            raise ValueError("Can't display array with more than 3 dimensions")

    def _setupPlotter(self) -> None:
        self.plotter = QtInteractor(self)
        self.plotter.background_color = "#dbca84"
        self.plotter.enable_parallel_projection()
        #self.plotter.disable()

    def _loadMeshes(self) -> None:
        self.imageMeshMap = {
            i: pv.read(self.IMAGE_ROOT / path)
            for i, path in self.IMAGE_PATHS.items()
        }

        self.duck_model_mesh = pv.read(self.MODEL_ROOT / self.DUCK_MODEL_PATH).scale(0.2).rotate(((0, 0, 1), (1, 0, 0), (0, 1, 0)))
        self.duck_texture = pv.read_texture(self.MODEL_ROOT / self.DUCK_TEXTURE_PATH)
    

    def _plot2D(self, arr: np.ndarray) -> None:
        width, height = arr.shape

        for x in range(width):
            for y in range(height):
                mesh = self.imageMeshMap[arr[x, y]].copy()
                mesh.origin = (y * self.IMAGE_OFFSET, x * self.IMAGE_OFFSET, 0)
                self.plotter.add_mesh(mesh, rgb=True)

        self.plotter.camera_position = "xy"
        self.plotter.camera.zoom(0.9)

    def _plot3D(self, arr: np.ndarray) -> None:
        nRows, nCols, nLayers = arr.shape
        cellSize = 1.0

        # Create each flat 2D layer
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

                    if arr[i, j, z] >= 2:
                        duck = self.duck_model_mesh.translate(((x0 + x1) / 2 - 0.1, (y0 + y1) / 2 + 0.1, z0))
                        self.plotter.add_mesh(duck, texture=self.duck_texture, specular=0.5, lighting="three lights")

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

        # Custom X/Y axis labels
        labelSettings = {
            "font_size": 20,
            "text_color": "black",
            "point_color": None,
            "point_size": 1,
            "shape_opacity": 0,
            "always_visible": False,
        }

        labelOffset = -0.2

        # Add custom X axis labels (center of each column at Y = -offset)
        xLabels = []
        xPoints = []

        for j in range(nCols):
            x = (j + 0.5) * cellSize
            xLabels.append(f"{j}")
            xPoints.append([x, labelOffset, 0])

        self.plotter.add_point_labels(
            xPoints,
            xLabels,
            **labelSettings
        )

        # Add custom Y axis labels (center of each row at X = -offset)
        yLabels = []
        yPoints = []

        for i in range(nRows):
            y = (i + 0.5) * cellSize
            yLabels.append(f"{i}")
            yPoints.append([labelOffset, y, 0])

        self.plotter.add_point_labels(
            yPoints,
            yLabels,
            **labelSettings
        )

        # Show bounding grid
        xLength = nCols * cellSize
        yLength = nRows * cellSize
        zLength = (nLayers - 1) * self.zSpacing

        self.plotter.show_bounds(
            all_edges=False,
            xtitle="X",
            ytitle="Y",
            ztitle="Z",
            n_xlabels=nCols + 1,
            n_ylabels=nRows + 1,
            n_zlabels=nLayers,
            bounds=(0, xLength, 0, yLength, -0.005, zLength),  # Workaround for grid sometimes showing through bottom layer
            grid="back",
            location='outer',
            use_2d=False,
            fmt=" ",  # Workaround for hiding labels but keeping grid lines
        )

        self.plotter.camera.elevation = -10
        self.plotter.camera.azimuth = -5
        self.plotter.camera.zoom(0.9)

