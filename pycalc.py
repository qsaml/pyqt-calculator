import sys

from functools import partial

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QGridLayout,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

ERROR_MSG = "ERROR"
WINDOW_SIZE = 490
DISPLAY_HEIGHT = 60
BUTTON_SIZE = 80

class PyCalcWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyCalc")
        self.setFixedSize(WINDOW_SIZE, WINDOW_SIZE)
        self.generalLayout = QVBoxLayout()
        centralWidget = QWidget(self)
        self.setCentralWidget(centralWidget)
        centralWidget.setLayout(self.generalLayout)
        self._createDisplay()
        self._createButtons()

    def _createDisplay(self) -> None:
        self.display = QLineEdit()
        self.display.setFixedHeight(DISPLAY_HEIGHT)
        self.display.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.display.setReadOnly(True)
        self.generalLayout.addWidget(self.display)

    def _createButtons(self) -> None:
        self.buttonMap = {}
        buttonsLayout = QGridLayout()
        keyboard = [
            ["7", "8", "9", "/", "C"],
            ["4", "5", "6", "*", "("],
            ["1", "2", "3", "-", ")"],
            ["0", "00", ".", "+", "="],
        ]

        for row, keys in enumerate(keyboard):
            for col, key in enumerate(keys):
                self.buttonMap[key] = QPushButton(key)
                self.buttonMap[key].setFixedSize(BUTTON_SIZE, BUTTON_SIZE)
                buttonsLayout.addWidget(self.buttonMap[key], row, col)

        self.generalLayout.addLayout(buttonsLayout)

    def setDisplayText(self, text: str) -> None:
        self.display.setText(text)
        self.display.setFocus()

    def displayText(self) -> str:
        return self.display.text()

    def clearDisplay(self) -> None:
        self.setDisplayText("")

def evaluateExpression(expr: str) -> str:
    """
    Note: using eval() is dangerous in production code.
    Here it's used for simplicity.
    TODO: Implement scientific calculations; then sympy after
    """
    try:
        res = str(eval(expr, {}, {}))
    except Exception:
        res = ERROR_MSG
    return res

class PyCalc:
    def __init__(self, model: str, view: PyCalcWindow):
        self._evaluate = model
        self._view = view
        self._connectSignalsAndSlots()

    def _calculateResult(self) -> None:
        result = self._evaluate(expr=self._view.displayText())
        self._view.setDisplayText(result)

    def _buildExpression(self, subExpr: str) -> None:
        if self._view.displayText() == ERROR_MSG:
            self._view.clearDisplay()
        expr = self._view.displayText() + subExpr
        self._view.setDisplayText(expr)

    def _connectSignalsAndSlots(self) -> None:
        for key, button in self._view.buttonMap.items():
            if key not in {"=", "C"}:
                button.clicked.connect(partial(self._buildExpression, key))

        self._view.buttonMap["="].clicked.connect(self._calculateResult)
        self._view.display.returnPressed.connect(self._calculateResult)
        self._view.buttonMap["C"].clicked.connect(self._view.clearDisplay)

def main() -> None:
    pycalcApp = QApplication([])
    pycalcWindow = PyCalcWindow()
    pycalcWindow.show()
    PyCalc(model=evaluateExpression, view=pycalcWindow)
    sys.exit(pycalcApp.exec())

if __name__ == "__main__":
    main()
