from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt


class PlaceholderPage(QWidget):
    def __init__(self, title: str):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 20)

        lbl = QLabel(f"{title}\n\nBu modül sonraki adımlarda inşa edilecek.")
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("color:#94A3B8; font-size:15px;")
        lay.addWidget(lbl)