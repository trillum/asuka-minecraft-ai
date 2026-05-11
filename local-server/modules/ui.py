import sys

from PyQt5.QtWidgets import QApplication, QLabel, QWidget
from PyQt5.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen, QPixmap
from PyQt5.QtCore import QTimer, Qt, QPoint

subtitle = None
window = None
qapp = None

class CompanionWindow(QWidget):
    def __init__(self, image_path):
        super().__init__()

        # Transparent, frameless, always on top
        self.setWindowFlags(
            Qt.FramelessWindowHint | # type: ignore
            Qt.WindowStaysOnTopHint | # type: ignore
            Qt.Tool # type: ignore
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
        
class SubtitleOverlay(QWidget):
    def __init__(self):
        super().__init__()

        self.text = "Hello subtitles"
        self.position_top = False  # toggle bottom/top

        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Tool
        )

        self.setAttribute(Qt.WA_TranslucentBackground)

        self.resize(800, 200)
        self.move(300, 300)

    def set_text(self, text):
        self.text = text
        self.update()

    def toggle_position(self):
        self.position_top = not self.position_top
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)

        painter.setRenderHint(QPainter.Antialiasing)

        # Font
        font = QFont("Arial", 28, QFont.Bold)
        painter.setFont(font)

        # Gradient fill
        gradient = QLinearGradient(0, 0, self.width(), 0)
        gradient.setColorAt(0.0, QColor(255, 0, 150))
        gradient.setColorAt(0.5, QColor(0, 200, 255))
        gradient.setColorAt(1.0, QColor(0, 255, 120))

        painter.setPen(QPen(Qt.NoPen))
        painter.setBrush(gradient)

        # Text position
        rect = self.rect()

        y = 50 if self.position_top else self.height() - 80
        text_rect = rect.adjusted(0, y, 0, 0)

        # Stroke (outline)
        pen = QPen(QColor(0, 0, 0), 4)
        painter.setPen(pen)
        painter.drawText(text_rect, Qt.AlignCenter, self.text)

        # Fill text over stroke
        painter.setPen(QPen(Qt.white))
        painter.drawText(text_rect, Qt.AlignCenter, self.text)
        
def run_gui():
    global window, qapp, subtitle
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
    qapp = QApplication(sys.argv)
    window = CompanionWindow("assets\\idle.png")
    # subtitle = SubtitleOverlay()
    # subtitle.show()
    
    timer = QTimer()
    timer.start(100)
    timer.timeout.connect(lambda: None)

    sys.exit(qapp.exec_())