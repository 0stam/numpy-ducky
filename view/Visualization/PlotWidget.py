

# Setting the Qt bindings for QtPy
import os
os.environ["QT_API"] = "pyside6"
from PySide6.QtWidgets import QWidget, QVBoxLayout

import numpy as np

import pyvista as pv
from pyvistaqt import QtInteractor

from typing import Any, Dict, Tuple, Sequence, Callable, Optional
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
        color_map: Dict[int, str] = {},
        z_spacing: float = 3.0,  # Must be a float or it won't work
        *args,
        **kwargs
    ) -> None:
        super().__init__(*args, **kwargs)

        if color_map:
            self.colorMap = color_map
        else:
            self.colorMap = self.DEFAULT_COLORMAP.copy()

        self.z_spacing = z_spacing

        self._setup_plotter()
        self._load_meshes()

        self.plottedOnce = False
        self.active = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(self.plotter)

    def plot(self, arr: np.ndarray, axis_order: Optional[Sequence[int]]=None) -> None:
        self.plotter.ren_win.SetOffScreenRendering(1)
        self.plotter.clear()

        if arr.ndim <= 2:
            self._plot_2d(arr, axis_order)
        elif arr.ndim == 3:
            self._plot_3d(arr, axis_order)
        else:
            raise ValueError("Can't display array with more than 3 dimensions")

        if not self.plottedOnce:
            self.plottedOnce = True
            self.plotter.camera.zoom(0.9)

        self.plotter.ren_win.SetOffScreenRendering(0)
        self.plotter.render()



    def _setup_plotter(self) -> None:
        self.plotter = QtInteractor(self, auto_update=False)
        self.plotter.background_color = "#dbca84"
        self.plotter.enable_parallel_projection()
        #self.plotter.disable()

    def _load_meshes(self) -> None:
        self.imageMeshMap = {
            i: pv.read(self.IMAGE_ROOT / path)
            for i, path in self.IMAGE_PATHS.items()
        }

        self.duck_model_mesh = pv.read(self.MODEL_ROOT / self.DUCK_MODEL_PATH).scale(0.2).rotate(((0, 0, 1), (1, 0, 0), (0, 1, 0)))
        self.duck_texture = pv.read_texture(self.MODEL_ROOT / self.DUCK_TEXTURE_PATH)
    

    def _plot_2d(self, arr: np.ndarray, axis_order: Optional[Sequence[int]]) -> None:
        show_y_axis = True

        if arr.ndim == 1:
            arr = np.expand_dims(arr, -1)
            show_y_axis = False

        (height, width), (x_name, y_name), get_elem = self.get_axis_remap(arr, axis_order)

        x_size = height * self.IMAGE_OFFSET
        y_size = width * self.IMAGE_OFFSET

        for x in range(height):
            for y in range(width):
                mesh = self.imageMeshMap[get_elem(x, y)].copy()
                mesh.origin = (y * self.IMAGE_OFFSET, -(x + 1) * self.IMAGE_OFFSET, 0)
                self.plotter.add_mesh(mesh, rgb=True)

        # Axes labels
        x_offset = -100
        y_offset = 50

        ax_names = [x_name]
        ax_names_points = [(y_size - x_offset, -x_size / 2 - self.LABEL_STYLE["font_size"], 0)]

        self._plot_labels(height, (x_offset, -self.IMAGE_OFFSET / 2 - self.LABEL_STYLE["font_size"], 0), (0, -self.IMAGE_OFFSET, 0))

        if show_y_axis:
            self._plot_labels(width, (self.IMAGE_OFFSET / 2, y_offset, 0), (self.IMAGE_OFFSET, 0, 0))
            ax_names.append(y_name)
            ax_names_points.append((y_size / 2, -x_size - y_offset * 3, 0))

        self.plotter.add_point_labels(
            ax_names_points,
            ax_names,
            **self.LABEL_STYLE
        )

        self.plotter.camera_position = "xy"
        self.plotter.enable_image_style()

    def _plot_3d(self, arr: np.ndarray, axis_order: Optional[Sequence[int]]) -> None:
        (n_rows, n_cols, n_layers), (x_name, y_name, z_name), get_elem = self.get_axis_remap(arr, axis_order)
        cell_size = 1.0

        x_length = n_cols * cell_size
        y_length = n_rows * cell_size
        z_length = (n_layers - 1) * self.z_spacing

        # Create each flat 2D layer
        for z in range(n_layers):
            points = []
            quads = []
            colors = []

            for i in range(n_rows):
                for j in range(n_cols):
                    x0 = j * cell_size
                    x1 = (j + 1) * cell_size
                    y0 = i * cell_size
                    y1 = (i + 1) * cell_size
                    z0 = z * self.z_spacing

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
                cmap=list(self.colorMap.values()),
                clim=[0, max(self.colorMap)],
            )

        # Custom axis labels
        label_offset = -0.2

        self._plot_labels(n_cols, (0.5, label_offset, 0), (1, 0, 0))
        self._plot_labels(n_rows, (label_offset, 0.5, 0), (0, 1, 0))
        self._plot_labels(n_layers, (label_offset, y_length - label_offset, 0), (0, 0, self.z_spacing))

        # Show bounding grid
        self.plotter.show_bounds(
            all_edges=False,
            xtitle=x_name,
            ytitle=y_name,
            ztitle=z_name,
            n_xlabels=n_cols + 1,
            n_ylabels=n_rows + 1,
            n_zlabels=n_layers,
            bounds=(0, x_length, 0, y_length, -0.005, z_length),  # Workaround for grid sometimes showing through bottom layer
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

    def _plot_labels(self, n: int, origin: Tuple[float, float, float], offset: Tuple[float, float, float]):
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

    @staticmethod
    def get_axis_remap(arr: np.ndarray, ax_order: Optional[Sequence[int]]=None, base_ax_names: Sequence[str]=["X", "Y", "Z"]) -> Tuple[Tuple[int, ...], Tuple[str, ...], Callable[..., Any]]:
        if not ax_order:
            return arr.shape, tuple(base_ax_names[:arr.ndim]), lambda *x: arr[x]

        new_shape = tuple(arr.shape[ax] for ax in ax_order)
        new_ax_names = tuple(base_ax_names[ax] for ax in ax_order)

        def getElement(*idx: int):
            remapped_idx = tuple(idx[ax] for ax in ax_order)

            return arr[remapped_idx]

        return new_shape, new_ax_names, getElement

