# app/pages/attendance.py
# Çizelge QTextDocument/HTML yerine QPainter ile milimetre hassasiyetinde çiziliyor.
# Aynı çizim fonksiyonu önizleme, PDF ve yazıcı için kullanılıyor -> üçü birebir aynı.

import calendar
import os
import re
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QComboBox, QSpinBox,
    QLabel, QMessageBox, QFileDialog, QScrollArea, QSplitter, QTableWidget,
    QTableWidgetItem, QHeaderView, QCheckBox, QAbstractItemView, QProgressDialog,
    QApplication
)
from PySide6.QtGui import (
    QPainter, QPageLayout, QPageSize, QFont, QFontMetricsF, QColor, QPen, QImage, QPixmap
)
from PySide6.QtPrintSupport import QPrinter, QPrintDialog
from PySide6.QtCore import Qt, QMarginsF, QRectF, QDate
from app.theme import COLORS, BTN_PRIMARY, BTN_ACCENT
from app.database import get_connection

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
         "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
AY_KISA = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]

# --- Sayfa ölçüleri (mm) ---
PAGE_W, PAGE_H = 297.0, 210.0          # A4 yatay
MARGIN = 10.0
ALAN_W = PAGE_W - 2 * MARGIN           # 277 mm
ALAN_H = PAGE_H - 2 * MARGIN           # 190 mm

TABLO_Y = 16.0                         # tablonun başladığı yer
BASLIK_H = 24.0                        # dikey tarih başlık satırı
SATIR_H = 6.0
ALT_BLOK_H = 48.0                      # araç bilgileri + not
SATIR_KAPASITE = int((ALAN_H - TABLO_Y - BASLIK_H - ALT_BLOK_H) / SATIR_H)   # sayfa başı satır
MIN_SATIR = 9                          # Excel şablonundaki gibi en az 9 satır
BOS_EK_SATIR = 3                       # yeni gelen öğrenciler için boş satır

# (başlık, genişlik mm, dikey mi)
SABIT_SUTUNLAR = [("SIRA NO", 8.0, True), ("SINIF", 38.0, False),
                  ("OKUL NO", 10.0, True), ("ADI - SOYADI", 46.0, False)]

HAFTASONU = QColor("#C6EFCE")
YAZI = "Arial"
TARIH_YAZI = "Times New Roman"


