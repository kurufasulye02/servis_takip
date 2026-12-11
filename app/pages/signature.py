# app/pages/signature.py

import calendar
import datetime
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
from app.widgets.donem_secici import AyYilSecici, TarihAraligi

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
         "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]

# ---------------------------------------------------------------------------
# Ölçüler doğrudan "şoför_imza_föyü.xlsx" dosyasından alındı.
# Sütun genişliği Excel karakter birimi, satır yüksekliği punto (pt).
# Hepsi tek bir ölçek katsayısıyla A4'e sığdırılıyor -> oranlar Excel ile birebir.
# ---------------------------------------------------------------------------
PAGE_W, PAGE_H = 210.0, 297.0
MARGIN = 10.0
ALAN_W = PAGE_W - 2 * MARGIN
ALAN_H = PAGE_H - 2 * MARGIN

SUTUN_KARAKTER = {"C": 4.125, "D": 8.375, "E": 6.125, "F": 8.375, "G": 9.0, "H": 6.125,
                  "I": 8.375, "J": 9.0, "K": 10.75, "L": 13.0, "M": 17.75}
SUTUNLAR = list(SUTUN_KARAKTER)
VARSAYILAN_SATIR_PT = 15.75
SATIR_PT = {1: 30.75, 7: 25.5, 39: 22.9, 40: 22.9}
GUN_SATIR_PT = 17.25          # 8..38 arası gün satırları
ILK_GUN_SATIRI = 8
SON_SATIR = 50

DOLGU_SEFTALI = QColor("#FDE9D9")   # plaka / şoför / tel hücreleri
DOLGU_SARI = QColor("#FFFF00")      # güzergah
DOLGU_HAFTASONU = QColor("#FF99CC") # cumartesi-pazar satırları

TIMES = "Times New Roman"
NARROW = "Arial Narrow"
CALIBRI = "Calibri"


