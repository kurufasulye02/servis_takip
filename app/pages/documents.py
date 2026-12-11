# app/pages/documents.py

import os
import calendar
import re
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QComboBox, QSpinBox,
    QTableWidget, QTableWidgetItem, QFileDialog, QMessageBox, QCheckBox,
    QHeaderView, QAbstractItemView, QGroupBox, QLabel, QTabWidget, QProgressDialog,
    QApplication
)
from PySide6.QtGui import (
    QPainter, QPageLayout, QPageSize, QFont, QFontMetrics, QFontMetricsF, QColor, QPen, QImage, QPixmap
)
from PySide6.QtPrintSupport import QPrinter, QPrintDialog
from PySide6.QtCore import Qt, QMarginsF, QRectF, QDate
from app.theme import COLORS, BTN_PRIMARY, BTN_ACCENT, BTN_GRAY
from app.database import get_connection
from app.pages.signature import ImzaCizici, veri_getir as imza_veri_getir, a4_dikey_printer

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
         "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
GUNLER = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]

# --- YOKLAMA ÇİZİCİ (QPainter Tabanlı) ---
PAGE_W, PAGE_H = 297.0, 210.0
MARGIN = 10.0
ALAN_W = PAGE_W - 2 * MARGIN
ALAN_H = PAGE_H - 2 * MARGIN

TABLO_Y = 16.0
BASLIK_H = 24.0
SATIR_H = 6.0
ALT_BLOK_H = 48.0
SATIR_KAPASITE = int((ALAN_H - TABLO_Y - BASLIK_H - ALT_BLOK_H) / SATIR_H)
MIN_SATIR = 9
BOS_EK_SATIR = 3

SABIT_SUTUNLAR = [("SIRA NO", 8.0, True), ("SINIF", 38.0, False),
                  ("OKUL NO", 10.0, True), ("ADI - SOYADI", 46.0, False)]

HAFTASONU = QColor("#C6EFCE")
YAZI = "Arial"
TARIH_YAZI = "Times New Roman"

def tr_upper(s):
    return s.replace("i", "İ").replace("ı", "I").upper()

def egitim_yili(yil, ay):
    return f"{yil}-{yil + 1}" if ay >= 9 else f"{yil - 1}-{yil}"

