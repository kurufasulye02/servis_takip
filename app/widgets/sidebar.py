from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QLabel, QPushButton, QWidget
)
from PySide6.QtCore import Signal, Qt
from app.theme import COLORS
from app.version import APP_VERSION


class Sidebar(QFrame):  # QWidget yerine QFrame kullanıyoruz
    """Sol dikey menü (akordeon gruplu)."""

    page_changed = Signal(int)

    # Sayfa sırası = main_window.py'deki QStackedWidget sırası
    MENU = [
        "Ana Sayfa",
        "Güzergahlar",
        "Araçlar & Şoförler",
        "Öğrenciler",
        "Öğrenci Yoklama Çizelgesi",
        "Şoför İmza Çizelgesi",
        "Normal Taşıma Takibi",
        "Özel Eğitim Taşıma Takibi",
        "Denetim Modülü",
        "Çıktılar",
        "Ayarlar",
    ]

    # Akordeon grupları: grubun ilk sayfasının indeksi -> (grup başlığı, [(sayfa indeksi, menüdeki etiket), ...])
    GRUPLAR = {
        6: ("Aylık Taşıma Takibi", [(6, "Normal Taşıma"), (7, "Özel Eğitim Taşıma")]),
    }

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
        self.buttons = {}          # sayfa indeksi -> buton
        self.gruplar = {}          # ilk sayfa indeksi -> (başlık butonu, alt kutu, başlık metni, sayfa indeksleri)
        gruplu_sayfalar = {i for _, alt in self.GRUPLAR.values() for i, _ in alt}

        for i, text in enumerate(self.MENU):
            if i in self.GRUPLAR:
                self._grup_olustur(layout, i)
            elif i in gruplu_sayfalar:
                continue                      # grubun içinde zaten oluşturuldu
            else:
                btn = QPushButton(text.replace("&", "&&"))      # tek & kısayol işareti sayılıp kaybolmasın
                btn.setObjectName("NavButton")
                btn.setCheckable(True)
                btn.setCursor(Qt.PointingHandCursor)
                btn.clicked.connect(lambda checked, idx=i: self._select(idx))
                layout.addWidget(btn)
                self.buttons[i] = btn

        layout.addStretch(1)

        # Alt bilgi
        footer = QLabel(f"v{APP_VERSION}  •  Canlı Tema")
        footer.setStyleSheet(f"color:{COLORS['muted']}; font-size:11px; padding:0 20px 20px 20px;")
        layout.addWidget(footer)

        self._select(0)

    def _grup_olustur(self, layout, ilk):
        baslik, altlar = self.GRUPLAR[ilk]
        ust = QPushButton()
        ust.setObjectName("NavGroup")
        ust.setCursor(Qt.PointingHandCursor)
        layout.addWidget(ust)

        kutu = QWidget()
        kutu.setObjectName("NavSubBox")
        kutu.setAttribute(Qt.WA_StyledBackground, True)
        kl = QVBoxLayout(kutu)
        kl.setContentsMargins(0, 0, 0, 0)
        kl.setSpacing(0)
        for idx, etiket in altlar:
            b = QPushButton(etiket)
            b.setObjectName("SubNavButton")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda checked, n=idx: self._select(n))
            kl.addWidget(b)
            self.buttons[idx] = b
        kutu.setVisible(False)
        layout.addWidget(kutu)

        self.gruplar[ilk] = (ust, kutu, baslik, [i for i, _ in altlar])
        ust.clicked.connect(lambda _=False, g=ilk: self._grup_ac_kapa(g))
        self._grup_baslik_guncelle(ilk)

    def _grup_baslik_guncelle(self, ilk):
        ust, kutu, baslik, _ = self.gruplar[ilk]
        ust.setText(f"{baslik}    {'▾' if kutu.isVisible() else '▸'}")

    def _grup_ac_kapa(self, ilk):
        ust, kutu, _, _ = self.gruplar[ilk]
        kutu.setVisible(not kutu.isVisible())
        self._grup_baslik_guncelle(ilk)

    def _select(self, index: int):
        for i, b in self.buttons.items():
            b.setChecked(i == index)
        for ilk, (ust, kutu, _, sayfalar) in self.gruplar.items():
            aktif = index in sayfalar
            if aktif:
                kutu.setVisible(True)         # seçili sayfanın grubu açık kalsın
            ust.setProperty("aktif", aktif)
            ust.style().unpolish(ust)
            ust.style().polish(ust)
            self._grup_baslik_guncelle(ilk)
        self.page_changed.emit(index)
