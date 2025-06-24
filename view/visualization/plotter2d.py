from PySide6.QtWidgets import QGraphicsPixmapItem, QGraphicsScene, QGraphicsTextItem, QGraphicsView, QStackedLayout, QWidget
from PySide6.QtGui import QBrush, QColor, QPixmap, QFont, QResizeEvent, QFontMetrics
from PySide6.QtCore import Qt

from pathlib import Path
from typing import Callable, Tuple
from utils.paths import get_asset_path

class Plotter2D(QWidget):
    IMAGE_ROOT = Path("images")
    IMAGE_PATHS = {
        0: "tile_actual_grass.jpg",
        1: "tile_water.jpg",
        2: "tile_actual_grass_duck.jpg",
        3: "tile_water_duck.jpg"
    }

    FONT_SIZE = 50

    MARGIN = 100

    X_OFFSET = 80
    Y_OFFSET = 80

    def __init__(self, background_color: str, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)

        self._load_images()

        layout = QStackedLayout(self)
        self.view = QGraphicsView()
        self.view.setBackgroundBrush(QBrush(QColor(background_color)))
        self.view.setFrameStyle(QGraphicsView.NoFrame)

        self.label_font = QFont("Arial", self.FONT_SIZE)
        self.label_font.setBold(True)
        self.label_font_metrics = QFontMetrics(self.label_font)

        self.arr_width = 0
        self.arr_height = 0

        layout.addWidget(self.view)

    def plot(
        self,
        size: Tuple[int, int],
        axis_names: Tuple[str, str],
        get_elem: Callable,
        show_y_axis: bool
    ) -> None:
        height, width = size
        x_name, y_name = axis_names

        self.arr_height = height
        self.arr_width = width

        scene = QGraphicsScene()

        for x in range(height):
            for y in range(width):
                image = QGraphicsPixmapItem(self.image_map[get_elem(x, y)])
                image.setPos(y * self.image_size, x * self.image_size)

                scene.addItem(image)

        
        self._plot_labels(scene, height, (-self.X_OFFSET, self.image_size / 2), (0, self.image_size))

        x_label = self._make_label(
            x_name,
            width * self.image_size + self.X_OFFSET * 1.5,
            height * self.image_size / 2
        )
        scene.addItem(x_label)

        if show_y_axis:
            self._plot_labels(scene, width, (self.image_size / 2, -self.Y_OFFSET), (self.image_size, 0))

            y_label = self._make_label(
                y_name,
                width * self.image_size / 2,
                height * self.image_size + self.Y_OFFSET * 1.5
            )
            scene.addItem(y_label)

        self.view.setScene(scene)

        self._fit_plot_in_view()

    def resizeEvent(self, event: QResizeEvent, /) -> None:
        super().resizeEvent(event)
        self._fit_plot_in_view()

    def _load_images(self) -> None:
        self.image_map = {
                i: QPixmap(get_asset_path(self.IMAGE_ROOT / img_path))
                for i, img_path in self.IMAGE_PATHS.items()
        }

        self.image_size = self.image_map[0].width()

    def _plot_labels(self, scene: QGraphicsScene, n: int, origin: Tuple[float, float], step: Tuple[float, float]) -> None:
        step_x, step_y = step

        for i in range(n):
            x, y = origin

            label = self._make_label(i, x, y)

            origin = (x + step_x, y + step_y)

            scene.addItem(label)

    def _make_label(self, text: str | int, x: float, y: float) -> QGraphicsTextItem:
        label = QGraphicsTextItem(str(text))
        label.setFont(self.label_font)
        label.setDefaultTextColor(Qt.black)

        x_font_adjust = self.label_font_metrics.horizontalAdvance(str(text)) / 2
        y_font_adjust = self.label_font_metrics.height() / 2

        label.setPos(x - x_font_adjust, y - y_font_adjust)

        return label

    def _fit_plot_in_view(self) -> None:
        rect = self.view.sceneRect().adjusted(
            -self.MARGIN,
            -self.MARGIN,
            self.MARGIN,
            self.MARGIN
        )

        self.view.fitInView(rect, Qt.KeepAspectRatio)

