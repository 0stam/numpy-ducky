# Setting the Qt bindings for PyVistaQt
import os

from pyvista.plotting import Color

from utils.paths import get_asset_path
os.environ["QT_API"] = "pyside6"
from PySide6.QtWidgets import QWidget, QStackedLayout

import numpy as np

import pyvista as pv
from pyvistaqt import QtInteractor

from typing import Tuple, Callable
from pathlib import Path


class Plotter3D(QWidget):
    COLORMAP = {
        0: "green",
        1: "blue",
        2: "green",
        3: "blue"
    }

    MODEL_ROOT = Path("models")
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

    Z_SPACING = 3.0  # Must be a float or it won't work

    def __init__(self, background_color: str, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        
        self._setup_plotter(background_color)
        self._load_meshes()

        self.plotted_once = False

        layout = QStackedLayout(self)
        layout.addWidget(self.plotter)

    def plot(self, size: Tuple[int, int, int], axis_names: Tuple[str, str, str], get_elem: Callable) -> None:
        self.plotter.ren_win.SetOffScreenRendering(1)
        self.plotter.clear()

        n_rows, n_cols, n_layers = size
        x_name, y_name, z_name = axis_names
        cell_size = 1.0

        x_length = n_cols * cell_size
        y_length = n_rows * cell_size
        z_length = (n_layers - 1) * self.Z_SPACING

        # Create each flat 2D layer
        for z in range(n_layers):
            points = []
            quads = []
            colors = []

            for i in range(n_rows):
                for j in range(n_cols):
                    x0 = i * cell_size
                    x1 = (i + 1) * cell_size
                    y0 = j * cell_size
                    y1 = (j + 1) * cell_size
                    z0 = z * self.Z_SPACING

                    p0 = [x0, y0, z0]
                    p1 = [x1, y0, z0]
                    p2 = [x1, y1, z0]
                    p3 = [x0, y1, z0]

                    start = len(points)
                    points.extend([p0, p1, p2, p3])
                    quads.append([4, start, start + 1, start + 2, start + 3])
                    colors.append(get_elem(i, j, z))

                    if get_elem(i, j, z) >= 2:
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
                cmap=list(self.COLORMAP.values()),
                clim=[0, max(self.COLORMAP)],
            )

        # Custom axis labels
        label_offset = -0.2

        self._plot_labels(n_rows, (0.5, label_offset, 0), (1, 0, 0))
        self._plot_labels(n_cols, (label_offset, 0.5, 0), (0, 1, 0))
        self._plot_labels(n_layers, (label_offset, x_length - label_offset, 0), (0, 0, self.Z_SPACING))

        # Show bounding grid
        self.plotter.show_bounds(
            all_edges=False,
            xtitle=x_name,
            ytitle=y_name,
            ztitle=z_name,
            n_xlabels=n_rows + 1,
            n_ylabels=n_cols + 1,
            n_zlabels=n_layers,
            bounds=(0, y_length, 0, x_length, -0.005, z_length),  # Workaround for grid sometimes showing through bottom layer
            grid="back",
            location='outer',
            use_2d=False,
            fmt=" ",  # Workaround for hiding labels but keeping grid lines
        )

        self.plotter.view_isometric()
        self.plotter.camera.elevation = -10
        self.plotter.camera.azimuth = -5
        self.plotter.reset_camera()

        self.plotter.render()

        if not self.plotted_once:
            self.plotter.camera.zoom(0.9)
            self.plotter.render()

            self.plotted_once = True

        self.plotter.ren_win.SetOffScreenRendering(0)

    def _plot_labels(self, n: int, origin: Tuple[float, float, float], offset: Tuple[float, float, float]) -> None:
        labels = []
        points = []

        x_of, y_of, z_of = offset

        for i in range(n):
            labels.append(f"{i}")
            points.append(origin)

            x, y, z = origin
            origin = (x + x_of, y + y_of, z + z_of)

        self.plotter.add_point_labels(
            points,
            labels,
            **self.LABEL_STYLE
        )

    def _setup_plotter(self, background_color: str) -> None:
        self.plotter = QtInteractor(self, auto_update=False)
        self.plotter.background_color = Color(background_color)
        self.plotter.enable_parallel_projection()

    def _load_meshes(self) -> None:
        self.duck_model_mesh = pv.read(get_asset_path(self.MODEL_ROOT / self.DUCK_MODEL_PATH)).scale(0.2).rotate(((0, 0, 1), (1, 0, 0), (0, 1, 0)))
        self.duck_texture = pv.read_texture(get_asset_path(self.MODEL_ROOT / self.DUCK_TEXTURE_PATH))

