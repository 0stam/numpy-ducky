from PySide6.QtWidgets import QApplication
import sys

app = QApplication(sys.argv)

from controller.controller import Controller # noqa: E402

controller = Controller() 

sys.exit(app.exec())
