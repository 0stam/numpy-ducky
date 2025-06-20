from PySide6.QtWidgets import QApplication
import sys

app = QApplication(sys.argv)

from controller.Controller import Controller

controller = Controller()

sys.exit(app.exec()) 
