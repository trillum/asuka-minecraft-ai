import sys

from PyQt5.QtWidgets import QApplication, QLabel, QWidget
from PyQt5.QtGui import QColor, QFont, QFontMetrics, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap
from PyQt5.QtCore import QTimer, Qt, QPoint, QObject, pyqtSignal

from modules.settings import get_config

subtitle = None
window = None
qapp = None
ui_signals = None

class UISignals(QObject):
    """Thread-safe signal emitter for UI updates"""
    show_subtitles = pyqtSignal(str)  # text to display
    hide_subtitles = pyqtSignal()
    change_to_talking = pyqtSignal()
    change_to_idle = pyqtSignal()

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
        
        if get_config().enable_asuka_sprite == True:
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

        self.text = ""
        self.position_top = False

        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(800, 200)
        self._reposition()

    def _reposition(self):
        """Center the overlay horizontally, placed near bottom (or top) of screen."""
        screen = QApplication.primaryScreen().availableGeometry()
        w, h = self.width(), self.height()
        x = screen.x() + (screen.width() - w) // 2
        if self.position_top:
            y = screen.y() + 25
        else:
            y = screen.y() + screen.height() - h - 25  # 40px margin from edge
        self.move(x, y)

    def set_text(self, text):
        self.text = text
        self.update()

    def toggle_position(self):
        self.position_top = not self.position_top
        self._reposition()  # re-center after toggling
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Available space with some margin
        max_width = self.width() - 20
        max_height = self.height() - 20

        # Start with desired font size and scale down if needed
        font_size = 28
        words = self.text.split()
        
        while font_size > 8:  # Minimum font size
            font = QFont("Arial", font_size, QFont.Bold)
            painter.setFont(font)
            fm = QFontMetrics(font)
            
            # Wrap text to fit within max_width
            lines = []
            current_line = ""
            
            for word in words:
                test_line = (current_line + " " + word).strip()
                if fm.horizontalAdvance(test_line) <= max_width:
                    current_line = test_line
                else:
                    if current_line:
                        lines.append(current_line)
                    current_line = word
            if current_line:
                lines.append(current_line)
            
            # Calculate total height needed
            line_height = fm.ascent() + fm.descent() + 5
            total_height = len(lines) * line_height
            
            # Check if it fits in available height
            if total_height <= max_height:
                break
            
            # Otherwise, reduce font size and try again
            font_size -= 2
        
        # Now draw the text
        font = QFont("Arial", font_size, QFont.Bold)
        painter.setFont(font)
        fm = QFontMetrics(font)
        line_height = fm.ascent() + fm.descent() + 5
        
        # Calculate starting Y position to center vertically
        total_height = len(lines) * line_height
        start_y = (self.height() - total_height) / 2 + fm.ascent()
        
        # Draw each line
        for i, line in enumerate(lines):
            text_width = fm.horizontalAdvance(line)
            x = (self.width() - text_width) / 2
            y = start_y + i * line_height
            
            # Build text path for this line
            path = QPainterPath()
            path.addText(x, y, font, line)
            
            # Stroke (outline)
            painter.setPen(QPen(QColor(0, 0, 0), 4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.setBrush(Qt.NoBrush)
            painter.drawPath(path)
            
            # White with slight pink fill
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(255, 240, 245))  # Misty rose - white with slight pink
            painter.drawPath(path)
        
def get_qapp():
    return qapp

def get_subtitles():
    return subtitle

def get_window():
    return window

def get_ui_signals():
    global ui_signals
    return ui_signals

def run_gui():
    global window, qapp, subtitle, ui_signals
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
    qapp = QApplication(sys.argv)
    window = CompanionWindow("assets\\idle.png")
    subtitle = SubtitleOverlay()
    ui_signals = UISignals()
    
    # Connect signals to slots
    ui_signals.show_subtitles.connect(lambda text: (subtitle.set_text(text), subtitle.show()))
    ui_signals.hide_subtitles.connect(subtitle.hide)
    ui_signals.change_to_talking.connect(window.change_to_talking)
    ui_signals.change_to_idle.connect(window.change_to_idle)

    timer = QTimer()
    timer.start(100)
    timer.timeout.connect(lambda: None)

    sys.exit(qapp.exec_())