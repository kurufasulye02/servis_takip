from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QLabel, QPushButton
)
from PySide6.QtCore import Signal, Qt
from app.theme import COLORS


class Sidebar(QFrame): # QWidget yerine QFrame kullanıyoruz
    """Sol dikey menü."""

    page_changed = Signal(int)

    MENU = [
        "Ana Sayfa",
        "Güzergahlar",
        "Araçlar & Şoförler",
        "Öğrenciler",
        "Öğrenci Yoklama Çizelgesi",
        "Şoför İmza Çizelgesi",
        "Denetim Modülü",
        "Çıktılar",
        "Ayarlar",
    ]

    def __init__(self):
        super().__init__()
        self.setObjectName("Sidebar")
        self.setFixedWidth(230)
        
        # KRİTİK DÜZELTME: Arka planın QSS ile boyanmasını zorunlu kılar
        self.setAttribute(Qt.WA_StyledBackground, True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Marka alanı
        brand = QFrame()
        b_layout = QVBoxLayout(brand)
        b_layout.setContentsMargins(20, 24, 20, 24)
        b_layout.setSpacing(4)

        title = QLabel("Servis Takip")
        title.setObjectName("BrandTitle")
        sub = QLabel("Taşımalı Öğrenci Yönetimi")
        sub.setObjectName("BrandSub")
        sub.setWordWrap(True)

        b_layout.addWidget(title)
        b_layout.addWidget(sub)
        layout.addWidget(brand)

        # Menü butonları
        self.buttons = []
        for i, text in enumerate(self.MENU):
            btn = QPushButton(text)
            btn.setObjectName("NavButton")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked, idx=i: self._select(idx))
            layout.addWidget(btn)
            self.buttons.append(btn)

        layout.addStretch(1)

        # Alt bilgi
        footer = QLabel("v0.1  •  Canlı Tema")
        footer.setStyleSheet(f"color:{COLORS['muted']}; font-size:11px; padding:0 20px 20px 20px;")
        layout.addWidget(footer)

        self._select(0)

    def _select(self, index: int):
        for i, b in enumerate(self.buttons):
            b.setChecked(i == index)
        self.page_changed.emit(index)