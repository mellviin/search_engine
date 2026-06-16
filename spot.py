from PyQt6.QtWidgets import QApplication, QWidget
import sys

app = QApplication(sys.argv)

window = QWidget()
window.resize(700, 450)
window.setWindowTitle("SpideR")

window.show()

sys.exit(app.exec())