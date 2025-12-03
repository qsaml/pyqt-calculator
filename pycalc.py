import sys
import ast
import operator
from functools import partial
from typing import Any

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

"""In order to avoid using eval() directly, we can implement a safe evaluator using the ast module.
This evaluator will only support basic arithmetic operations at the moment."""
class SafeEvaluator(ast.NodeVisitor):
    """Supports the following operations: +, -, *, /, additional +/- unary operators, decimals."""
    _operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    # Binary operations: +, -, *, /
    def visit_BinOp(self, node: ast.BinOp) -> Any:
        left = self.visit(node.left)
        right = self.visit(node.right)
        op = self._operators.get(type(node.op))
        if op is None:
            raise ValueError("Unsupported operation")
        try:
            return op(left, right)
        except ZeroDivisionError:
            raise ValueError("Division by zero")
        
    def visit_Constant(self, node: ast.Constant) -> Any:
        return node.value
    
    # Unary operations: +/- for a number
    def visit_UnaryOp(self, node: ast.UnaryOp) -> Any:
        operand = self.visit(node.operand)
        op = self._operators.get(type(node.op))
        if op is None:
            raise ValueError("Unsupported unary operation")
        return op(operand)
    
    def visit_Expr(self, node: ast.Expr) -> Any:
        return self.visit(node.value)
    
    def visit_Expression(self, node: ast.Expression) -> Any:
        return self.visit(node.body)
    
    def generic_visit(self, node: ast.AST) -> Any:
        raise ValueError(f"Unsupported expression: {type(node).__name__}")
    
    @classmethod
    def evaluate(cls, expr: str) -> str:
        if not expr.strip():
            return "0"
        
        try:
            tree = ast.parse(expr, mode='eval')
            # print(ast.dump(tree.body))
            # Ensure only a single expression
            if not isinstance(tree, ast.Expression):
                raise ValueError("Invalid expression")
            result = cls().visit(tree.body)
            # print(result)
            # Format to avoid unnecessary decimal points in integer results
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            return str(result)
        except ZeroDivisionError:
            return ERROR_MSG
        except (ValueError, SyntaxError, TypeError, AttributeError):
            return ERROR_MSG
        except Exception:
            return ERROR_MSG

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
        self.display = QLineEdit("0")  # Initial display text
        self.display.setFixedHeight(DISPLAY_HEIGHT)
        self.display.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.display.setReadOnly(True)
        self.display.setStyleSheet("font-size: 24px; padding: 10px;")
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

        # Change the "C" button color to red and "=" button to green
        self.buttonMap["C"].setStyleSheet("background-color: red; color: white; font-weight: bold;")
        self.buttonMap["="].setStyleSheet("background-color: green; color: white; font-weight: bold;")
        self.generalLayout.addLayout(buttonsLayout)

    def setDisplayText(self, text: str) -> None:
        self.display.setText(text)
        self.display.setFocus()

    def displayText(self) -> str:
        return self.display.text()

    def clearDisplay(self) -> None:
        self.setDisplayText("0")

# def evaluateExpression(expr: str) -> str:
#     """
#     Note: using eval() is dangerous in production code.
#     Here it's used for simplicity.
#     TODO: Implement scientific calculations; then sympy after
#     """
#     try:
#         res = str(eval(expr, {}, {}))
#     except Exception:
#         res = ERROR_MSG
#     return res

class PyCalc:
    def __init__(self, view: PyCalcWindow):
        self._view = view
        self._connectSignalsAndSlots()

    def _calculateResult(self) -> None:
        result = SafeEvaluator.evaluate(self._view.displayText())
        self._view.setDisplayText(result)

    def _buildExpression(self, subExpr: str) -> None:
        cur = self._view.displayText()
        if cur == "0" and subExpr not in {"(", "."}:
            cur = ""
        elif cur == ERROR_MSG:
            cur = ""

        # Prevent multiple decimals
        if subExpr == ".":
            # And check if the last number already has a decimal
            last = "".join(c for c in reversed(cur) if c in "0123456789.").lstrip(".")
            if "." in last:
                return
        
        expr = cur + subExpr
        # print(expr)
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
    PyCalc(view=pycalcWindow)
    sys.exit(pycalcApp.exec())

if __name__ == "__main__":
    main()