def tr_upper(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


def egitim_yili(yil, ay):
    return f"{yil}-{yil + 1}" if ay >= 9 else f"{yil - 1}-{yil}"


class CizelgeCizici:
    """Veriyi alır, istenen sayfayı verilen QPainter'a mm ölçüsünde çizer."""

    def __init__(self, veri):
        self.v = veri
        n = len(veri["ogrenciler"])
        toplam = max(n + BOS_EK_SATIR, MIN_SATIR)
        satirlar = list(veri["ogrenciler"]) + [None] * (toplam - n)
        self.sayfalar = [satirlar[i:i + SATIR_KAPASITE] for i in range(0, toplam, SATIR_KAPASITE)]
        self.k = 1.0

    # mm -> cihaz pikseli
    def r(self, x, y, w, h):
        k = self.k
        return QRectF((MARGIN + x) * k, (MARGIN + y) * k, w * k, h * k)

    def font(self, boyut, bold=False, underline=False, aile=YAZI):
        f = QFont(aile)
        f.setPointSizeF(boyut)
        f.setBold(bold)
        f.setUnderline(underline)
        return f

    def metin(self, p, x, y, w, h, s, boyut, bold=False, hizala=Qt.AlignHCenter,
              underline=False, sigdir=False, pay=0.8):
        s = "" if s is None else str(s)
        f = self.font(boyut, bold, underline)
        rect = self.r(x + pay, y, max(w - 2 * pay, 0.1), h)
        if sigdir:  # sığmazsa yazıyı küçült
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

        # --- Üst başlık ---
        self.metin(p, 0, 0, ALAN_W, 7,
                   f"{v['guzergah']} {okul_adi}'NA TAŞINAN ÖĞRENCİ LİSTESİ",
                   12, bold=True, underline=True, sigdir=True)
        self.metin(p, 0, 7, 40, 8, "AİT OLDUĞU AY", 11, bold=True, hizala=Qt.AlignLeft)
        self.metin(p, 40, 7, 62, 8, f"{tr_upper(AYLAR[ay - 1])} {yil}", 13, bold=True, hizala=Qt.AlignLeft)
        self.metin(p, 102, 7, 175, 8, f"{egitim_yili(yil, ay)} EĞİTİM ÖĞRETİM YILI",
                   13, bold=True, hizala=Qt.AlignLeft)

        satirlar = self.sayfalar[sayfa_no]
        y0 = TABLO_Y
        tablo_h = BASLIK_H + SATIR_H * len(satirlar)

        # Hafta sonu sütunlarını boya (başlık dahil)
        x_gun0 = sum(s[1] for s in SABIT_SUTUNLAR)
        for i, hs in enumerate(haftasonu):
            if hs:
                p.fillRect(self.r(x_gun0 + i * gun_w, y0, gun_w, tablo_h), HAFTASONU)

        # --- Tablo başlığı ---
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
            self.dikey_metin(p, gx, y0, gun_w, BASLIK_H, f"{g:02d} {AY_KISA[ay - 1]} {gun_adi}",
                             7, aile=TARIH_YAZI, hizala=Qt.AlignLeft)

        # --- Öğrenci satırları ---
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
                self.metin(p, x, y, w, SATIR_H, deger, 8 if kol != 1 else 7,
                           hizala=Qt.AlignLeft if sola else Qt.AlignHCenter, sigdir=sola)
                x += w
            for g in range(gun_sayisi):
                p.drawRect(self.r(x_gun0 + g * gun_w, y, gun_w, SATIR_H))

        # --- Alt bilgi (sadece son sayfada) ---
        if sayfa_no == len(self.sayfalar) - 1:
            ay_y = y0 + tablo_h + 6
            lx, vx = 60.0, 95.0
            self.metin(p, lx, ay_y, 60, 6, "ARACA AİT BİLGİLER", 10, underline=True,
                       hizala=Qt.AlignLeft, pay=0)
            self.metin(p, lx, ay_y + 8, 35, 6, "Şoförün Adı:", 10, hizala=Qt.AlignLeft, pay=0)
            self.metin(p, vx, ay_y + 8, 60, 6, v["sofor"], 10, hizala=Qt.AlignLeft, pay=0)
            self.metin(p, 160, ay_y + 8, 20, 6, "CEP TEL:", 10, hizala=Qt.AlignLeft, pay=0)
            self.metin(p, 180, ay_y + 8, 60, 6, v["tel"], 10, hizala=Qt.AlignLeft, pay=0)
            self.metin(p, lx, ay_y + 14, 35, 6, "Plaka Numarası:", 10, hizala=Qt.AlignLeft, pay=0)
            self.metin(p, vx, ay_y + 14, 60, 6, v["plaka"], 10, hizala=Qt.AlignLeft, pay=0)
            self.metin(p, lx, ay_y + 20, 35, 6, "Görevli Öğretmenler:", 10, hizala=Qt.AlignLeft, pay=0)
            self.metin(p, vx, ay_y + 20, 120, 6, v["ogretmen"], 10, hizala=Qt.AlignLeft, pay=0)

            self.metin(p, 0, ALAN_H - 12, ALAN_W, 5,
                       "NOT: ŞOFÖR İSİMLERİ VE ARAÇ PLAKALARI DEĞİŞİKLİK GÖSTEREBİLİR. "
                       "TELEFON NUMARALARI İLE BİRLİKTE GÜNCELLEMENİZ RİCA OLUNUR.",
                       9, hizala=Qt.AlignLeft, sigdir=True, pay=0)
            self.metin(p, 0, ALAN_H - 7, ALAN_W, 5,
                       "YENİ GELEN ÖĞRENCİ VARSA EKLEYİNİZ. MERKEZDEN GELEN ÖĞRENCİLERİN "
                       "YANINA MERKEZ OLARAK YAZINIZ.",
                       9, hizala=Qt.AlignLeft, sigdir=True, pay=0)

        if len(self.sayfalar) > 1:
            self.metin(p, ALAN_W - 30, ALAN_H - 2, 30, 4,
                       f"Sayfa {sayfa_no + 1}/{len(self.sayfalar)}", 8, hizala=Qt.AlignRight, pay=0)

    def yazdir(self, printer):
        p = QPainter(printer)
        p.setRenderHint(QPainter.Antialiasing)
        for i in range(len(self.sayfalar)):
            if i:
                printer.newPage()
            self.ciz(p, i)
        p.end()

    def resim(self, sayfa_no, dpi=96):
        k = dpi / 25.4
        img = QImage(int(PAGE_W * k), int(PAGE_H * k), QImage.Format_RGB32)
        img.setDotsPerMeterX(int(dpi / 0.0254))
        img.setDotsPerMeterY(int(dpi / 0.0254))
        img.fill(Qt.white)
        p = QPainter(img)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)
        self.ciz(p, sayfa_no)
        p.end()
        return img