def tr_upper(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


def guvenli_dosya_adi(s):
    return re.sub(r'[\\/:*?"<>|]+', "_", s).strip(" .") or "guzergah"


def _satir_dict(row):
    return {k: row[k] for k in row.keys()} if row else {}


def veri_getir(guzergah_id, ay, yil, baslangic=None, bitis=None):
    """baslangic/bitis (datetime.date) verilmezse ayın tamamı kullanılır."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Ayarlar WHERE id=1")
    ayar = _satir_dict(cursor.fetchone())
    cursor.execute("""
        SELECT a.*, g.guzergah_adi
        FROM Guzergahlar g
        LEFT JOIN Araclar a ON g.id = a.guzergah_id
        WHERE g.id = ?
    """, (guzergah_id,))
    g = _satir_dict(cursor.fetchone())
    conn.close()

    al = lambda d, k, vars="": (d.get(k) or vars)
    return {
        "guzergah": al(g, "guzergah_adi"), "plaka": al(g, "plaka"), "sofor": al(g, "sofor_ad"),
        "tel": al(g, "sofor_tel"),
        "yuklenici": al(g, "yuklenici"),                       # sütun yoksa boş kalır
        "okul_adi": al(ayar, "okul_adi", "OKUL ADI"),
        "mudur_adi": al(ayar, "mudur", "................................"),   # Ana Sayfa > Müdür
        "mudur_unvan": al(ayar, "mudur_unvan", "Okul Müdürü"),
        "ay": ay, "yil": yil,
        "tarihler": tarih_listesi(ay, yil, baslangic, bitis),
        "aralik_mi": baslangic is not None,
    }


def tarih_listesi(ay, yil, baslangic=None, bitis=None):
    if baslangic is None or bitis is None:
        baslangic = datetime.date(yil, ay, 1)
        bitis = datetime.date(yil, ay, calendar.monthrange(yil, ay)[1])
    gun = (bitis - baslangic).days + 1
    return [baslangic + datetime.timedelta(days=i) for i in range(max(1, min(gun, 31)))]


class ImzaCizici:
    def __init__(self, veri):
        self.v = veri
        self.k = 1.0
        gun_sayisi = len(veri["tarihler"])
        # 31 günden az ise fazla gün satırları atlanır, alt kısım yukarı kayar
        self.son_gun_satiri = ILK_GUN_SATIRI + gun_sayisi - 1

        # Excel birimleri -> mm (ölçeklenmemiş)
        px = {c: w * 7 + 5 for c, w in SUTUN_KARAKTER.items()}          # Calibri 11 piksel
        gen_mm = {c: v * 25.4 / 96 for c, v in px.items()}
        satirlar = [r for r in range(1, SON_SATIR + 1)
                    if not (self.son_gun_satiri < r <= 38)]
        yuk_mm = {r: self._satir_pt(r) * 25.4 / 72 for r in satirlar}

        toplam_w = sum(gen_mm.values())
        toplam_h = sum(yuk_mm.values())
        self.olcek = min(ALAN_W / toplam_w, ALAN_H / toplam_h)

        x0 = (PAGE_W - toplam_w * self.olcek) / 2
        self.x = {}
        x = x0
        for c in SUTUNLAR:
            self.x[c] = (x, gen_mm[c] * self.olcek)
            x += gen_mm[c] * self.olcek
        self.y = {}
        y = MARGIN
        for r in satirlar:
            self.y[r] = (y, yuk_mm[r] * self.olcek)
            y += yuk_mm[r] * self.olcek

    @staticmethod
    def _satir_pt(r):
        if ILK_GUN_SATIRI <= r <= 38:
            return GUN_SATIR_PT
        return SATIR_PT.get(r, VARSAYILAN_SATIR_PT)

    # Excel aralığı -> cihaz dikdörtgeni, ör. hucre("C", 1, "F", 1)
    def hucre(self, c1, r1, c2=None, r2=None):
        c2, r2 = c2 or c1, r2 or r1
        ya, _ = self.y[r1]
        yb, hb = self.y[r2]
        xa, _ = self.x[c1]
        xb, wb = self.x[c2]
        k = self.k
        return QRectF(xa * k, ya * k, (xb + wb - xa) * k, (yb + hb - ya) * k)

    def yazi(self, p, rect, s, aile, boyut, bold=False, hizala=Qt.AlignHCenter, sar=False, pay=0.6):
        s = "" if s is None else str(s)
        f = QFont(aile)
        f.setPointSizeF(boyut * self.olcek)
        f.setBold(bold)
        p.setFont(f)
        rr = rect.adjusted(pay * self.k, 0, -pay * self.k, 0)
        bayrak = hizala | Qt.AlignVCenter
        if sar:
            p.drawText(rr, bayrak | Qt.TextWordWrap, s)
            return
        fm = QFontMetricsF(f, p.device())
        while fm.horizontalAdvance(s) > rr.width() and f.pointSizeF() > 4:   # sığmazsa küçült
            f.setPointSizeF(f.pointSizeF() - 0.25)
            p.setFont(f)
            fm = QFontMetricsF(f, p.device())
        p.drawText(rr, bayrak, s)

    def kenar(self, p, rect, sol=True, ust=True, sag=True, alt=True):
        if sol: p.drawLine(rect.topLeft(), rect.bottomLeft())
        if ust: p.drawLine(rect.topLeft(), rect.topRight())
        if sag: p.drawLine(rect.topRight(), rect.bottomRight())
        if alt: p.drawLine(rect.bottomLeft(), rect.bottomRight())

    def kutu(self, p, rect, dolgu=None, **kenarlar):
        if dolgu is not None:
            p.fillRect(rect, dolgu)
        self.kenar(p, rect, **kenarlar)

    def ciz(self, p):
        self.k = p.device().logicalDpiX() / 25.4
        v = self.v
        yil, ay = v["yil"], v["ay"]
        h = self.hucre

        kalem = QPen(Qt.black)
        kalem.setWidthF(0.2 * self.k)
        p.setPen(kalem)

        # --- Satır 1-5: üst bilgi bloğu ---
        etiketler = {1: "OKUL/KURUM ADI", 2: "ARACIN PLAKASI", 3: "ŞOFÖRÜN ADI SOYADI",
                     4: "YÜKLENİCİ", 5: "GÜZERGAH"}
        for r, et in etiketler.items():
            rc = h("C", r, "F", r)
            self.kutu(p, rc)
            self.yazi(p, rc, et, TIMES, 11, bold=True, hizala=Qt.AlignRight)

        rc = h("G", 1, "M", 1); self.kutu(p, rc)
        self.yazi(p, rc, v["okul_adi"], TIMES, 14, bold=True)

        rc = h("G", 2, "J", 2); self.kutu(p, rc, DOLGU_SEFTALI)
        self.yazi(p, rc, v["plaka"], TIMES, 11, bold=True)
        rc = h("K", 2); self.kutu(p, rc, sag=False)
        self.yazi(p, rc, "AY/YIL", TIMES, 11, bold=True, hizala=Qt.AlignLeft)
        rc = h("L", 2); self.kutu(p, rc)
        tarihler = v["tarihler"]
        ilk, son = tarihler[0], tarihler[-1]
        if v["aralik_mi"]:
            ay_metni = f"{ilk:%d.%m}–{son:%d.%m}"
            yil_metni = str(ilk.year) if ilk.year == son.year else f"{ilk.year}-{son.year}"
        else:
            ay_metni, yil_metni = AYLAR[ay - 1], str(yil)
        self.yazi(p, rc, ay_metni, NARROW, 10, bold=True)
        rc = h("M", 2); self.kutu(p, rc)
        self.yazi(p, rc, yil_metni, TIMES, 11, bold=True)

        rc = h("G", 3, "K", 3); self.kutu(p, rc, DOLGU_SEFTALI)
        self.yazi(p, rc, v["sofor"], TIMES, 12)
        rc = h("L", 3); self.kutu(p, rc)
        self.yazi(p, rc, "Şoför Tel No:", NARROW, 10, bold=True, hizala=Qt.AlignLeft)
        rc = h("M", 3); self.kutu(p, rc, DOLGU_SEFTALI)
        self.yazi(p, rc, v["tel"], TIMES, 11, bold=True, hizala=Qt.AlignRight)

        rc = h("G", 4, "M", 4); self.kutu(p, rc)
        self.yazi(p, rc, v["yuklenici"], TIMES, 11)

        rc = h("G", 5, "M", 5); self.kutu(p, rc, DOLGU_SARI)
        self.yazi(p, rc, v["guzergah"], TIMES, 11)

        # --- Satır 6: grup başlıkları ---
        self.kutu(p, h("C", 6, "D", 6))
        rc = h("E", 6, "G", 6); self.kutu(p, rc)
        self.yazi(p, rc, "GELİŞ BİLGİLERİ", TIMES, 11, bold=True)
        rc = h("H", 6, "L", 6); self.kutu(p, rc)
        self.yazi(p, rc, "DÖNÜŞ BİLGİLERİ", TIMES, 11, bold=True)
        self.kutu(p, h("M", 6), ust=False, alt=False)

        # --- Satır 7: sütun başlıkları ---
        rc = h("C", 7, "D", 7); self.kutu(p, rc)
        self.yazi(p, rc, "TARİH", TIMES, 10, bold=True)
        basliklar = {"E": "Öğrenci Sayısı", "F": "GELİŞ SAATİ", "G": "ŞOFÖR İMZA",
                     "H": "Öğrenci Sayısı", "I": "DÖNÜŞ SAATİ", "J": "ŞOFÖR İMZA",
                     "K": "NÖBETÇİ ÖĞRT.", "L": "NÖB. MÜDÜR YRD."}
        for c, t in basliklar.items():
            rc = h(c, 7); self.kutu(p, rc)
            self.yazi(p, rc, t, NARROW, 10, sar=True)
        rc = h("M", 7); self.kutu(p, rc)
        self.yazi(p, rc, "AÇIKLAMALAR", CALIBRI, 12)

        # --- Gün satırları ---
        ay_gecisi = ilk.month != son.month     # aralık iki aya yayılıyorsa gün.ay yaz
        for i, tarih in enumerate(tarihler):
            r = ILK_GUN_SATIRI + i
            hg = tarih.weekday()
            if hg >= 5:
                p.fillRect(h("C", r, "M", r), DOLGU_HAFTASONU)
            rc = h("C", r); self.kutu(p, rc, sag=False)
            self.yazi(p, rc, f"{tarih:%d.%m}" if ay_gecisi else f"{tarih:%d}", NARROW, 10, bold=True)
            rc = h("D", r); self.kutu(p, rc, sol=False)
            self.yazi(p, rc, GUNLER[hg], NARROW, 10, bold=True, hizala=Qt.AlignLeft)
            for c in SUTUNLAR[2:]:
                self.kutu(p, h(c, r))

        # --- Alt bölüm (Excel satır 39-50) ---
        R = lambda r: r   # kısa aylarda boş gün satırları atlandığı için alt kısım kendiliğinden yukarı kayar
        self.yazi(p, h("C", R(39), "J", R(39)), "YUKARIDA BİLGİLERİ YAZILI ARACIN", TIMES, 11)
        self.yazi(p, h("K", R(39)), "………", TIMES, 14, bold=True, hizala=Qt.AlignLeft)
        self.yazi(p, h("L", R(39)), "GÜNLÜK", TIMES, 11, hizala=Qt.AlignLeft)
        self.yazi(p, h("C", R(40), "L", R(40)), "HAKEDİŞİNİN YAPILMASI UYGUNDUR", TIMES, 11,
                  hizala=Qt.AlignLeft)
        self.yazi(p, h("C", R(41), "J", R(41)),
                  "YUKARIDA BİLGİLERİ YAZILI ARAÇ( ... )GÜN CEZA ALDIĞINDAN", CALIBRI, 12,
                  hizala=Qt.AlignLeft)
        self.yazi(p, h("K", R(41)), "……….", CALIBRI, 12, hizala=Qt.AlignLeft)
        self.yazi(p, h("L", R(41)), "GÜNLÜK", CALIBRI, 12)
        self.yazi(p, h("C", R(42), "L", R(42)), "HAKEDİŞİNİN YAPILMASI UYGUNDUR.", CALIBRI, 12,
                  hizala=Qt.AlignLeft)

        self.yazi(p, h("H", R(45), "J", R(45)), "UYGUNDUR", CALIBRI, 11)
        self.yazi(p, h("H", R(46), "J", R(46)), f"……/……/{son.year}", CALIBRI, 11)
        self.yazi(p, h("H", R(49), "J", R(49)), v["mudur_adi"], CALIBRI, 11)
        self.yazi(p, h("H", R(50), "J", R(50)), v["mudur_unvan"], CALIBRI, 11)

    def yazdir(self, printer):
        p = QPainter(printer)
        p.setRenderHint(QPainter.Antialiasing)
        self.ciz(p)
        p.end()

    def resim(self, dpi=96):
        k = dpi / 25.4
        img = QImage(int(PAGE_W * k), int(PAGE_H * k), QImage.Format_RGB32)
        img.setDotsPerMeterX(int(dpi / 0.0254))
        img.setDotsPerMeterY(int(dpi / 0.0254))
        img.fill(Qt.white)
        p = QPainter(img)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)
        self.ciz(p)
        p.end()
        return img

def a4_dikey_printer(printer):
    printer.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Portrait, QMarginsF(0, 0, 0, 0)))
    printer.setFullPage(True)

class OnizlemeAlani(QScrollArea):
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
                w.hide()          # silinene kadar eski sayfa görüntüsü üstte kalmasın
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

class SignaturePage(QWidget):
    def __init__(self):
        super().__init__()
        self.onizleme_id = None

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(16)

        top_layout = QHBoxLayout()

        self.donem = AyYilSecici()
        self.donem.degisti.connect(self._ay_degisti)
        top_layout.addWidget(self.donem)

        self.tarih_araligi = TarihAraligi()
        self.tarih_araligi.ay_ayarla(self.donem.ay(), self.donem.yil())
        self.tarih_araligi.degisti.connect(self.onizleme_guncelle)
        top_layout.addSpacing(8)
        top_layout.addWidget(self.tarih_araligi)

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
        self.tablo.setHorizontalHeaderLabels(["", "Güzergah", "Plaka", "Şoför"])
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


    def load_routes(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT g.id, g.guzergah_adi, MAX(a.plaka) AS plaka, MAX(a.sofor_ad) AS sofor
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
            self.tablo.setItem(r, 3, QTableWidgetItem(row['sofor'] or ""))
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
        if item.column() != 0: return
        self.secim_durumu_guncelle()
        if item.checkState() == Qt.Checked:
            self.tablo.selectRow(item.row())

    def secim_durumu_guncelle(self):
        n, toplam = len(self.secili_idler()), self.tablo.rowCount()
        self.lbl_secili.setText(f"{n} güzergah seçili")
        self.chk_tumu.blockSignals(True)
        if n == 0: self.chk_tumu.setCheckState(Qt.Unchecked)
        elif n == toplam: self.chk_tumu.setCheckState(Qt.Checked)
        else: self.chk_tumu.setCheckState(Qt.PartiallyChecked)
        self.chk_tumu.blockSignals(False)

    def satir_onizle(self, row):
        if row < 0 or not self.tablo.item(row, 0): return
        self.onizleme_id = self.tablo.item(row, 0).data(Qt.UserRole)
        self.onizleme_guncelle()

    def onizleme_guncelle(self):
        if not self.onizleme_id:
            self.onizleme.mesaj("Önizleme için soldan bir güzergah seçin.")
            return
        c = self.cizici_olustur(self.onizleme_id)
        self.onizleme.goster([c.resim(dpi=150)])

    def _ay_degisti(self, ay, yil):
        self.tarih_araligi.ay_ayarla(ay, yil)    # aralık tarihleri yeni ayın başı/sonuna çekilir
        self.onizleme_guncelle()

    def _aralik(self):
        return self.tarih_araligi.aralik() or (None, None)

    def _donem_etiketi(self):
        bas, bit = self._aralik()
        if bas:
            return f"{bas:%d.%m.%Y}-{bit:%d.%m.%Y}"
        return f"{self.donem.ay_adi()}_{self.donem.yil()}"

    def cizici_olustur(self, guzergah_id):
        bas, bit = self._aralik()
        return ImzaCizici(veri_getir(guzergah_id, self.donem.ay(), self.donem.yil(), bas, bit))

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
        if not secilen: return
        ay_yil = self._donem_etiketi()

        ayri = False
        if len(secilen) > 1:
            kutu = QMessageBox(self)
            kutu.setWindowTitle("PDF Oluştur")
            kutu.setText(f"{len(secilen)} güzergah seçildi. Nasıl kaydedilsin?")
            btn_tek = kutu.addButton("Tek PDF dosyası", QMessageBox.AcceptRole)
            btn_ayri = kutu.addButton("Her güzergah ayrı PDF", QMessageBox.AcceptRole)
            kutu.addButton("İptal", QMessageBox.RejectRole)
            kutu.exec()
            if kutu.clickedButton() not in (btn_tek, btn_ayri): return
            ayri = kutu.clickedButton() == btn_ayri

        try:
            if ayri:
                klasor = QFileDialog.getExistingDirectory(self, "PDF'lerin kaydedileceği klasör")
                if not klasor: return
                dlg, adim = self._ilerleme(len(secilen), "PDF'ler oluşturuluyor...")
                for n, (gid, ad) in enumerate(secilen, 1):
                    yol = os.path.join(klasor, f"Imza_{guvenli_dosya_adi(ad)}_{ay_yil}.pdf")
                    self._pdf_yaz(yol, self.cizici_olustur(gid))
                    adim(n)
                dlg.close()
                QMessageBox.information(self, "Başarılı", f"{len(secilen)} PDF kaydedildi:\n{klasor}")
            else:
                varsayilan = (f"Imza_{guvenli_dosya_adi(secilen[0][1])}_{ay_yil}.pdf" if len(secilen) == 1
                              else f"Imza_Cizelgeleri_{ay_yil}.pdf")
                yol, _ = QFileDialog.getSaveFileName(self, "PDF Olarak Kaydet", varsayilan, "PDF Dosyası (*.pdf)")
                if not yol: return
                dlg, adim = self._ilerleme(len(secilen), "PDF oluşturuluyor...")
                self._pdf_yaz_toplu(yol, secilen, adim)
                dlg.close()
                QMessageBox.information(self, "Başarılı", f"PDF başarıyla kaydedildi:\n{yol}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"PDF kaydedilirken hata oluştu:\n{e}")

    def _pdf_yaz(self, yol, cizici):
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(yol)
        a4_dikey_printer(printer)
        cizici.yazdir(printer)

    def _pdf_yaz_toplu(self, yol, secilen, adim):
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(yol)
        a4_dikey_printer(printer)
        
        p = QPainter(printer)
        p.setRenderHint(QPainter.Antialiasing)
        ilk = True
        for n, (gid, _) in enumerate(secilen, 1):
            if not ilk: printer.newPage()
            cizici = self.cizici_olustur(gid)
            cizici.k = p.device().logicalDpiX() / 25.4
            cizici.ciz(p)
            ilk = False
            adim(n)
        p.end()

    def print_document(self):
        secilen = self._secilenleri_al()
        if not secilen: return
        try:
            printer = QPrinter(QPrinter.HighResolution)
            a4_dikey_printer(printer)
            dialog = QPrintDialog(printer, self)
            dialog.setWindowTitle(f"Çizelgeleri Yazdır ({len(secilen)} güzergah)")
            if dialog.exec() == QPrintDialog.Accepted:
                p = QPainter(printer)
                p.setRenderHint(QPainter.Antialiasing)
                ilk = True
                for gid, _ in secilen:
                    if not ilk: printer.newPage()
                    cizici = self.cizici_olustur(gid)
                    cizici.k = p.device().logicalDpiX() / 25.4
                    cizici.ciz(p)
                    ilk = False
                p.end()
        except Exception as e:
            QMessageBox.critical(self, "Yazdırma Hatası", f"Yazdırma işlemi başlatılamadı:\n{e}")