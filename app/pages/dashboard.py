# app/pages/dashboard.py

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QGridLayout,
    QGroupBox, QLineEdit, QPushButton, QMessageBox, QTextBrowser
)
from PySide6.QtCore import Qt
from app.database import get_connection
from app.theme import COLORS, BTN_PRIMARY, BTN_ACCENT
from app.kullanim_kilavuzu import KILAVUZ_HTML


class _Card(QFrame):
    def __init__(self, title, value, hint=""):
        super().__init__()
        self.setObjectName("Card")
        self.setMinimumHeight(110)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 16, 18, 16)
        lay.setSpacing(6)

        self.t = QLabel(title.upper()); self.t.setObjectName("CardTitle")
        self.v = QLabel(str(value));   self.v.setObjectName("CardValue")
        self.h = QLabel(hint);         self.h.setObjectName("CardHint")

        lay.addWidget(self.t)
        lay.addWidget(self.v)
        lay.addStretch(1)
        lay.addWidget(self.h)

    def guncelle(self, value, hint=None):
        self.v.setText(str(value))
        if hint is not None:
            self.h.setText(hint)


class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(18)

        # --- Kartlar ---
        row = QHBoxLayout()
        row.setSpacing(14)
        
        self.card_ogrenci = _Card("Taşımalı Öğrenci", "0", "Veri bekleniyor")
        self.card_arac = _Card("Aktif Araç", "0", "Şoför ve plaka")
        self.card_guzergah = _Card("Güzergâh", "0", "Sistemde kayıtlı")
        self.card_uyari = _Card("Sistem Durumu", "-", "Kontrol ediliyor...")
        
        row.addWidget(self.card_ogrenci)
        row.addWidget(self.card_arac)
        row.addWidget(self.card_guzergah)
        row.addWidget(self.card_uyari)
        root.addLayout(row)

        # --- Okul Bilgileri Formu ---
        okul_group = QGroupBox("Kurum / Okul Bilgileri")
        okul_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold; border: 1px solid #E2E8F0; border-radius: 8px;
                margin-top: 10px; background-color: white;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; color: #12385A; }
        """)
        
        okul_lay = QGridLayout(okul_group)
        okul_lay.setContentsMargins(15, 25, 15, 15)
        okul_lay.setSpacing(10)

        style = "padding: 6px; border: 1px solid #CBD5E0; border-radius: 4px;"
        self.input_okul = QLineEdit()
        self.input_okul.setPlaceholderText("Örn: HASANDEDE İLKOKULU")
        self.input_okul.setStyleSheet(style)
        
        self.input_mdy = QLineEdit()
        self.input_mdy.setStyleSheet(style)
        
        self.input_mudur = QLineEdit()
        self.input_mudur.setStyleSheet(style)
        
        self.btn_okul_kaydet = QPushButton("💾 Bilgileri Kaydet")
        self.btn_okul_kaydet.setStyleSheet(BTN_PRIMARY)
        self.btn_okul_kaydet.clicked.connect(self.okul_bilgilerini_kaydet)

        okul_lay.addWidget(QLabel("Okul Adı:"), 0, 0)
        okul_lay.addWidget(self.input_okul, 0, 1, 1, 3)
        okul_lay.addWidget(QLabel("Müdür Yrd.:"), 1, 0)
        okul_lay.addWidget(self.input_mdy, 1, 1)
        okul_lay.addWidget(QLabel("Müdür:"), 1, 2)
        okul_lay.addWidget(self.input_mudur, 1, 3)
        okul_lay.addWidget(self.btn_okul_kaydet, 0, 4, 2, 1)

        root.addWidget(okul_group)

        # --- Uyarı ve Bilgi Paneli ---
        self.info_panel = QFrame()
        self.info_panel.setObjectName("Card")
        info_lay = QVBoxLayout(self.info_panel)
        info_lay.setContentsMargins(20, 20, 20, 20)
        info_lay.setSpacing(10)
        
        self.lbl_hosgeldin = QLabel("Sisteme Hoş Geldiniz! 👋")
        self.lbl_hosgeldin.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {COLORS['primary']};")
        
        self.lbl_durum = QLabel("Veriler yükleniyor...")
        self.lbl_durum.setStyleSheet("font-size: 14px; color: #4A5568;")
        self.lbl_durum.setWordWrap(True)
        
        info_lay.addWidget(self.lbl_hosgeldin)
        info_lay.addWidget(self.lbl_durum)

        # --- Kullanım kılavuzu (kaydırılabilir) ---
        lbl_kilavuz = QLabel("📘 Nasıl Kullanılır? — Adım Adım")
        lbl_kilavuz.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {COLORS['primary']}; margin-top: 6px;")
        info_lay.addWidget(lbl_kilavuz)

        self.kilavuz = QTextBrowser()
        self.kilavuz.setOpenExternalLinks(True)
        self.kilavuz.setStyleSheet("QTextBrowser { background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 6px 12px; }")
        self.kilavuz.document().setDocumentMargin(8)
        self.kilavuz.setHtml(KILAVUZ_HTML)
        info_lay.addWidget(self.kilavuz, 1)
        
        root.addWidget(self.info_panel, 1)

        self.verileri_yukle()

    def showEvent(self, event):
        super().showEvent(event)
        self.verileri_yukle()

    def verileri_yukle(self):
        conn = get_connection()
        cursor = conn.cursor()
        
        # Okul Bilgilerini Çek
        cursor.execute("SELECT okul_adi, mudur_yardimcisi, mudur FROM Ayarlar WHERE id = 1")
        ayar = cursor.fetchone()
        if ayar:
            self.input_okul.setText(ayar['okul_adi'] or "")
            self.input_mdy.setText(ayar['mudur_yardimcisi'] or "")
            self.input_mudur.setText(ayar['mudur'] or "")
        
        # İstatistikler
        cursor.execute("SELECT COUNT(*) as c FROM Ogrenciler")
        ogr_sayi = cursor.fetchone()['c']
        
        cursor.execute("SELECT COUNT(*) as c FROM Guzergahlar")
        guz_sayi = cursor.fetchone()['c']
        
        cursor.execute("SELECT COUNT(*) as c FROM Araclar WHERE plaka IS NOT NULL AND plaka != ''")
        arac_sayi = cursor.fetchone()['c']
        
        cursor.execute("""
            SELECT COUNT(*) as c FROM Guzergahlar g
            LEFT JOIN Araclar a ON g.id = a.guzergah_id
            WHERE a.id IS NULL
        """)
        eksik_arac = cursor.fetchone()['c']
        
        cursor.execute("""
            SELECT COUNT(*) as c FROM Guzergahlar g
            WHERE (SELECT COUNT(*) FROM Ogrenciler o WHERE o.guzergah_id = g.id) = 0
        """)
        eksik_ogrenci = cursor.fetchone()['c']

        cursor.execute("SELECT COUNT(*) as c FROM Araclar WHERE sofor_ad IS NULL OR sofor_ad = ''")
        eksik_sofor = cursor.fetchone()['c']
        
        conn.close()

        # Kartları Güncelle
        self.card_ogrenci.guncelle(ogr_sayi, "Sistemde kayıtlı öğrenci")
        self.card_guzergah.guncelle(guz_sayi, "Aktif güzergah")
        self.card_arac.guncelle(arac_sayi, f"{eksik_arac} güzergahın aracı eksik")
        
        if eksik_arac == 0 and eksik_sofor == 0 and eksik_ogrenci == 0 and guz_sayi > 0:
            self.card_uyari.guncelle("Hazır ✅", "Tüm atamalar tam")
            self.card_uyari.setStyleSheet(f"QFrame#Card {{ border: 1px solid {COLORS['success']}; }}")
        elif guz_sayi == 0:
            self.card_uyari.guncelle("Eksik ❌", "Henüz güzergah yok")
        else:
            self.card_uyari.guncelle("Eksik ⚠️", f"{eksik_arac + eksik_sofor + eksik_ogrenci} işlem bekliyor")

        # Bilgi Panelini Güncelle
        uyarilar = []
        if eksik_arac > 0:
            uyarilar.append(f"• <b>{eksik_arac}</b> güzergaha henüz araç/plaka ataması yapılmamış.")
        if eksik_sofor > 0:
            uyarilar.append(f"• <b>{eksik_sofor}</b> araca şoför adı girilmemiş.")
        if eksik_ogrenci > 0:
            uyarilar.append(f"• <b>{eksik_ogrenci}</b> güzergahta kayıtlı öğrenci bulunmuyor.")
            
        if not uyarilar:
            if guz_sayi == 0:
                self.lbl_durum.setText("Sisteme başlamak için sol menüden <b>Güzergahlar</b> sekmesine giderek Excel yüklemesi yapabilirsiniz.")
            else:
                self.lbl_durum.setText("<b>Harika!</b> Tüm verileriniz eksiksiz görünüyor. Sol menüden raporları yazdırmaya başlayabilirsiniz.")
        else:
            metin = "<b>Sistemde tamamlanması gereken işlemler var:</b><br><br>" + "<br>".join(uyarilar)
            self.lbl_durum.setText(metin)

    def okul_bilgilerini_kaydet(self):
        okul = self.input_okul.text().strip().upper()
        mdy = self.input_mdy.text().strip().upper()
        mudur = self.input_mudur.text().strip().upper()
        
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE Ayarlar SET okul_adi=?, mudur_yardimcisi=?, mudur=? WHERE id=1", (okul, mdy, mudur))
        conn.commit()
        conn.close()
        QMessageBox.information(self, "Başarılı", "Okul bilgileri başarıyla kaydedildi.")