class YoklamaCizici:
    def __init__(self, veri):
        self.v = veri
        n = len(veri["ogrenciler"])
        toplam = max(n + BOS_EK_SATIR, MIN_SATIR)
        satirlar = list(veri["ogrenciler"]) + [None] * (toplam - n)
        self.sayfalar = [satirlar[i:i + SATIR_KAPASITE] for i in range(0, toplam, SATIR_KAPASITE)]
        self.k = 1.0

    def r(self, x, y, w, h):
        k = self.k
        return QRectF((MARGIN + x) * k, (MARGIN + y) * k, w * k, h * k)

    def font(self, boyut, bold=False, underline=False, aile=YAZI):
        f = QFont(aile)
        f.setPointSizeF(boyut)
        f.setBold(bold)
        f.setUnderline(underline)
        return f

    def metin(self, p, x, y, w, h, s, boyut, bold=False, hizala=Qt.AlignHCenter, underline=False, sigdir=False, pay=0.8):
        s = "" if s is None else str(s)
        f = self.font(boyut, bold, underline)
        rect = self.r(x + pay, y, max(w - 2 * pay, 0.1), h)
        if sigdir:
            while boyut > 5 and QFontMetricsF(f, p.device()).horizontalAdvance(s) > rect.width():
                boyut -= 0.25
                f.setPointSizeF(boyut)
        p.setFont(f)
        s = QFontMetricsF(f, p.device()).elidedText(s, Qt.ElideRight, rect.width())
        p.drawText(rect, hizala | Qt.AlignVCenter, s)

    def dikey_metin(self, p, x, y, w, h, s, boyut, aile=YAZI, hizala=Qt.AlignHCenter):
        k = self.k
        p.setFont(self.font(boyut, aile=aile))
        p.save()
        p.translate((MARGIN + x) * k, (MARGIN + y + h) * k)
        p.rotate(-90)
        p.drawText(QRectF(1.0 * k, 0, (h - 2.0) * k, w * k), hizala | Qt.AlignVCenter, s)
        p.restore()

    def ciz(self, p, sayfa_no):
        self.k = p.device().logicalDpiX() / 25.4
        v = self.v
        yil, ay = v["yil"], v["ay"]
        gun_sayisi = calendar.monthrange(yil, ay)[1]
        gun_w = (ALAN_W - sum(s[1] for s in SABIT_SUTUNLAR)) / gun_sayisi
        haftasonu = [calendar.weekday(yil, ay, g) >= 5 for g in range(1, gun_sayisi + 1)]

        ince = QPen(Qt.black)
        ince.setWidthF(0.2 * self.k)
        p.setPen(ince)

        okul_adi = v.get("okul_adi", "OKUL ADI")
        self.metin(p, 0, 0, ALAN_W, 7, f"{v['guzergah']} {okul_adi}'NA TAŞINAN ÖĞRENCİ LİSTESİ", 12, bold=True, underline=True, sigdir=True)
        self.metin(p, 0, 7, 40, 8, "AİT OLDUĞU AY", 11, bold=True, hizala=Qt.AlignLeft)
        self.metin(p, 40, 7, 62, 8, f"{tr_upper(AYLAR[ay - 1])} {yil}", 13, bold=True, hizala=Qt.AlignLeft)
        self.metin(p, 102, 7, 175, 8, f"{egitim_yili(yil, ay)} EĞİTİM ÖĞRETİM YILI", 13, bold=True, hizala=Qt.AlignLeft)

        satirlar = self.sayfalar[sayfa_no]
        y0 = TABLO_Y
        tablo_h = BASLIK_H + SATIR_H * len(satirlar)

        x_gun0 = sum(s[1] for s in SABIT_SUTUNLAR)
        for i, hs in enumerate(haftasonu):
            if hs:
                p.fillRect(self.r(x_gun0 + i * gun_w, y0, gun_w, tablo_h), HAFTASONU)

        x = 0.0
        for ad, w, dikey in SABIT_SUTUNLAR:
            p.drawRect(self.r(x, y0, w, BASLIK_H))
            if dikey:
                self.dikey_metin(p, x, y0, w, BASLIK_H, ad, 8)
            else:
                self.metin(p, x, y0, w, BASLIK_H, ad, 9)
            x += w
        for g in range(1, gun_sayisi + 1):
            gx = x_gun0 + (g - 1) * gun_w
            p.drawRect(self.r(gx, y0, gun_w, BASLIK_H))
            gun_adi = GUNLER[calendar.weekday(yil, ay, g)]
            self.dikey_metin(p, gx, y0, gun_w, BASLIK_H, f"{g:02d} {AYLAR[ay - 1][:3]} {gun_adi}", 7, aile=TARIH_YAZI, hizala=Qt.AlignLeft)

        bas_sira = sayfa_no * SATIR_KAPASITE
        for j, ogr in enumerate(satirlar):
            y = y0 + BASLIK_H + j * SATIR_H
            degerler = [str(bas_sira + j + 1), "", "", ""]
            if ogr is not None:
                degerler[1:] = [ogr["sinif"] or "", ogr["okul_no"] or "", ogr["ad_soyad"] or ""]
            x = 0.0
            for (ad, w, _), deger, kol in zip(SABIT_SUTUNLAR, degerler, range(4)):
                p.drawRect(self.r(x, y, w, SATIR_H))
                sola = kol in (1, 3)
                self.metin(p, x, y, w, SATIR_H, deger, 8 if kol != 1 else 7, hizala=Qt.AlignLeft if sola else Qt.AlignHCenter, sigdir=sola)
                x += w
            for g in range(gun_sayisi):
                p.drawRect(self.r(x_gun0 + g * gun_w, y, gun_w, SATIR_H))

        if sayfa_no == len(self.sayfalar) - 1:
            ay_y = y0 + tablo_h + 6
            lx, vx = 60.0, 95.0
            self.metin(p, lx, ay_y, 60, 6, "ARACA AİT BİLGİLER", 10, underline=True, hizala=Qt.AlignLeft, pay=0)
            self.metin(p, lx, ay_y + 8, 35, 6, "Şoförün Adı:", 10, hizala=Qt.AlignLeft, pay=0)
            self.metin(p, vx, ay_y + 8, 60, 6, v["sofor"], 10, hizala=Qt.AlignLeft, pay=0)
            self.metin(p, 160, ay_y + 8, 20, 6, "CEP TEL:", 10, hizala=Qt.AlignLeft, pay=0)
            self.metin(p, 180, ay_y + 8, 60, 6, v["tel"], 10, hizala=Qt.AlignLeft, pay=0)
            self.metin(p, lx, ay_y + 14, 35, 6, "Plaka Numarası:", 10, hizala=Qt.AlignLeft, pay=0)
            self.metin(p, vx, ay_y + 14, 60, 6, v["plaka"], 10, hizala=Qt.AlignLeft, pay=0)
            self.metin(p, lx, ay_y + 20, 35, 6, "Görevli Öğretmenler:", 10, hizala=Qt.AlignLeft, pay=0)
            self.metin(p, vx, ay_y + 20, 120, 6, v["ogretmen"], 10, hizala=Qt.AlignLeft, pay=0)

            self.metin(p, 0, ALAN_H - 12, ALAN_W, 5, "NOT: ŞOFÖR İSİMLERİ VE ARAÇ PLAKALARI DEĞİŞİKLİK GÖSTEREBİLİR. TELEFON NUMARALARI İLE BİRLİKTE GÜNCELLEMENİZ RİCA OLUNUR.", 9, hizala=Qt.AlignLeft, sigdir=True, pay=0)
            self.metin(p, 0, ALAN_H - 7, ALAN_W, 5, "YENİ GELEN ÖĞRENCİ VARSA EKLEYİNİZ. MERKEZDEN GELEN ÖĞRENCİLERİN YANINA MERKEZ OLARAK YAZINIZ.", 9, hizala=Qt.AlignLeft, sigdir=True, pay=0)

    def yazdir(self, printer):
        p = QPainter(printer)
        p.setRenderHint(QPainter.Antialiasing)
        for i in range(len(self.sayfalar)):
            if i: printer.newPage()
            self.ciz(p, i)
        p.end()