def a4_yatay_printer(printer):
    printer.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Landscape,
                                      QMarginsF(0, 0, 0, 0)))
    printer.setFullPage(True)   # kenar boşluklarını biz çiziyoruz (MARGIN)


def coklu_yazdir(printer, ciziciler, ilerleme=None):
    """Birden fazla güzergahı tek printer'a (tek PDF / tek yazdırma işi) arka arkaya basar."""
    p = QPainter(printer)
    p.setRenderHint(QPainter.Antialiasing)
    ilk = True
    for n, c in enumerate(ciziciler):
        for i in range(len(c.sayfalar)):
            if not ilk:
                printer.newPage()
            c.ciz(p, i)
            ilk = False
        if ilerleme:
            ilerleme(n + 1)
    p.end()


def guvenli_dosya_adi(s):
    return re.sub(r'[\\/:*?"<>|]+', "_", s).strip(" .") or "guzergah"


def veri_getir(guzergah_id, ay, yil):
    conn = get_connection()
    cursor = conn.cursor()
    
    # Okul adını çek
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


class OnizlemeAlani(QScrollArea):
    """Sayfa resimlerini alanın genişliğine sığdırarak gösterir."""

    def __init__(self):
        super().__init__()
        self.setWidgetResizable(True)
        self.setStyleSheet("QScrollArea { background-color: #E2E8F0; border: 1px solid #CBD5E0; border-radius: 8px; }")
        self.host = QWidget()
        self.lay = QVBoxLayout(self.host)
        self.lay.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
        self.lay.setSpacing(12)
        self.setWidget(self.host)
        self.resimler = []

    def temizle(self):
        self.resimler = []
        while self.lay.count():
            w = self.lay.takeAt(0).widget()
            if w:
                w.deleteLater()

    def mesaj(self, metin):
        self.temizle()
        lbl = QLabel(metin)
        lbl.setStyleSheet("color: gray; font-size: 13pt; padding: 40px;")
        self.lay.addWidget(lbl)

    def goster(self, resimler):
        self.temizle()
        self.resimler = resimler
        for _ in resimler:
            lbl = QLabel()
            lbl.setStyleSheet("background: white; border: 1px solid #A0AEC0;")
            self.lay.addWidget(lbl)
        self._olcekle()

    def _olcekle(self):
        gen = max(self.viewport().width() - 30, 200)
        for i, img in enumerate(self.resimler):
            item = self.lay.itemAt(i)
            if item and item.widget():
                item.widget().setPixmap(QPixmap.fromImage(img).scaledToWidth(gen, Qt.SmoothTransformation))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._olcekle()


