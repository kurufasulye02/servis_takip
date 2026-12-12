# app/pages/settings.py

import os
import sqlite3
from datetime import datetime
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
    QGroupBox, QMessageBox, QFileDialog, QFormLayout
)
from PySide6.QtCore import Qt
from app.theme import COLORS, BTN_PRIMARY, BTN_ACCENT, BTN_DANGER
from app.version import APP_VERSION, GITHUB_REPO
from app.database import DB_PATH, get_connection, init_db

class SettingsPage(QWidget):
    def __init__(self):
        super().__init__()
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(20)

        # ==================== VERİTABANI İŞLEMLERİ ====================
        db_group = QGroupBox("Veritabanı Yönetimi")
        db_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold; border: 1px solid #E2E8F0; border-radius: 8px;
                margin-top: 10px; background-color: white; padding-top: 15px;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; color: #12385A; }
        """)
        
        db_layout = QVBoxLayout(db_group)
        db_layout.setContentsMargins(15, 25, 15, 15)
        db_layout.setSpacing(15)

        lbl_info = QLabel("Sistemdeki tüm veriler (öğrenciler, güzergahlar, araçlar ve şoförler) tek bir veritabanı dosyasında saklanır. Veri kaybı yaşamamak için düzenli olarak yedek almanız önerilir.")
        lbl_info.setWordWrap(True)
        lbl_info.setStyleSheet("color: #4A5568; font-size: 13px;")
        db_layout.addWidget(lbl_info)

        # Yedekleme Butonu
        btn_layout = QHBoxLayout()
        
        self.btn_yedekle = QPushButton("💾 Veritabanını Yedekle")
        self.btn_yedekle.setStyleSheet(BTN_PRIMARY)
        self.btn_yedekle.clicked.connect(self.yedekle)
        
        self.btn_geri_yukle = QPushButton("📂 Yedekten Geri Yükle")
        self.btn_geri_yukle.setStyleSheet(BTN_ACCENT)
        self.btn_geri_yukle.clicked.connect(self.geri_yukle)

        btn_layout.addWidget(self.btn_yedekle)
        btn_layout.addWidget(self.btn_geri_yukle)
        btn_layout.addStretch()
        
        db_layout.addLayout(btn_layout)
        
        # Sıfırlama Butonu
        self.btn_sifirla = QPushButton("🗑️ Tüm Veritabanını Sıfırla (Tehlikeli)")
        self.btn_sifirla.setStyleSheet(BTN_DANGER)
        self.btn_sifirla.clicked.connect(self.sifirla)
        db_layout.addWidget(self.btn_sifirla)

        main_layout.addWidget(db_group)

        # ==================== SİSTEM BİLGİLERİ ====================
        info_group = QGroupBox("Sistem Bilgileri")
        info_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold; border: 1px solid #E2E8F0; border-radius: 8px;
                margin-top: 10px; background-color: white; padding-top: 15px;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; color: #12385A; }
        """)
        
        info_layout = QFormLayout(info_group)
        info_layout.setContentsMargins(15, 25, 15, 15)
        info_layout.setSpacing(10)

        self.lbl_versiyon = QLabel(f"v{APP_VERSION}")
        self.lbl_versiyon.setStyleSheet("font-weight: bold; color: #2D3748;")
        
        self.lbl_github = QLabel(f"github.com/{GITHUB_REPO}")
        self.lbl_github.setStyleSheet("color: #0EA5A4;")
        
        self.lbl_veritabani_yolu = QLabel(DB_PATH)
        self.lbl_veritabani_yolu.setStyleSheet("color: #718096; font-size: 11px;")
        self.lbl_veritabani_yolu.setWordWrap(True)

        info_layout.addRow("Uygulama Sürümü:", self.lbl_versiyon)
        info_layout.addRow("GitHub Deposu:", self.lbl_github)
        info_layout.addRow("Veritabanı Konumu:", self.lbl_veritabani_yolu)

        main_layout.addWidget(info_group)
        main_layout.addStretch()

    def yedekle(self):
        varsayilan_adi = f"servis_takip_yedek_{datetime.now():%Y%m%d_%H%M}.db"
        yol, _ = QFileDialog.getSaveFileName(self, "Veritabanını Yedekle", varsayilan_adi, "SQLite Veritabanı (*.db)")
        if yol:
            try:
                veritabani_yedekle(yol)
                QMessageBox.information(self, "Başarılı", f"Veritabanı başarıyla yedeklendi:\n{yol}")
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Yedekleme sırasında hata oluştu:\n{str(e)}")

    def geri_yukle(self):
        yol, _ = QFileDialog.getOpenFileName(self, "Yedek Dosyasını Seç", "", "SQLite Veritabanı (*.db)")
        if not yol:
            return
        cevap = QMessageBox.warning(self, "Emin misiniz?",
            "Mevcut verilerin yerine yedekteki veriler yüklenecek.\n"
            "Güvenlik için mevcut veritabanının otomatik bir yedeği alınacak.\n\nDevam etmek istiyor musunuz?",
            QMessageBox.Yes | QMessageBox.No)
        if cevap != QMessageBox.Yes:
            return
        try:
            oto = otomatik_yedek("geri_yukleme_oncesi")
            yedekten_geri_yukle(yol)
            QMessageBox.information(self, "Başarılı",
                f"Veritabanı geri yüklendi.\n\nÖnceki verilerin yedeği:\n{oto}\n\n"
                "Tüm listelerin yenilenmesi için programı yeniden başlatmanız önerilir.")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Geri yükleme sırasında hata oluştu:\n{str(e)}")

    def sifirla(self):
        cevap = QMessageBox.critical(self, "DİKKAT! Tüm Veriler Silinecek",
            "Bu işlem tüm öğrencileri, güzergahları, araçları, şoförleri ve okul bilgilerini silecektir.\n"
            "Güvenlik için silmeden önce otomatik bir yedek alınacak.\n\nDevam etmek istediğinize emin misiniz?",
            QMessageBox.Yes | QMessageBox.No)
        if cevap != QMessageBox.Yes:
            return
        try:
            oto = otomatik_yedek("sifirlama_oncesi")
            veritabanini_sifirla()
            QMessageBox.information(self, "Başarılı",
                f"Veritabanı sıfırlandı. Tüm veriler temizlendi.\n\nSilinen verilerin yedeği:\n{oto}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Sıfırlama sırasında hata oluştu:\n{str(e)}")


