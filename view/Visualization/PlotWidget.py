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

from typing import Any, Dict, Tuple, Sequence, Callable, Optional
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
        0: "tile_actual_grass.jpg",
        1: "tile_water.jpg",
        2: "tile_actual_grass_duck.jpg",
        3: "tile_water_duck.jpg"
    }
    IMAGE_OFFSET = 499

    MODEL_ROOT = Path("assets/models")
    DUCK_MODEL_PATH = Path("duck.obj")
    DUCK_TEXTURE_PATH = Path("duck.png")

    LABEL_STYLE = {
        "font_size": 20,
        "text_color": "black",
        "point_color": None,
        "point_size": 1,
        "shape_opacity": 0,
        "always_visible": False,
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

        self._setupPlotter()
        self._loadMeshes()

        self.plottedOnce = False
        self.active = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(self.plotter)

    def plot(self, arr: np.ndarray, axisOrder: Optional[Sequence[int]]=None) -> None:
        self.plotter.ren_win.SetOffScreenRendering(1)
        self.plotter.clear()

        if arr.ndim <= 2:
            self._plot2D(arr, axisOrder)
        elif arr.ndim == 3:
            self._plot3D(arr, axisOrder)
        else:
            raise ValueError("Can't display array with more than 3 dimensions")

        if not self.plottedOnce:
            self.plottedOnce = True
            self.plotter.camera.zoom(0.9)

        self.plotter.ren_win.SetOffScreenRendering(0)
        self.plotter.render()



    def _setupPlotter(self) -> None:
        self.plotter = QtInteractor(self, auto_update=False)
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
    

    def _plot2D(self, arr: np.ndarray, axisOrder: Optional[Sequence[int]]) -> None:
        showYAxis = True

        if arr.ndim == 1:
            arr = np.expand_dims(arr, -1)
            showYAxis = False

        (height, width), (xName, yName), getElem = self.getAxisRemap(arr, axisOrder)

        xSize = height * self.IMAGE_OFFSET
        ySize = width * self.IMAGE_OFFSET

        for x in range(height):
            for y in range(width):
                mesh = self.imageMeshMap[getElem(x, y)].copy()
                mesh.origin = (y * self.IMAGE_OFFSET, -(x + 1) * self.IMAGE_OFFSET, 0)
                self.plotter.add_mesh(mesh, rgb=True)

        # Axes labels
        xOffset = -100
        yOffset = 50

        axNames = [xName]
        axNamesPoints = [(ySize - xOffset, -xSize / 2 - self.LABEL_STYLE["font_size"], 0)]

        self._plotLabels(height, (xOffset, -self.IMAGE_OFFSET / 2 - self.LABEL_STYLE["font_size"], 0), (0, -self.IMAGE_OFFSET, 0))

        if showYAxis:
            self._plotLabels(width, (self.IMAGE_OFFSET / 2, yOffset, 0), (self.IMAGE_OFFSET, 0, 0))
            axNames.append(yName)
            axNamesPoints.append((ySize / 2, -xSize - yOffset * 3, 0))

        self.plotter.add_point_labels(
            axNamesPoints,
            axNames,
            **self.LABEL_STYLE
        )

        self.plotter.camera_position = "xy"
        self.plotter.enable_image_style()

    def _plot3D(self, arr: np.ndarray, axisOrder: Optional[Sequence[int]]) -> None:
        (nRows, nCols, nLayers), (xName, yName, zName), getElem = self.getAxisRemap(arr, axisOrder)
        cellSize = 1.0

        xLength = nCols * cellSize
        yLength = nRows * cellSize
        zLength = (nLayers - 1) * self.zSpacing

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
                    colors.append(getElem(i, j, z))

                    if getElem(i, j, z) >= 2:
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

        # Custom axis labels
        labelOffset = -0.2

        self._plotLabels(nCols, (0.5, labelOffset, 0), (1, 0, 0))
        self._plotLabels(nRows, (labelOffset, 0.5, 0), (0, 1, 0))
        self._plotLabels(nLayers, (labelOffset, yLength - labelOffset, 0), (0, 0, self.zSpacing))

        # Show bounding grid
        self.plotter.show_bounds(
            all_edges=False,
            xtitle=xName,
            ytitle=yName,
            ztitle=zName,
            n_xlabels=nCols + 1,
            n_ylabels=nRows + 1,
            n_zlabels=nLayers,
            bounds=(0, xLength, 0, yLength, -0.005, zLength),  # Workaround for grid sometimes showing through bottom layer
            grid="back",
            location='outer',
            use_2d=False,
            fmt=" ",  # Workaround for hiding labels but keeping grid lines
        )

        self.plotter.enable_trackball_style()
        self.plotter.view_isometric()
        self.plotter.camera.elevation = -10
        self.plotter.camera.azimuth = -5
        self.plotter.reset_camera()

    def _plotLabels(self, n: int, origin: Tuple[float, float, float], offset: Tuple[float, float, float]):
        labels = []
        points = []

        xOf, yOf, zOf = offset

        for i in range(n):
            labels.append(f"{i}")
            points.append(origin)

            x, y, z = origin
            origin = (x + xOf, y + yOf, z + zOf)

        self.plotter.add_point_labels(
            points,
            labels,
            **self.LABEL_STYLE
        )

    @staticmethod
    def getAxisRemap(arr: np.ndarray, axOrder: Optional[Sequence[int]]=None, baseAxNames: Sequence[str]=["X", "Y", "Z"]) -> Tuple[Tuple[int, ...], Tuple[str, ...], Callable[..., Any]]:
        if not axOrder:
            return arr.shape, tuple(baseAxNames[:arr.ndim]), lambda *x: arr[x]

        newShape = tuple(arr.shape[ax] for ax in axOrder)
        newAxNames = tuple(baseAxNames[ax] for ax in axOrder)

        def getElement(*idx: int):
            remappedIdx = tuple(idx[ax] for ax in axOrder)

            return arr[remappedIdx]

        return newShape, newAxNames, getElement