class AttendancePage(QWidget):
    def __init__(self):
        super().__init__()
        self.onizleme_id = None

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(16)

        # --- Üst bar: Ay / Yıl / butonlar ---
        top_layout = QHBoxLayout()
        stil = "padding: 6px; border: 1px solid #CBD5E0; border-radius: 4px;"

        top_layout.addWidget(QLabel("Ay:"))
        self.combo_ay = QComboBox()
        self.combo_ay.setStyleSheet(stil)
        self.combo_ay.addItems(AYLAR)
        self.combo_ay.setCurrentIndex(QDate.currentDate().month() - 1)
        self.combo_ay.currentIndexChanged.connect(self.onizleme_guncelle)
        top_layout.addWidget(self.combo_ay)

        top_layout.addWidget(QLabel("Yıl:"))
        self.spin_yil = QSpinBox()
        self.spin_yil.setRange(2020, 2050)
        self.spin_yil.setValue(QDate.currentDate().year())
        self.spin_yil.setStyleSheet(stil)
        self.spin_yil.valueChanged.connect(self.onizleme_guncelle)
        top_layout.addWidget(self.spin_yil)

        top_layout.addStretch()

        self.lbl_secili = QLabel("0 güzergah seçili")
        self.lbl_secili.setStyleSheet("color: #4A5568;")
        top_layout.addWidget(self.lbl_secili)

        self.btn_pdf = QPushButton("💾 Seçilenleri PDF Yap")
        self.btn_pdf.setStyleSheet(BTN_PRIMARY)
        self.btn_pdf.clicked.connect(self.save_as_pdf)
        top_layout.addWidget(self.btn_pdf)

        self.btn_yazdir = QPushButton("🖨️ Seçilenleri Yazdır")
        self.btn_yazdir.setStyleSheet(BTN_ACCENT)
        self.btn_yazdir.clicked.connect(self.print_document)
        top_layout.addWidget(self.btn_yazdir)

        main_layout.addLayout(top_layout)

        # --- Alt: sol liste | sağ önizleme ---
        splitter = QSplitter(Qt.Horizontal)

        sol = QWidget()
        sol_lay = QVBoxLayout(sol)
        sol_lay.setContentsMargins(0, 0, 0, 0)
        sol_lay.setSpacing(6)

        self.chk_tumu = QCheckBox("Tümünü seç")
        self.chk_tumu.setTristate(True)
        self.chk_tumu.clicked.connect(self.tumunu_sec)
        sol_lay.addWidget(self.chk_tumu)

        self.tablo = QTableWidget(0, 4)
        self.tablo.setHorizontalHeaderLabels(["", "Güzergah", "Plaka", "Öğr."])
        self.tablo.verticalHeader().setVisible(False)
        self.tablo.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tablo.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tablo.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tablo.setAlternatingRowColors(True)
        hh = self.tablo.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.tablo.itemChanged.connect(self.kutucuk_degisti)
        self.tablo.currentCellChanged.connect(lambda r, *_: self.satir_onizle(r))
        sol_lay.addWidget(self.tablo)

        self.onizleme = OnizlemeAlani()

        splitter.addWidget(sol)
        splitter.addWidget(self.onizleme)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)
        splitter.setSizes([320, 900])
        main_layout.addWidget(splitter, 1)

        self.load_routes()

    # ---------- Liste ----------
    def load_routes(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT g.id, g.guzergah_adi, MAX(a.plaka) AS plaka,
                   (SELECT COUNT(*) FROM Ogrenciler o WHERE o.guzergah_id = g.id) AS sayi
            FROM Guzergahlar g
            LEFT JOIN Araclar a ON g.id = a.guzergah_id
            GROUP BY g.id
            ORDER BY g.guzergah_adi
        """)
        satirlar = cursor.fetchall()
        conn.close()

        # Yenilemede işaretli kutuları ve önizlenen güzergahı koru
        onceki_secili = {gid for gid, _ in self.secili_idler()}
        onceki_id = self.onizleme_id

        self.tablo.blockSignals(True)
        self.tablo.setRowCount(len(satirlar))
        for r, row in enumerate(satirlar):
            chk = QTableWidgetItem()
            chk.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled | Qt.ItemIsSelectable)
            chk.setCheckState(Qt.Checked if row['id'] in onceki_secili else Qt.Unchecked)
            chk.setData(Qt.UserRole, row['id'])
            self.tablo.setItem(r, 0, chk)
            self.tablo.setItem(r, 1, QTableWidgetItem(row['guzergah_adi'] or ""))
            self.tablo.setItem(r, 2, QTableWidgetItem(row['plaka'] or ""))
            sayi = QTableWidgetItem(str(row['sayi']))
            sayi.setTextAlignment(Qt.AlignCenter)
            self.tablo.setItem(r, 3, sayi)
        hedef = next((r for r, row in enumerate(satirlar) if row['id'] == onceki_id), 0)
        if satirlar:
            self.tablo.selectRow(hedef)       # sinyaller kapalıyken: önizleme aşağıda bir kez çizilir
        self.tablo.blockSignals(False)

        self.secim_durumu_guncelle()
        if satirlar:
            self.onizleme_id = satirlar[hedef]['id']
            self.onizleme_guncelle()
        else:
            self.onizleme_id = None
            self.onizleme.mesaj("Sistemde kayıtlı güzergah yok.")

    def showEvent(self, event):
        # Başka sayfada güzergah/araç/öğrenci değişmiş ya da veritabanı sıfırlanmış olabilir
        super().showEvent(event)
        self.load_routes()

    def secili_idler(self):
        return [(self.tablo.item(r, 0).data(Qt.UserRole), self.tablo.item(r, 1).text())
                for r in range(self.tablo.rowCount())
                if self.tablo.item(r, 0).checkState() == Qt.Checked]

    def tumunu_sec(self):
        hepsi = len(self.secili_idler()) < self.tablo.rowCount()
        durum = Qt.Checked if hepsi else Qt.Unchecked
        self.tablo.blockSignals(True)
        for r in range(self.tablo.rowCount()):
            self.tablo.item(r, 0).setCheckState(durum)
        self.tablo.blockSignals(False)
        self.secim_durumu_guncelle()

    def kutucuk_degisti(self, item):
        if item.column() != 0:
            return
        self.secim_durumu_guncelle()
        if item.checkState() == Qt.Checked:     # son işaretleneni önizle
            self.tablo.selectRow(item.row())

    def secim_durumu_guncelle(self):
        n, toplam = len(self.secili_idler()), self.tablo.rowCount()
        self.lbl_secili.setText(f"{n} güzergah seçili")
        self.chk_tumu.blockSignals(True)
        if n == 0:
            self.chk_tumu.setCheckState(Qt.Unchecked)
        elif n == toplam:
            self.chk_tumu.setCheckState(Qt.Checked)
        else:
            self.chk_tumu.setCheckState(Qt.PartiallyChecked)
        self.chk_tumu.blockSignals(False)

    # ---------- Önizleme ----------
    def satir_onizle(self, row):
        if row < 0 or not self.tablo.item(row, 0):
            return
        self.onizleme_id = self.tablo.item(row, 0).data(Qt.UserRole)
        self.onizleme_guncelle()

    def onizleme_guncelle(self):
        if not self.onizleme_id:
            self.onizleme.mesaj("Önizleme için soldan bir güzergah seçin.")
            return
        c = self.cizici_olustur(self.onizleme_id)
        self.onizleme.goster([c.resim(i, dpi=150) for i in range(len(c.sayfalar))])

    def cizici_olustur(self, guzergah_id):
        return CizelgeCizici(veri_getir(guzergah_id, self.combo_ay.currentIndex() + 1,
                                        self.spin_yil.value()))

    # ---------- Çıktı ----------
    def _secilenleri_al(self):
        secilen = self.secili_idler()
        if not secilen:
            QMessageBox.warning(self, "Uyarı", "Lütfen listeden en az bir güzergah işaretleyin.")
        return secilen

    def _ilerleme(self, toplam, baslik):
        dlg = QProgressDialog(baslik, None, 0, toplam, self)
        dlg.setWindowModality(Qt.WindowModal)
        dlg.setMinimumDuration(300)
        def adim(n):
            dlg.setValue(n)
            QApplication.processEvents()
        return dlg, adim

    def save_as_pdf(self):
        secilen = self._secilenleri_al()
        if not secilen:
            return
        ay_yil = f"{self.combo_ay.currentText()}_{self.spin_yil.value()}"

        ayri = False
        if len(secilen) > 1:
            kutu = QMessageBox(self)
            kutu.setWindowTitle("PDF Oluştur")
            kutu.setText(f"{len(secilen)} güzergah seçildi. Nasıl kaydedilsin?")
            btn_tek = kutu.addButton("Tek PDF dosyası", QMessageBox.AcceptRole)
            btn_ayri = kutu.addButton("Her güzergah ayrı PDF", QMessageBox.AcceptRole)
            kutu.addButton("İptal", QMessageBox.RejectRole)
            kutu.exec()
            if kutu.clickedButton() not in (btn_tek, btn_ayri):
                return
            ayri = kutu.clickedButton() == btn_ayri

        try:
            if ayri:
                klasor = QFileDialog.getExistingDirectory(self, "PDF'lerin kaydedileceği klasör")
                if not klasor:
                    return
                dlg, adim = self._ilerleme(len(secilen), "PDF'ler oluşturuluyor...")
                for n, (gid, ad) in enumerate(secilen, 1):
                    yol = os.path.join(klasor, f"{guvenli_dosya_adi(ad)}_{ay_yil}.pdf")
                    self._pdf_yaz(yol, [self.cizici_olustur(gid)])
                    adim(n)
                dlg.close()
                QMessageBox.information(self, "Başarılı", f"{len(secilen)} PDF kaydedildi:\n{klasor}")
            else:
                varsayilan = (f"{guvenli_dosya_adi(secilen[0][1])}_{ay_yil}.pdf" if len(secilen) == 1
                              else f"Tasima_Cizelgeleri_{ay_yil}.pdf")
                yol, _ = QFileDialog.getSaveFileName(self, "PDF Olarak Kaydet", varsayilan, "PDF Dosyası (*.pdf)")
                if not yol:
                    return
                dlg, adim = self._ilerleme(len(secilen), "PDF oluşturuluyor...")
                self._pdf_yaz(yol, [self.cizici_olustur(gid) for gid, _ in secilen], adim)
                dlg.close()
                QMessageBox.information(self, "Başarılı", f"PDF başarıyla kaydedildi:\n{yol}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"PDF kaydedilirken hata oluştu:\n{e}")

    def _pdf_yaz(self, yol, ciziciler, adim=None):
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(yol)
        a4_yatay_printer(printer)
        coklu_yazdir(printer, ciziciler, adim)

    def print_document(self):
        secilen = self._secilenleri_al()
        if not secilen:
            return
        try:
            printer = QPrinter(QPrinter.HighResolution)
            a4_yatay_printer(printer)
            dialog = QPrintDialog(printer, self)
            dialog.setWindowTitle(f"Çizelgeleri Yazdır ({len(secilen)} güzergah)")
            if dialog.exec() == QPrintDialog.Accepted:
                coklu_yazdir(printer, [self.cizici_olustur(gid) for gid, _ in secilen])
        except Exception as e:
            QMessageBox.critical(self, "Yazdırma Hatası", f"Yazdırma işlemi başlatılamadı:\n{e}")