def yoklama_veri_getir(guzergah_id, ay, yil):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT okul_adi FROM Ayarlar WHERE id=1")
    ayar = cursor.fetchone()
    okul_adi = ayar['okul_adi'] if ayar and ayar['okul_adi'] else "OKUL ADI"

    cursor.execute("""
        SELECT g.guzergah_adi, a.plaka, a.sofor_ad, a.sofor_tel, a.ogretmen_ad
        FROM Guzergahlar g
        LEFT JOIN Araclar a ON g.id = a.guzergah_id
        WHERE g.id = ?
    """, (guzergah_id,))
    g = cursor.fetchone()
    cursor.execute("""
        SELECT okul_no, ad_soyad, sinif FROM Ogrenciler
        WHERE guzergah_id = ? ORDER BY sinif, ad_soyad
    """, (guzergah_id,))
    ogrenciler = [dict(r) for r in cursor.fetchall()]
    conn.close()

    al = lambda key: (g[key] or "") if g else ""
    return {
        "guzergah": al("guzergah_adi"), "plaka": al("plaka"), "sofor": al("sofor_ad"),
        "tel": al("sofor_tel"), "ogretmen": al("ogretmen_ad"),
        "ay": ay, "yil": yil, "ogrenciler": ogrenciler, "okul_adi": okul_adi
    }

def a4_yatay_printer(printer):
    printer.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Landscape, QMarginsF(0, 0, 0, 0)))
    printer.setFullPage(True)

