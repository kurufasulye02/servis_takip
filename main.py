import os
import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from app.theme import QSS
from app.main_window import MainWindow


def kaynak_yolu(*parcalar):
    """Hem 'python main.py' ile hem de PyInstaller exe'sinde doğru klasörü verir."""
    kok = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(kok, *parcalar)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Taşımalı Servis Takip")
    app.setWindowIcon(QIcon(kaynak_yolu("assets", "ikon.ico")))
    app.setStyleSheet(QSS)

    w = MainWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
