# app/main_window.py

from datetime import datetime
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QStackedWidget, QFrame, QStatusBar, QMessageBox
)
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices

# Tema ve Bileşenler
from app.theme import COLORS
from app.widgets.sidebar import Sidebar

# Sayfalar
from app.pages.dashboard import DashboardPage
from app.pages.routes import RoutesPage
from app.pages.vehicles import VehiclesPage
from app.pages.students import StudentsPage
from app.pages.placeholder import PlaceholderPage
from app.pages.attendance import AttendancePage
from app.pages.signature import SignaturePage
from app.pages.tracking import NormalTakipPage, OzelEgitimTakipPage
from app.pages.inspection import InspectionPage
from app.pages.documents import DocumentsPage
from app.pages.settings import SettingsPage


# Sürüm ve Güncelleme
from app.version import APP_VERSION, GITHUB_REPO
from app.utils.update_checker import UpdateCheckerWorker


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Taşımalı Servis Takip Sistemi")
        self.resize(1280, 800) # Ekranı biraz daha genişlettik
        self.setMinimumSize(1100, 700)

        # Ana widget ve düzen
        root = QWidget()
        root.setObjectName("Root")
        self.setCentralWidget(root)

        main_layout = QHBoxLayout(root)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 1. Sol Menü (Sidebar)
        self.sidebar = Sidebar()
        main_layout.addWidget(self.sidebar)

        # 2. Sağ Taraf (Header + Sayfa İçeriği)
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # --- Header (Üst Bilgi Çubuğu) ---
        header = QWidget()
        header.setObjectName("Header")
        header.setFixedHeight(72)
        h_lay = QHBoxLayout(header)
        h_lay.setContentsMargins(24, 12, 24, 12)

        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        
        self.page_title = QLabel("Ana Sayfa")
        self.page_title.setObjectName("PageTitle")
        
        self.page_sub = QLabel("Genel durum ve özet bilgiler")
        self.page_sub.setObjectName("PageSub")
        
        title_box.addWidget(self.page_title)
        title_box.addWidget(self.page_sub)

        h_lay.addLayout(title_box)
        h_lay.addStretch(1)

        # Sağ üstteki tarih/saat bilgisi
        info = QLabel(datetime.now().strftime("%d.%m.%Y  •  %H:%M"))
        info.setObjectName("HeaderInfo")
        h_lay.addWidget(info)

        right_layout.addWidget(header)

        # --- Sayfa İçerik Alanı (StackedWidget) ---
        # Yeni sıralamaya göre sayfaları ekliyoruz
        self.stack = QStackedWidget()
        self.stack.addWidget(DashboardPage())           # 0: Ana Sayfa
        self.stack.addWidget(RoutesPage())              # 1: Güzergahlar
        self.stack.addWidget(VehiclesPage())            # 2: Araçlar & Şoförler
        self.stack.addWidget(StudentsPage())            # 3: Öğrenciler
        self.stack.addWidget(AttendancePage())          # 4: Öğrenci Yoklama Çizelgesi
        self.stack.addWidget(SignaturePage())           # 5: Şoför İmza Çizelgesi
        self.stack.addWidget(NormalTakipPage())         # 6: Aylık Taşıma Takibi › Normal Taşıma
        self.stack.addWidget(OzelEgitimTakipPage())     # 7: Aylık Taşıma Takibi › Özel Eğitim Taşıma
        self.stack.addWidget(InspectionPage())          # 8: Denetim Modülü
        self.stack.addWidget(DocumentsPage())           # 9: Çıktılar
        self.stack.addWidget(SettingsPage())            # 10: Ayarlar
                   
        right_layout.addWidget(self.stack, 1)

        main_layout.addLayout(right_layout, 1)

        # Sidebar tıklama olayını bağla
        self.sidebar.page_changed.connect(self._on_page_changed)

        # --- Durum Çubuğu (Status Bar) ---
        sb = QStatusBar()
        self.setStatusBar(sb)
        
        # Sol taraf: Durum mesajları için
        sb.showMessage("Hazır  •  Güncellemeler kontrol ediliyor...")

        # Sağ taraf: Kalıcı Sürüm Etiketi
        self.version_label = QLabel(f"v{APP_VERSION}")
        self.version_label.setStyleSheet("color: #A0AEC0; font-weight: 600; padding-right: 15px;")
        sb.addPermanentWidget(self.version_label)

        # Uygulama açılırken güncellemeleri kontrol et
        self._check_for_updates()

    def _on_page_changed(self, idx: int):
        """Sidebar'dan bir menü seçildiğinde çalışır."""
        self.stack.setCurrentIndex(idx)
        self.page_title.setText(Sidebar.MENU[idx])
        
        # Alt başlıkları yeni sıralamaya göre güncelle
        subtitles = [
            "Genel durum ve özet bilgiler",                      # 0: Ana Sayfa
            "Güzergâh tanımlamaları ve rotalar",                 # 1: Güzergahlar
            "Araç, plaka ve şoför bilgileri",                    # 2: Araçlar & Şoförler
            "Taşımalı öğrenci kayıtları ve eşleştirmeleri",      # 3: Öğrenciler
            "Günlük servis biniş/iniş takibi",                   # 4: Öğrenci Yoklama
            "Aylık şoför imza ve hakediş föyleri",               # 5: Şoför İmza
            "Normal taşıma yapan sorumlu taşıtların aylık takip çizelgesi",          # 6: Normal Taşıma
            "Özel eğitim taşıtları ve rehber personelin aylık takip çizelgesi",      # 7: Özel Eğitim Taşıma
            "Okul servis aracı denetim formu",                   # 8: Denetim Modülü
            "Belge ve rapor yazdırma merkezi",                   # 9: Çıktılar
            "Sistem ayarları ve veritabanı işlemleri"            # 10: Ayarlar
        ]
        if idx < len(subtitles):
            self.page_sub.setText(subtitles[idx])

    def _check_for_updates(self):
        """Arka planda GitHub'ı kontrol eden iş parçacığını başlatır."""
        self.update_worker = UpdateCheckerWorker(APP_VERSION, GITHUB_REPO)
        self.update_worker.update_checked.connect(self._on_update_checked)
        self.update_worker.error_occurred.connect(self._on_update_error)
        self.update_worker.start()

    def _on_update_checked(self, is_newer, latest_version, url, body):
        """Güncelleme kontrolü başarılı olduğunda çalışır."""
        if is_newer:
            self.statusBar().showMessage(f"🚀 Yeni sürüm mevcut: v{latest_version}!")
            self.statusBar().setStyleSheet("color: #00D2D3; font-weight: bold;")
            
            # Kullanıcıya sorulacak pencereyi hazırla
            msg = QMessageBox(self)
            msg.setWindowTitle("Güncelleme Mevcut")
            msg.setIcon(QMessageBox.Information)
            msg.setText(f"Yeni bir sürüm yayınlandı: v{latest_version}")
            msg.setInformativeText("Yenilikleri görmek ve yeni sürümü indirmek ister misiniz?")
            
            msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
            msg.setDefaultButton(QMessageBox.Yes)
            msg.button(QMessageBox.Yes).setText("Evet, Sayfaya Git")
            msg.button(QMessageBox.No).setText("Daha Sonra")

            # Modern görünüm için stil
            msg.setStyleSheet("""
                QMessageBox {
                    background-color: #FFFFFF;
                }
                QPushButton {
                    padding: 6px 14px;
                    border-radius: 4px;
                    font-weight: bold;
                }
                QPushButton:default {
                    background-color: #00D2D3;
                    color: #1E1C3D;
                }
            """)

            reply = msg.exec()

            # Kullanıcı "Evet" derse tarayıcıda linki aç
            if reply == QMessageBox.Yes:
                QDesktopServices.openUrl(QUrl(url))
                
        else:
            self.statusBar().showMessage("Uygulama güncel.")
            self.statusBar().setStyleSheet("color: #2D3748;")

    def _on_update_error(self, error_msg):
        """Güncelleme kontrolü başarısız olduğunda (internet yok vb.) çalışır."""
        print(f"[Güncelleme Hatası]: {error_msg}")
        self.statusBar().showMessage("Hazır  •  Güncelleme kontrolü yapılamadı (Çevrimdışı olabilirsiniz).")