# --- AÇIK RIZA ÇİZİCİ ---
class RizaCizici:
    def __init__(self, ogrenci):
        self.o = ogrenci
        self.k = 1.0
        self.PAGE_W, self.PAGE_H = 210.0, 297.0
        self.MARGIN = 20.0

    def r(self, x, y, w, h):
        k = self.k
        return QRectF((self.MARGIN + x) * k, (self.MARGIN + y) * k, w * k, h * k)

    def metin(self, p, x, y, w, h, s, boyut, bold=False, hizala=Qt.AlignLeft | Qt.AlignTop):
        s = "" if s is None else str(s)
        f = QFont("Times New Roman")
        f.setPointSizeF(boyut)
        f.setBold(bold)
        p.setFont(f)
        p.drawText(self.r(x, y, w, h), hizala | Qt.TextWordWrap, s)

    def ciz(self, p):
        self.k = p.device().logicalDpiX() / 25.4
        self.metin(p, 0, 0, 170, 10, "ÖĞRENCİ SERVİSİ PLANLAMA, TAKİP, KONTROL, BİLGİLENDİRME VE YÖNETİM SİSTEMİ AÇIK RIZA ONAYI", 12, bold=True, hizala=Qt.AlignHCenter)
        p1 = "6698 sayılı Kişisel Verilerin Korunması Kanunu uyarınca; Millî Eğitim Bakanlığı Öğrenci Servisi Planlama, Takip, Kontrol, Bilgilendirme ve Yönetim Sistemi Yönergesi hakkında tarafıma gerekli açıklamalar yapılmış, konu hakkında ayrıntılı olarak bilgilendirilmiş bulunmaktayım."
        self.metin(p, 0, 20, 170, 20, p1, 11, hizala=Qt.AlignJustify)
        self.metin(p, 0, 45, 170, 10, "Bu doğrultuda;", 11, bold=True)
        p2_1 = f"Veli/vasisi bulunduğum, okulunuz {self.o.get('sinif') or '............'} sınıfında öğrenim gören,"
        p2_2 = f"{self.o.get('tc_kimlik') or '....................'} T.C. Kimlik Numaralı, {self.o.get('ad_soyad') or '................................................'} isimli öğrencimin; Millî Eğitim Bakanlığı tarafından yürürlüğe konulan “Öğrenci Servisi Planlama, Takip, Kontrol, Bilgilendirme ve Yönetim Sistemi Yönergesi” kapsamında yürütülecek tüm hizmetler çerçevesinde, servis sürecine ilişkin biniş–iniş, zaman, güzergâh, konum ve yoklama bilgilerinin, bilgilendirme, bildirim, duyuru ve destek süreçleri ile güvenlik, acil durum ve denetim amaçlı veri paylaşımlarının; tarafıma mobil uygulama, kısa mesaj, sesli arama veya elektronik iletişim kanalları üzerinden yapılmasına; bu kapsamda öğrencime ve tarafıma ait kişisel verilerin işlenmesine ve yetkili kişi, kurum ve hizmet sağlayıcılarla paylaşılmasına özgür irademle açık rıza verdiğimi kabul ve beyan ederim."
        self.metin(p, 0, 55, 170, 15, p2_1, 11, hizala=Qt.AlignJustify)
        self.metin(p, 0, 65, 170, 60, p2_2, 11, hizala=Qt.AlignJustify)
        imza_y = 160
        self.metin(p, 110, imza_y, 60, 8, "….../….../ 20…...", 11)
        self.metin(p, 110, imza_y + 15, 60, 8, "Veli/Vasi:", 11)
        self.metin(p, 110, imza_y + 25, 60, 8, "Adı Soyadı: ..............................................", 11)
        self.metin(p, 110, imza_y + 35, 60, 8, "T.C. Kimlik No: ......................................", 11)
        self.metin(p, 110, imza_y + 45, 60, 8, "Veli Telefon No: .................................", 11)
        self.metin(p, 110, imza_y + 60, 60, 8, "İmza: ......................................................", 11)

