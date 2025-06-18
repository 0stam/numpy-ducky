from PySide6.QtWidgets import QApplication
import sys

app = QApplication(sys.argv)

from view.MainWindow.MainWindow import MainWindow

window = MainWindow()
window.show()

sys.exit(app.exec()) 
