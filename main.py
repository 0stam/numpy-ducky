from PySide6.QtWidgets import QApplication
import sys

app = QApplication(sys.argv)

from controller.Controller import Controller

Controller()

sys.exit(app.exec()) 
