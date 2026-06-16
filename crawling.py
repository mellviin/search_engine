import sys
import time

from PyQt6.QtWidgets import QApplication
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import QUrl, Qt

start = time.time()

app = QApplication(sys.argv)

from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import Qt

class SpiderWindow(QWebEngineView):

    def __init__(self):
        super().__init__()
        self.dragPos = None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragPos = (
                event.globalPosition().toPoint()
                - self.frameGeometry().topLeft()
            )

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self.move(
                event.globalPosition().toPoint()
                - self.dragPos
            )

    def mouseReleaseEvent(self, event):

        self.dragPos = None

        super().mouseReleaseEvent(event)

    def keyPressEvent(self, event):

        if event.key() == Qt.Key.Key_Escape:
            self.hide()   # or self.close()

        else:
            super().keyPressEvent(event)

browser = SpiderWindow()

browser.load(
    QUrl("http://127.0.0.1:5000")
)

browser.resize(700, 450)

browser.setWindowFlags(
    Qt.WindowType.FramelessWindowHint |
    Qt.WindowType.WindowStaysOnTopHint
)

# Temporarily REMOVE transparency until we verify it works
browser.setAttribute(
    Qt.WidgetAttribute.WA_TranslucentBackground
)

screen = app.primaryScreen().availableGeometry()

x = (screen.width() - 700) // 2
y = 100

browser.move(x, y)

browser.show()   # <-- THIS IS MISSING

print("Window shown")

sys.exit(app.exec())