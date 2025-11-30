"""
Simple 'Hello, World' application to begin my knowledge with PyQt
"""
import sys

from PyQt6.QtWidgets import QApplication, QLabel, QWidget

app = QApplication([])  # the list handles CLI arguments, but here we don't have any

window = QWidget()  # sets the top-level window of the GUI
window.setWindowTitle("PyQt App")
window.setGeometry(100, 100, 200, 80)  # (x, y, width, height) of the window
helloMsg = QLabel("<h1>Hello, World!</h1>", parent=window)  # HTML; also camel-case to align with PEP8
helloMsg.move(60, 15)  # to (x, y) coordinate

window.show()

sys.exit(app.exec())
