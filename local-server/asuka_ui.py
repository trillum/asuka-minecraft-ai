from PyQt5.QtWidgets import QLabel, QWidget
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt, QPoint

class CompanionWindow(QWidget):
    def __init__(self, image_path):
        super().__init__()

        # Transparent, frameless, always on top
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_NoSystemBackground, True)

        # Image label
        self.label = QLabel(self)
        self.label.setAttribute(Qt.WA_TranslucentBackground)
        self.set_image(image_path)

        self.drag_pos = None

        self.show()

    def set_image(self, path):
        """Change the image and update the window"""
        pixmap = QPixmap(path)
        if pixmap.isNull():
            print(f"[ERROR] Failed to load image: {path}")
            return

        self.label.setPixmap(pixmap)
        self.label.resize(pixmap.size())
        self.resize(pixmap.size())
        self.update()            # Force window repaint
        self.show()              # Re-show in case it becomes invisible

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_pos = event.globalPos() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if self.drag_pos:
            self.move(event.globalPos() - self.drag_pos)

    def mouseReleaseEvent(self, event):
        self.drag_pos = None

    def change_to_talking(self):
        self.set_image("assets\\talk.png")

    def change_to_idle(self):
        self.set_image("assets\\idle.png")


# class Subtitles(QLabel):
#     def __init__():
#         pass

#     def text():
#         return "hello"