class DocumentsPage(QWidget):
    def __init__(self):
        super().__init__()
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 20)
        
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #CBD5E0; background: white; border-radius: 4px; }
            QTabBar::tab { background: #EDF2F7; padding: 10px 20px; border: 1px solid #CBD5E0; border-bottom: none; border-top-left-radius: 4px; border-top-right-radius: 4px; margin-right: 2px; font-weight: bold; color: #4A5568; }
            QTabBar::tab:selected { background: white; color: #12385A; border-bottom: 2px solid transparent; }
        """)
        
        self.tab_riza = QWidget()
        self._tab_riza_olustur()
        self.tabs.addTab(self.tab_riza, "Açık Rıza Onayları")
        
        self.tab_yoklama = QWidget()
        self._tab_yoklama_olustur()
        self.tabs.addTab(self.tab_yoklama, "Toplu Yoklama Çizelgeleri")
        
        self.tab_imza = QWidget()
        self._tab_imza_olustur()
        self.tabs.addTab(self.tab_imza, "Toplu Şoför İmza Föyleri")
        
        main_layout.addWidget(self.tabs)

    def _tab_riza_olustur(self):
        lay = QVBoxLayout(self.tab_riza)
        lay.setContentsMargins(16, 16, 16, 16)
        info = QLabel("Aşağıdaki listeden belge oluşturmak istediğiniz öğrencileri işaretleyin. İmza alanı boş bırakılacaktır.")
        info.setStyleSheet("color: #4A5568; font-size: 13px;")
        lay.addWidget(info)
        btn_lay = QHBoxLayout()
        self.btn_riza_sec = QPushButton("Tümünü Seç")
        self.btn_riza_sec.setStyleSheet(BTN_GRAY)
        self.btn_riza_sec.clicked.connect(lambda: self._tumunu_sec(self.tablo_riza))
        self.btn_riza_pdf = QPushButton("💾 Seçilenleri PDF Yap")
        self.btn_riza_pdf.setStyleSheet(BTN_PRIMARY)
        self.btn_riza_pdf.clicked.connect(self.riza_pdf)
        btn_lay.addWidget(self.btn_riza_sec)
        btn_lay.addStretch()
        btn_lay.addWidget(self.btn_riza_pdf)
        lay.addLayout(btn_lay)
        self.tablo_riza = QTableWidget(0, 4)
        self.tablo_riza.setHorizontalHeaderLabels(["Seç", "Sınıfı", "Adı Soyadı", "Güzergah"])
        self._tablo_ayarla(self.tablo_riza)
        lay.addWidget(self.tablo_riza)

    def _riza_listesi_yukle(self):
        self.tablo_riza.setRowCount(0)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT o.id, o.sinif, o.ad_soyad, g.guzergah_adi FROM Ogrenciler o LEFT JOIN Guzergahlar g ON o.guzergah_id = g.id ORDER BY o.sinif, o.ad_soyad")
        for r, row in enumerate(cursor.fetchall()):
            self.tablo_riza.insertRow(r)
            chk = QTableWidgetItem()
            chk.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            chk.setCheckState(Qt.Unchecked)
            chk.setData(Qt.UserRole, row['id'])
            self.tablo_riza.setItem(r, 0, chk)
            self.tablo_riza.setItem(r, 1, QTableWidgetItem(str(row['sinif'] or "")))
            self.tablo_riza.setItem(r, 2, QTableWidgetItem(str(row['ad_soyad'] or "")))
            self.tablo_riza.setItem(r, 3, QTableWidgetItem(str(row['guzergah_adi'] or "")))
        conn.close()
        self._sutunlari_sigdir(self.tablo_riza)

    def _secili_ogrenciler(self):
        ids = []
        for r in range(self.tablo_riza.rowCount()):
            if self.tablo_riza.item(r, 0).checkState() == Qt.Checked:
                ids.append(self.tablo_riza.item(r, 0).data(Qt.UserRole))
        if not ids:
            QMessageBox.warning(self, "Uyarı", "Lütfen en az bir öğrenci seçin.")
            return []
        conn = get_connection()
        cursor = conn.cursor()
        placeholders = ",".join("?" * len(ids))
        cursor.execute(f"SELECT ad_soyad, sinif, tc_kimlik, veli_ad, veli_tel FROM Ogrenciler WHERE id IN ({placeholders})", ids)
        sonuc = [dict(r) for r in cursor.fetchall()]
        conn.close()
        return sonuc

    def riza_pdf(self):
        ogrenciler = self._secili_ogrenciler()
        if not ogrenciler: return
        yol, _ = QFileDialog.getSaveFileName(self, "Kaydet", "Açık_Rıza_Onayları.pdf", "PDF (*.pdf)")
        if not yol: return
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(yol)
        printer.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Portrait, QMarginsF(0, 0, 0, 0)))
        printer.setFullPage(True)
        p = QPainter(printer)
        p.setRenderHint(QPainter.Antialiasing)
        ilk = True
        for ogr in ogrenciler:
            if not ilk: printer.newPage()
            cizici = RizaCizici(ogr)
            cizici.k = p.device().logicalDpiX() / 25.4
            cizici.ciz(p)
            ilk = False
        p.end()
        QMessageBox.information(self, "Başarılı", "Belgeler kaydedildi.")

    def _tab_yoklama_olustur(self):
        lay = QVBoxLayout(self.tab_yoklama)
        lay.setContentsMargins(16, 16, 16, 16)
        top_lay = QHBoxLayout()
        top_lay.addWidget(QLabel("Ay:"))
        self.combo_ay_yok = QComboBox()
        self.combo_ay_yok.addItems(AYLAR)
        self.combo_ay_yok.setCurrentIndex(QDate.currentDate().month() - 1)
        top_lay.addWidget(self.combo_ay_yok)
        top_lay.addWidget(QLabel("Yıl:"))
        self.spin_yil_yok = QSpinBox()
        self.spin_yil_yok.setRange(2020, 2050)
        self.spin_yil_yok.setValue(QDate.currentDate().year())
        top_lay.addWidget(self.spin_yil_yok)
        top_lay.addStretch()
        lay.addLayout(top_lay)
        btn_lay = QHBoxLayout()
        self.btn_yok_sec = QPushButton("Tümünü Seç")
        self.btn_yok_sec.setStyleSheet(BTN_GRAY)
        self.btn_yok_sec.clicked.connect(lambda: self._tumunu_sec(self.tablo_yok))
        self.btn_yok_pdf = QPushButton("💾 Seçilenleri PDF Yap")
        self.btn_yok_pdf.setStyleSheet(BTN_PRIMARY)
        self.btn_yok_pdf.clicked.connect(self.yoklama_pdf)
        btn_lay.addWidget(self.btn_yok_sec)
        btn_lay.addStretch()
        btn_lay.addWidget(self.btn_yok_pdf)
        lay.addLayout(btn_lay)
        self.tablo_yok = QTableWidget(0, 3)
        self.tablo_yok.setHorizontalHeaderLabels(["Seç", "Öğrenci Sayısı", "Güzergah"])
        self._tablo_ayarla(self.tablo_yok)
        lay.addWidget(self.tablo_yok)

    def _yoklama_listesi_yukle(self):
        self.tablo_yok.setRowCount(0)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT g.id, g.guzergah_adi, COUNT(o.id) as sayi FROM Guzergahlar g LEFT JOIN Ogrenciler o ON g.id = o.guzergah_id GROUP BY g.id ORDER BY g.guzergah_adi")
        for r, row in enumerate(cursor.fetchall()):
            self.tablo_yok.insertRow(r)
            chk = QTableWidgetItem()
            chk.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            chk.setCheckState(Qt.Unchecked)
            chk.setData(Qt.UserRole, row['id'])
            self.tablo_yok.setItem(r, 0, chk)
            sayi = QTableWidgetItem(str(row['sayi']))
            sayi.setTextAlignment(Qt.AlignCenter)
            self.tablo_yok.setItem(r, 1, sayi)
            self.tablo_yok.setItem(r, 2, QTableWidgetItem(str(row['guzergah_adi'] or "")))
        conn.close()
        self._sutunlari_sigdir(self.tablo_yok)

    def yoklama_pdf(self):
        ids = [self.tablo_yok.item(r, 0).data(Qt.UserRole) for r in range(self.tablo_yok.rowCount()) if self.tablo_yok.item(r, 0).checkState() == Qt.Checked]
        if not ids:
            QMessageBox.warning(self, "Uyarı", "Lütfen en az bir güzergah seçin.")
            return
        ay = self.combo_ay_yok.currentIndex() + 1
        yil = self.spin_yil_yok.value()
        yol, _ = QFileDialog.getSaveFileName(self, "Kaydet", "Yoklama_Cizelgeleri.pdf", "PDF (*.pdf)")
        if not yol: return
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(yol)
        a4_yatay_printer(printer)
        p = QPainter(printer)
        p.setRenderHint(QPainter.Antialiasing)
        dlg = QProgressDialog("Oluşturuluyor...", None, 0, len(ids), self)
        dlg.setWindowModality(Qt.WindowModal)
        dlg.setMinimumDuration(300)
        ilk = True
        for i, gid in enumerate(ids):
            cizici = YoklamaCizici(yoklama_veri_getir(gid, ay, yil))
            for sayfa in range(len(cizici.sayfalar)):
                if not ilk: printer.newPage()
                cizici.k = p.device().logicalDpiX() / 25.4
                cizici.ciz(p, sayfa)
                ilk = False
            dlg.setValue(i+1)
            QApplication.processEvents()
        p.end()
        dlg.close()
        QMessageBox.information(self, "Başarılı", "Çizelgeler kaydedildi.")

    def _tab_imza_olustur(self):
        lay = QVBoxLayout(self.tab_imza)
        lay.setContentsMargins(16, 16, 16, 16)
        top_lay = QHBoxLayout()
        top_lay.addWidget(QLabel("Ay:"))
        self.combo_ay_imza = QComboBox()
        self.combo_ay_imza.addItems(AYLAR)
        self.combo_ay_imza.setCurrentIndex(QDate.currentDate().month() - 1)
        top_lay.addWidget(self.combo_ay_imza)
        top_lay.addWidget(QLabel("Yıl:"))
        self.spin_yil_imza = QSpinBox()
        self.spin_yil_imza.setRange(2020, 2050)
        self.spin_yil_imza.setValue(QDate.currentDate().year())
        top_lay.addWidget(self.spin_yil_imza)
        top_lay.addStretch()
        lay.addLayout(top_lay)
        btn_lay = QHBoxLayout()
        self.btn_imza_sec = QPushButton("Tümünü Seç")
        self.btn_imza_sec.setStyleSheet(BTN_GRAY)
        self.btn_imza_sec.clicked.connect(lambda: self._tumunu_sec(self.tablo_imza))
        self.btn_imza_pdf = QPushButton("💾 Seçilenleri PDF Yap")
        self.btn_imza_pdf.setStyleSheet(BTN_PRIMARY)
        self.btn_imza_pdf.clicked.connect(self.imza_pdf)
        btn_lay.addWidget(self.btn_imza_sec)
        btn_lay.addStretch()
        btn_lay.addWidget(self.btn_imza_pdf)
        lay.addLayout(btn_lay)
        self.tablo_imza = QTableWidget(0, 3)
        self.tablo_imza.setHorizontalHeaderLabels(["Seç", "Şoför", "Güzergah"])
        self._tablo_ayarla(self.tablo_imza)
        lay.addWidget(self.tablo_imza)

    def _imza_listesi_yukle(self):
        self.tablo_imza.setRowCount(0)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT g.id, g.guzergah_adi, MAX(a.sofor_ad) as sofor FROM Guzergahlar g LEFT JOIN Araclar a ON g.id = a.guzergah_id GROUP BY g.id ORDER BY g.guzergah_adi")
        for r, row in enumerate(cursor.fetchall()):
            self.tablo_imza.insertRow(r)
            chk = QTableWidgetItem()
            chk.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            chk.setCheckState(Qt.Unchecked)
            chk.setData(Qt.UserRole, row['id'])
            self.tablo_imza.setItem(r, 0, chk)
            self.tablo_imza.setItem(r, 1, QTableWidgetItem(str(row['sofor'] or "")))
            self.tablo_imza.setItem(r, 2, QTableWidgetItem(str(row['guzergah_adi'] or "")))
        conn.close()
        self._sutunlari_sigdir(self.tablo_imza)

    def imza_pdf(self):
        ids = [self.tablo_imza.item(r, 0).data(Qt.UserRole) for r in range(self.tablo_imza.rowCount()) if self.tablo_imza.item(r, 0).checkState() == Qt.Checked]
        if not ids:
            QMessageBox.warning(self, "Uyarı", "Lütfen en az bir güzergah seçin.")
            return
        ay = self.combo_ay_imza.currentIndex() + 1
        yil = self.spin_yil_imza.value()
        yol, _ = QFileDialog.getSaveFileName(self, "Kaydet", "Imza_Foyleri.pdf", "PDF (*.pdf)")
        if not yol: return
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(yol)
        a4_dikey_printer(printer)
        p = QPainter(printer)
        p.setRenderHint(QPainter.Antialiasing)
        dlg = QProgressDialog("Oluşturuluyor...", None, 0, len(ids), self)
        dlg.setWindowModality(Qt.WindowModal)
        dlg.setMinimumDuration(300)
        ilk = True
        for i, gid in enumerate(ids):
            if not ilk: printer.newPage()
            cizici = ImzaCizici(imza_veri_getir(gid, ay, yil))
            cizici.k = p.device().logicalDpiX() / 25.4
            cizici.ciz(p)
            ilk = False
            dlg.setValue(i+1)
            QApplication.processEvents()
        p.end()
        dlg.close()
        QMessageBox.information(self, "Başarılı", "Föyler kaydedildi.")

    def showEvent(self, event):
        super().showEvent(event)
        self._riza_listesi_yukle()
        self._yoklama_listesi_yukle()
        self._imza_listesi_yukle()

    def _tablo_ayarla(self, table):
        """Tüm sütunlar içeriğe göre daralır, boşluğu yalnızca son sütun doldurur."""
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setAlternatingRowColors(True)
        table.setWordWrap(False)
        hh = table.horizontalHeader()
        hh.setSectionResizeMode(QHeaderView.ResizeToContents)
        hh.setStretchLastSection(True)
        hh.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        table.verticalHeader().setDefaultSectionSize(28)
        table.setStyleSheet("QTableWidget { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; } QHeaderView::section { background-color: #F8FAFC; padding: 8px; border: none; border-bottom: 1px solid #E2E8F0; font-weight: bold; color: #475569; }")

    def _sutunlari_sigdir(self, table):
        """Son sütun hariç her sütunu en uzun metne göre genişletir (Windows'ta ResizeToContents
        QSS fontunu yanlış ölçüp metni '...' ile kesebiliyor). Son sütun kalan alanı doldurur."""
        fm = table.fontMetrics()
        hf = QFont(table.horizontalHeader().font())
        hf.setBold(True)
        hfm = QFontMetrics(hf)
        hh = table.horizontalHeader()
        son = table.columnCount() - 1
        for c in range(son):
            baslik = table.horizontalHeaderItem(c)
            w = hfm.horizontalAdvance(baslik.text() if baslik else "") + 28
            for r in range(table.rowCount()):
                it = table.item(r, c)
                if it and it.text():
                    w = max(w, fm.horizontalAdvance(it.text()) + 28)
            if c == 0:
                w = max(w, 56)   # onay kutusu
            hh.setSectionResizeMode(c, QHeaderView.Interactive)
            table.setColumnWidth(c, w)
        hh.setSectionResizeMode(son, QHeaderView.Stretch)

    def _tumunu_sec(self, table):
        hepsi_secili = all(table.item(r, 0).checkState() == Qt.Checked for r in range(table.rowCount()))
        durum = Qt.Unchecked if hepsi_secili else Qt.Checked
        for r in range(table.rowCount()):
            table.item(r, 0).setCheckState(durum)