# ----------------------------------------------------------------------
# Veritabanı işlemleri
# Dosya silinmiyor / üzerine kopyalanmıyor: program açıkken başka sayfalar
# veritabanına bağlı olduğu için Windows dosyayı kilitliyor (WinError 32).
# Bunun yerine SQLite'ın kendi yedekleme (backup) API'si ve SQL komutları kullanılıyor.
# ----------------------------------------------------------------------
VERI_TABLOLARI = ["TakipGunleri", "TakipNotlari", "RehberGunleri", "RehberNotlari", "Ogrenciler", "Araclar", "Guzergahlar", "Okullar"]   # silme sırası (bağımlılık)


def veritabani_yedekle(hedef_yol):
    """Program açıkken bile tutarlı bir kopya alır."""
    kaynak = get_connection()
    hedef = sqlite3.connect(hedef_yol)
    try:
        kaynak.backup(hedef)
    finally:
        hedef.close()
        kaynak.close()


def otomatik_yedek(etiket):
    """Veritabanının yanındaki 'yedekler' klasörüne zaman damgalı yedek alır, yolunu döndürür."""
    klasor = os.path.join(os.path.dirname(DB_PATH), "yedekler")
    os.makedirs(klasor, exist_ok=True)
    yol = os.path.join(klasor, f"servis_takip_{etiket}_{datetime.now():%Y%m%d_%H%M%S}.db")
    veritabani_yedekle(yol)
    return yol


def yedekten_geri_yukle(kaynak_yol):
    # Önce dosyanın gerçekten bu programın yedeği olduğunu kontrol et
    kaynak = sqlite3.connect(f"file:{kaynak_yol}?mode=ro", uri=True)
    try:
        tablolar = {r[0] for r in kaynak.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {"Guzergahlar", "Ogrenciler", "Araclar"} <= tablolar:
            raise ValueError("Seçilen dosya bu programa ait bir yedek değil.")
        hedef = get_connection()
        try:
            kaynak.backup(hedef)       # mevcut veritabanının içeriğini yedekle değiştirir
        finally:
            hedef.close()
    finally:
        kaynak.close()
    init_db()   # eski sürüm yedeğiyse eksik sütunları tamamla


def veritabanini_sifirla():
    conn = get_connection()
    try:
        cur = conn.cursor()
        for t in VERI_TABLOLARI:
            cur.execute(f"DELETE FROM {t}")
        cur.execute("UPDATE Ayarlar SET okul_adi='', mudur_yardimcisi='', mudur='' WHERE id=1")
        cur.execute("DELETE FROM sqlite_sequence")     # ID sayaçlarını sıfırla
        conn.commit()
    finally:
        conn.close()
    init_db()
