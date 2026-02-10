from PySide6.QtWidgets import QApplication
import sys
import os

# Force X11 on Linux to ensure compatibility with PyVista
os.environ["QT_QPA_PLATFORM"] = "xcb"

app = QApplication(sys.argv)

from controller.controller import Controller # noqa: E402

controller = Controller() 

sys.exit(app.exec())
