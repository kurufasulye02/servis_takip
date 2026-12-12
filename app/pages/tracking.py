# app/pages/tracking.py
# Aylık Taşıma Takibi — "TAŞIMALI EĞİTİM ÖĞRENCİ SERVİSİ TAKİP ÇİZELGESİ"
#
# Akış:
#   1) Sorumlu Taşıtlar: okulun sorumlu olduğu taşıtlar seçilir ve ihaledeki hat sırasına dizilir (kalıcı).
#   2) Çizelge: ay seçilir, "Hafta İçini Doldur" ile boş hafta içi günlere + konur.
#      Hücreye tıklamak: boş → + → − → boş. Gün başlığına sağ tık: o gün tüm taşıtlar.
#   3) Rapor: şablona uygun A4 yatay PDF / yazdırma.

import calendar
import datetime
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QMessageBox, QFileDialog, QDialog, QCheckBox, QMenu, QTabWidget
)
from PySide6.QtGui import QPainter, QFont, QFontMetricsF, QColor, QPen, QImage, QPixmap, QBrush
from PySide6.QtPrintSupport import QPrinter, QPrintDialog
from PySide6.QtCore import Qt, QRectF, Signal
from app.theme import COLORS, BTN_PRIMARY, BTN_ACCENT, BTN_GRAY, BTN_ORANGE
from app.database import get_connection
from app.widgets.donem_secici import AyYilSecici, AYLAR
from app.pages.attendance import a4_yatay_printer, OnizlemeAlani, tr_upper, guvenli_dosya_adi

GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
GUN_KISA = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
ARTI, EKSI = "+", "-"
TABLOLAR = {"sofor": ("TakipGunleri", "TakipNotlari"), "rehber": ("RehberGunleri", "RehberNotlari")}
GOSTER = {ARTI: "+", EKSI: "−"}           # ekranda/raporda tipografik eksi

# ---------------------------------------------------------------------------
# Veritabanı yardımcıları
# ---------------------------------------------------------------------------
def sorumlu_araclar(grup=None):
    """grup: None (hepsi) | 'normal' | 'ozel' (özel eğitim taşıması)."""
    filtre = {None: "", "normal": "AND COALESCE(g.ozel_egitim, 0) = 0",
              "ozel": "AND COALESCE(g.ozel_egitim, 0) = 1"}[grup]
    conn = get_connection()
    rows = conn.execute(f"""
        SELECT a.id, a.plaka, a.sofor_ad, a.sofor_tc, a.sira, a.rehber_ad, a.rehber_tc, g.guzergah_adi, COALESCE(g.ozel_egitim, 0) AS ozel,
               (SELECT COUNT(*) FROM Ogrenciler o WHERE o.guzergah_id = a.guzergah_id) AS ogr
        FROM Araclar a LEFT JOIN Guzergahlar g ON g.id = a.guzergah_id
        WHERE a.sorumlu = 1 {filtre}
        ORDER BY a.sira IS NULL, a.sira, g.guzergah_adi
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def takip_oku(yil, ay, tur="sofor"):
    """{(arac_id, gun): '+'/'-'} ve {arac_id: not}"""
    gun_t, not_t = TABLOLAR[tur]
    bas = f"{yil:04d}-{ay:02d}-01"
    bit = f"{yil:04d}-{ay:02d}-31"
    conn = get_connection()
    gunler = {(r["arac_id"], int(r["tarih"][8:10])): r["deger"] for r in conn.execute(
        f"SELECT arac_id, tarih, deger FROM {gun_t} WHERE tarih BETWEEN ? AND ?", (bas, bit))}
    notlar = {r["arac_id"]: r["notu"] or "" for r in conn.execute(
        f"SELECT arac_id, notu FROM {not_t} WHERE yil=? AND ay=?", (yil, ay))}
    conn.close()
    return gunler, notlar


def takip_yaz(kayitlar, tur="sofor"):
    """kayitlar: [(arac_id, 'YYYY-MM-DD', deger veya None)] — None silmek demektir."""
    gun_t = TABLOLAR[tur][0]
    conn = get_connection()
    for arac_id, tarih, deger in kayitlar:
        if deger:
            conn.execute(f"INSERT OR REPLACE INTO {gun_t} (arac_id, tarih, deger) VALUES (?,?,?)",
                         (arac_id, tarih, deger))
        else:
            conn.execute(f"DELETE FROM {gun_t} WHERE arac_id=? AND tarih=?", (arac_id, tarih))
    conn.commit()
    conn.close()


def not_yaz(arac_id, yil, ay, notu, tur="sofor"):
    not_t = TABLOLAR[tur][1]
    conn = get_connection()
    conn.execute(f"INSERT OR REPLACE INTO {not_t} (arac_id, yil, ay, notu) VALUES (?,?,?,?)",
                 (arac_id, yil, ay, notu.strip()))
    conn.commit()
    conn.close()


def rehber_yaz(arac_id, ad, tc):
    conn = get_connection()
    conn.execute("UPDATE Araclar SET rehber_ad=?, rehber_tc=? WHERE id=?", (ad.strip(), tc.strip(), arac_id))
    conn.commit()
    conn.close()


def rapor_verisi(yil, ay, tur="sofor", grup=None):
    conn = get_connection()
    ayar = conn.execute("SELECT * FROM Ayarlar WHERE id=1").fetchone()
    okul = conn.execute("SELECT * FROM Okullar LIMIT 1").fetchone()
    conn.close()
    gunler, notlar = takip_oku(yil, ay, tur)
    araclar = sorumlu_araclar(grup)
    if tur == "rehber":      # raporda yalnızca rehber personeli girilmiş taşıtlar yer alır
        araclar = [a for a in araclar if (a["rehber_ad"] or "").strip()]
    for a in araclar:
        a["gunler"] = {g: d for (aid, g), d in gunler.items() if aid == a["id"]}
        a["notu"] = notlar.get(a["id"], "")
    return {
        "yil": yil, "ay": ay, "araclar": araclar, "tur": tur,
        "il": (okul["il"] if okul else "") or "",
        "ilce": (okul["ilce"] if okul else "") or "",
        "okul": (ayar["okul_adi"] if ayar else "") or (okul["okul_adi"] if okul else "") or "",
        "mudur_yrd": (ayar["mudur_yardimcisi"] if ayar else "") or "",
        "mudur": (ayar["mudur"] if ayar else "") or "",
    }


# ---------------------------------------------------------------------------
# Rapor çizimi (A4 yatay, şablondaki düzen)
# ---------------------------------------------------------------------------
PAGE_W, PAGE_H, MARGIN = 297.0, 210.0, 10.0
ALAN_W, ALAN_H = PAGE_W - 2 * MARGIN, PAGE_H - 2 * MARGIN
SABIT = [("Sıra No.", 8, True), ("Taşıma Merkezinin Adı", 54, False), ("Öğrenci Sayısı", 8, True),
         ("Araç Plakası", 19, True), ("Şoförün Adı Soyadı", 32, True), ("Şoförün T.C. Kimlik Nosu", 21, True)]
TABLO_Y, BASLIK_H, SATIR_H = 17.0, 42.0, 6.0
SAYFA_SATIR = 12           # şablondaki gibi sayfa başına 12 hat
HAFTASONU = QColor("#CCCCFF")
ACIKLAMALAR = [
    "Çizelge ihaledeki hat listesine göre hazırlanacaktır. Hatların sıralaması kesinlikle değiştirilmeyecektir.",
    "Taşıma yapan yerleşim yerinin karşısına taşıma yapılan günler (+) taşıma yapılmayan günler için (-) işareti konulacaktır.",
    "Araç ve şoför bilgilerinin güncel olmasına dikkat edilecek.",
    "Öğrenci olmadığı için kapanan veya birleştirilen hatlar listeden silinmeyip kapandığı belirtilerek çizelgede gösterilecektir.",
    "Taşımada yaşanan aksaklıklar ve taşınmayan günler ile ilgili kısa açıklama not olarak belirtilecektir.",
]


class TakipCizici:
    def __init__(self, veri):
        self.v = veri
        self.k = 1.0
        self.rehber = veri.get("tur") == "rehber"
        self.sabit = list(SABIT)
        if self.rehber:
            self.sabit[4] = ("Rehber Personelin Adı Soyadı", SABIT[4][1], True)
            self.sabit[5] = ("Rehber Personelin T.C. Kimlik Nosu", SABIT[5][1], True)
        satirlar = list(veri["araclar"])          # boş satır eklenmez: kaç taşıt varsa o kadar satır
        self.sayfalar = [satirlar[i:i + SAYFA_SATIR] for i in range(0, len(satirlar), SAYFA_SATIR)] or [[]]

    def r(self, x, y, w, h):
        k = self.k
        return QRectF((MARGIN + x) * k, (MARGIN + y) * k, w * k, h * k)

    def metin(self, p, x, y, w, h, s, boyut, bold=False, hizala=Qt.AlignHCenter, sar=False, pay=0.6):
        s = "" if s is None else str(s)
        f = QFont("Arial")
        f.setPointSizeF(boyut)
        f.setBold(bold)
        p.setFont(f)
        rect = self.r(x + pay, y, max(w - 2 * pay, 0.1), h)
        if sar:
            p.drawText(rect, hizala | Qt.AlignVCenter | Qt.TextWordWrap, s)
            return
        fm = QFontMetricsF(f, p.device())
        while fm.horizontalAdvance(s) > rect.width() and f.pointSizeF() > 4:
            f.setPointSizeF(f.pointSizeF() - 0.25)
            p.setFont(f)
            fm = QFontMetricsF(f, p.device())
        p.drawText(rect, hizala | Qt.AlignVCenter, s)

    def dikey(self, p, x, y, w, h, s, boyut, bold=False, hizala=Qt.AlignHCenter):
        k = self.k
        f = QFont("Arial")
        f.setPointSizeF(boyut)
        f.setBold(bold)
        fm = QFontMetricsF(f, p.device())
        while fm.horizontalAdvance(s) > (h - 2) * k and f.pointSizeF() > 4:
            f.setPointSizeF(f.pointSizeF() - 0.25)
            fm = QFontMetricsF(f, p.device())
        p.setFont(f)
        p.save()
        p.translate((MARGIN + x) * k, (MARGIN + y + h) * k)
        p.rotate(-90)
        p.drawText(QRectF(1 * k, 0, (h - 2) * k, w * k), hizala | Qt.AlignVCenter, s)
        p.restore()

    def ciz(self, p, sayfa_no):
        self.k = p.device().logicalDpiX() / 25.4
        v = self.v
        yil, ay = v["yil"], v["ay"]
        n = calendar.monthrange(yil, ay)[1]
        sabit_w = sum(w for _, w, _ in self.sabit)
        gun_w = (ALAN_W - sabit_w) / n
        hs = [calendar.weekday(yil, ay, g) >= 5 for g in range(1, n + 1)]
        kalem = QPen(Qt.black)
        kalem.setWidthF(0.2 * self.k)
        p.setPen(kalem)

        # --- Üst bilgi ---
        for i, (et, deger) in enumerate((("İLİ", v["il"]), ("İLÇESİ", v["ilce"]), ("OKULU", v["okul"]))):
            self.metin(p, 4, i * 5, 25, 5, et, 8.5, bold=True, hizala=Qt.AlignLeft)
            self.metin(p, 29, i * 5, 4, 5, ":", 8.5, bold=True)
            self.metin(p, 34, i * 5, 110, 5, deger, 8.5, bold=True, hizala=Qt.AlignLeft)
        self.metin(p, ALAN_W - 60, 5, 18, 5, "YILI", 8.5, bold=True, hizala=Qt.AlignLeft)
        self.metin(p, ALAN_W - 42, 5, 4, 5, ":", 8.5, bold=True)
        self.metin(p, ALAN_W - 36, 5, 36, 5, str(yil), 8.5, hizala=Qt.AlignLeft)
        self.metin(p, ALAN_W - 60, 10, 18, 5, "AY", 8.5, bold=True, hizala=Qt.AlignLeft)
        self.metin(p, ALAN_W - 42, 10, 4, 5, ":", 8.5, bold=True)
        self.metin(p, ALAN_W - 36, 10, 36, 5, AYLAR[ay - 1], 8.5, hizala=Qt.AlignLeft)

        satirlar = self.sayfalar[sayfa_no]
        son_sayfa = sayfa_no == len(self.sayfalar) - 1
        y0 = TABLO_Y
        govde_h = SATIR_H * (len(satirlar) + (1 if son_sayfa else 0))

        # Hafta sonu sütunları (başlıktaki gün satırlarından itibaren)
        for i, h in enumerate(hs):
            if h:
                p.fillRect(self.r(sabit_w + i * gun_w, y0 + 11, gun_w, BASLIK_H - 11 + govde_h), HAFTASONU)

        # --- Başlık ---
        x = 0.0
        for ad, w, dik in self.sabit:
            p.drawRect(self.r(x, y0, w, BASLIK_H))
            if dik:
                self.dikey(p, x, y0, w, BASLIK_H, ad, 8, bold=True)
            else:
                self.metin(p, x, y0, w, BASLIK_H, ad, 8.5, bold=True)
            x += w
        gun_alan = ALAN_W - sabit_w
        baslik = ("TAŞIMALI  EĞİTİM  ÖĞRENCİ  SERVİSİ  REHBER  PERSONEL  TAKİP  ÇİZELGESİ" if self.rehber
                  else "TAŞIMALI  EĞİTİM  ÖĞRENCİ  SERVİSİ  TAKİP  ÇİZELGESİ")
        p.drawRect(self.r(sabit_w, y0, gun_alan, 6))
        self.metin(p, sabit_w, y0, gun_alan, 6, baslik, 10, bold=True)
        p.drawRect(self.r(sabit_w, y0 + 6, gun_alan, 5))
        self.metin(p, sabit_w, y0 + 6, gun_alan, 5, "Taşıma Yapılan Günler", 9, bold=True)
        for i in range(n):
            gx = sabit_w + i * gun_w
            tarih = datetime.date(yil, ay, i + 1)
            p.drawRect(self.r(gx, y0 + 11, gun_w, 15))
            self.dikey(p, gx, y0 + 11, gun_w, 15, GUNLER[tarih.weekday()], 6)
            p.drawRect(self.r(gx, y0 + 26, gun_w, 16))
            self.dikey(p, gx, y0 + 26, gun_w, 16, f"{tarih:%d.%m.%Y}", 6)

        # --- Satırlar ---
        bas = sayfa_no * SAYFA_SATIR
        for j, a in enumerate(satirlar):
            y = y0 + BASLIK_H + j * SATIR_H
            degerler = [str(bas + j + 1), "", "", "", "", ""]
            if a:
                kisi = (a["rehber_ad"], a["rehber_tc"]) if self.rehber else (a["sofor_ad"], a["sofor_tc"])
                degerler[1:] = [a["guzergah_adi"] or "", a["ogr"] or "", a["plaka"] or "",
                                kisi[0] or "", kisi[1] or ""]
            x = 0.0
            for (ad, w, _), d, kol in zip(self.sabit, degerler, range(6)):
                p.drawRect(self.r(x, y, w, SATIR_H))
                self.metin(p, x, y, w, SATIR_H, d, 6.5 if kol == 1 else 7.5, bold=(kol == 0),
                           hizala=Qt.AlignLeft if kol in (1, 4) else Qt.AlignHCenter, sar=(kol in (1, 4)))
                x += w
            for g in range(1, n + 1):
                gx = sabit_w + (g - 1) * gun_w
                p.drawRect(self.r(gx, y, gun_w, SATIR_H))
                if a and a["gunler"].get(g):
                    self.metin(p, gx, y, gun_w, SATIR_H, GOSTER[a["gunler"][g]], 9, bold=True, pay=0)

        if son_sayfa:
            y = y0 + BASLIK_H + len(satirlar) * SATIR_H
            ilk2 = self.sabit[0][1] + self.sabit[1][1]
            p.drawRect(self.r(0, y, ilk2, SATIR_H))
            self.metin(p, 0, y, ilk2, SATIR_H, "TOPLAM", 8, bold=True)
            p.drawRect(self.r(ilk2, y, self.sabit[2][1], SATIR_H))
            toplam = sum(int(a["ogr"] or 0) for a in v["araclar"])
            self.metin(p, ilk2, y, self.sabit[2][1], SATIR_H, str(toplam), 8, bold=True)
            p.drawRect(self.r(ilk2 + self.sabit[2][1], y, ALAN_W - ilk2 - self.sabit[2][1], SATIR_H))

        tablo_alt = y0 + BASLIK_H + govde_h

        # --- Notlar (son sayfa, sol) ---
        if son_sayfa:
            notlar = [a for a in v["araclar"] if a["notu"]]
            if notlar:
                ny = tablo_alt + 3
                self.metin(p, 0, ny, 30, 4, "Notlar:", 8, bold=True, hizala=Qt.AlignLeft, pay=0)
                for i, a in enumerate(notlar[:6]):
                    sira = v["araclar"].index(a) + 1
                    self.metin(p, 2, ny + 4 + i * 3.6, 150, 3.6,
                               f"{sira}. {a['plaka'] or a['guzergah_adi']}: {a['notu']}", 7,
                               hizala=Qt.AlignLeft, pay=0)

        # --- İmzalar (her sayfa, sağ) ---
        iy = ALAN_H - 40
        for x, ad, unvan in ((165, v["mudur_yrd"], "Müdür Yardımcısı"), (225, v["mudur"], "Müdür")):
            self.metin(p, x, iy, 52, 5, ad, 8.5, bold=True)
            self.metin(p, x, iy + 5, 52, 5, unvan, 8.5)

        # --- Açıklama (her sayfa, alt) ---
        ay_ = ALAN_H - 25
        self.metin(p, 0, ay_, 30, 4, "Açıklama", 8, bold=True, hizala=Qt.AlignLeft, pay=0)
        for i, t in enumerate(ACIKLAMALAR):
            self.metin(p, 2, ay_ + 4.5 + i * 4, 5, 4, f"{i + 1}.", 7, hizala=Qt.AlignLeft, pay=0)
            self.metin(p, 7, ay_ + 4.5 + i * 4, 200, 4, t, 7, hizala=Qt.AlignLeft, pay=0)

        if len(self.sayfalar) > 1:
            self.metin(p, ALAN_W - 30, ALAN_H - 4, 30, 4, f"Sayfa {sayfa_no + 1}/{len(self.sayfalar)}",
                       7, hizala=Qt.AlignRight, pay=0)

    def yazdir(self, printer):
        p = QPainter(printer)
        p.setRenderHint(QPainter.Antialiasing)
        for i in range(len(self.sayfalar)):
            if i:
                printer.newPage()
            self.ciz(p, i)
        p.end()

    def resim(self, sayfa_no, dpi=110):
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


# ---------------------------------------------------------------------------
# Sorumlu taşıtlar penceresi
# ---------------------------------------------------------------------------
class SorumluTasitlarDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Sorumlu Olunan Taşıtlar")
        self.resize(820, 560)
        lay = QVBoxLayout(self)
        lay.setSpacing(10)

        bilgi = QLabel("Okulunuzun takibinden sorumlu olduğu taşıtları işaretleyin ve <b>ihaledeki hat sırasına</b> "
                       "göre dizin. Sıra, çizelgede ve raporda aynen kullanılır.")
        bilgi.setWordWrap(True)
        bilgi.setStyleSheet("color:#4A5568;")
        lay.addWidget(bilgi)

        ust = QHBoxLayout()
        self.chk_tumu = QCheckBox("Tümünü seç")
        self.chk_tumu.setTristate(True)
        self.chk_tumu.clicked.connect(self._tumunu_sec)
        ust.addWidget(self.chk_tumu)
        ust.addStretch()
        self.btn_yukari = QPushButton("▲ Yukarı")
        self.btn_asagi = QPushButton("▼ Aşağı")
        for b, adim in ((self.btn_yukari, -1), (self.btn_asagi, 1)):
            b.setStyleSheet(BTN_GRAY)
            b.clicked.connect(lambda _=False, a=adim: self._tasi(a))
            ust.addWidget(b)
        lay.addLayout(ust)

        self.tablo = QTableWidget(0, 6)
        self.tablo.setHorizontalHeaderLabels(["", "Sıra", "Güzergah", "Plaka", "Şoför", "Tür"])
        self.tablo.verticalHeader().setVisible(False)
        self.tablo.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tablo.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tablo.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tablo.setAlternatingRowColors(True)
        hh = self.tablo.horizontalHeader()
        for c in (0, 1, 3, 4, 5):
            hh.setSectionResizeMode(c, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(2, QHeaderView.Stretch)
        self.tablo.itemChanged.connect(lambda it: it.column() == 0 and self._durum_guncelle())
        lay.addWidget(self.tablo, 1)

        alt = QHBoxLayout()
        self.lbl_sayi = QLabel()
        alt.addWidget(self.lbl_sayi)
        alt.addStretch()
        iptal = QPushButton("İptal")
        iptal.setStyleSheet(BTN_GRAY)
        iptal.clicked.connect(self.reject)
        kaydet = QPushButton("💾 Kaydet")
        kaydet.setStyleSheet(BTN_PRIMARY)
        kaydet.clicked.connect(self._kaydet)
        alt.addWidget(iptal)
        alt.addWidget(kaydet)
        lay.addLayout(alt)
        self._yukle()

    def _yukle(self):
        conn = get_connection()
        rows = conn.execute("""
            SELECT a.id, a.plaka, a.sofor_ad, a.sorumlu, g.guzergah_adi, COALESCE(g.ozel_egitim, 0) AS ozel
            FROM Araclar a LEFT JOIN Guzergahlar g ON g.id = a.guzergah_id
            ORDER BY a.sira IS NULL, a.sira, g.guzergah_adi
        """).fetchall()
        conn.close()
        self.tablo.blockSignals(True)
        self.tablo.setRowCount(len(rows))
        for r, row in enumerate(rows):
            chk = QTableWidgetItem()
            chk.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled | Qt.ItemIsSelectable)
            chk.setCheckState(Qt.Checked if row["sorumlu"] else Qt.Unchecked)
            chk.setData(Qt.UserRole, row["id"])
            self.tablo.setItem(r, 0, chk)
            for c, val in ((2, row["guzergah_adi"]), (3, row["plaka"]), (4, row["sofor_ad"]),
                           (5, "Özel Eğitim" if row["ozel"] else "Normal")):
                self.tablo.setItem(r, c, QTableWidgetItem(val or ""))
        self.tablo.blockSignals(False)
        self._siralari_yaz()
        self._durum_guncelle()

    def _siralari_yaz(self):
        for r in range(self.tablo.rowCount()):
            it = QTableWidgetItem(str(r + 1))
            it.setTextAlignment(Qt.AlignCenter)
            self.tablo.setItem(r, 1, it)

    def _tasi(self, adim):
        r = self.tablo.currentRow()
        h = r + adim
        if r < 0 or not (0 <= h < self.tablo.rowCount()):
            return
        self.tablo.blockSignals(True)
        for c in (0, 2, 3, 4, 5):
            a, b = self.tablo.takeItem(r, c), self.tablo.takeItem(h, c)
            self.tablo.setItem(r, c, b)
            self.tablo.setItem(h, c, a)
        self.tablo.blockSignals(False)
        self._siralari_yaz()
        self.tablo.selectRow(h)

    def _secili_sayisi(self):
        return sum(self.tablo.item(r, 0).checkState() == Qt.Checked for r in range(self.tablo.rowCount()))

    def _tumunu_sec(self):
        durum = Qt.Checked if self._secili_sayisi() < self.tablo.rowCount() else Qt.Unchecked
        self.tablo.blockSignals(True)
        for r in range(self.tablo.rowCount()):
            self.tablo.item(r, 0).setCheckState(durum)
        self.tablo.blockSignals(False)
        self._durum_guncelle()

    def _durum_guncelle(self):
        n, t = self._secili_sayisi(), self.tablo.rowCount()
        self.lbl_sayi.setText(f"{n} / {t} taşıt seçili")
        self.chk_tumu.blockSignals(True)
        self.chk_tumu.setCheckState(Qt.Unchecked if n == 0 else Qt.Checked if n == t else Qt.PartiallyChecked)
        self.chk_tumu.blockSignals(False)

    def _kaydet(self):
        conn = get_connection()
        for r in range(self.tablo.rowCount()):
            it = self.tablo.item(r, 0)
            conn.execute("UPDATE Araclar SET sira=?, sorumlu=? WHERE id=?",
                         (r + 1, 1 if it.checkState() == Qt.Checked else 0, it.data(Qt.UserRole)))
        conn.commit()
        conn.close()
        self.accept()


# ---------------------------------------------------------------------------
# Sayfa
# ---------------------------------------------------------------------------
class TakipSekmesi(QWidget):
    """Bir takip çizelgesi sekmesi. tur='sofor' (Taşıt Şoförü) veya 'rehber' (Rehber Personel)."""
    sorumlu_degisti = Signal()

    RENK = {ARTI: (QColor("#DCFCE7"), QColor("#166534")), EKSI: (QColor("#FEE2E2"), QColor("#B91C1C"))}
    HAFTASONU_BG = QColor("#E9E9FB")

    def __init__(self, tur="sofor", grup=None):
        super().__init__()
        self.tur = tur
        self.grup = grup          # None | "normal" | "ozel"
        self.rehber = tur == "rehber"
        self.araclar = []
        self.n_gun = 0
        self.SABIT = ["Sıra", "Taşıma Merkezi (Güzergah)", "Plaka", "Öğr."]
        self.GENISLIK = [40, 260, 90, 44]
        if self.rehber:
            self.SABIT += ["Rehber Personel Adı Soyadı", "T.C. Kimlik No"]
            self.GENISLIK = [40, 220, 90, 44, 200, 110]

        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 8)
        lay.setSpacing(12)

        ust = QHBoxLayout()
        self.donem = AyYilSecici()
        self.donem.degisti.connect(lambda *_: self.yukle())
        ust.addWidget(self.donem)
        ust.addSpacing(8)

        self.btn_sorumlu = QPushButton("🚌 Sorumlu Taşıtlar")
        self.btn_sorumlu.setStyleSheet(BTN_GRAY)
        self.btn_sorumlu.clicked.connect(self._sorumlu_ac)
        ust.addWidget(self.btn_sorumlu)

        self.btn_doldur = QPushButton("✅ Tümünü Doldur (hafta sonu dahil)" if self.rehber else "✅ Hafta İçini Doldur")
        self.btn_doldur.setStyleSheet(BTN_ACCENT)
        self.btn_doldur.setToolTip(
            "Rehber personeli girilmiş taşıtlarda ayın tüm günlerindeki BOŞ hücrelere + koyar (hafta sonları dahil). Elle yaptığınız işaretler korunur."
            if self.rehber else
            "Hafta içi günlerdeki BOŞ hücrelere + koyar; elle yaptığınız işaretler korunur.")
        self.btn_doldur.clicked.connect(self._doldur)
        ust.addWidget(self.btn_doldur)

        self.btn_temizle = QPushButton("🧹 Ayı Temizle")
        self.btn_temizle.setStyleSheet(BTN_ORANGE)
        self.btn_temizle.clicked.connect(self._ayi_temizle)
        ust.addWidget(self.btn_temizle)
        ust.addStretch()

        self.btn_onizle = QPushButton("👁️ Önizle")
        self.btn_onizle.setStyleSheet(BTN_GRAY)
        self.btn_onizle.clicked.connect(self._onizle)
        ust.addWidget(self.btn_onizle)
        self.btn_pdf = QPushButton("💾 PDF")
        self.btn_pdf.setStyleSheet(BTN_PRIMARY)
        self.btn_pdf.clicked.connect(self._pdf)
        ust.addWidget(self.btn_pdf)
        self.btn_yazdir = QPushButton("🖨️ Yazdır")
        self.btn_yazdir.setStyleSheet(BTN_ACCENT)
        self.btn_yazdir.clicked.connect(self._yazdir)
        ust.addWidget(self.btn_yazdir)
        lay.addLayout(ust)

        if self.rehber:
            ipucu = ("Rehber personeli olan taşıtların <b>Rehber Personel Adı Soyadı</b> ve <b>T.C.</b> hücrelerine çift "
                     "tıklayıp bilgileri yazın. Rehber adını girdikten sonra <b>Tümünü Doldur</b> o taşıtların ayın her gününe + koyar. "
                     "Devamsızlık günlerine tıklayarak <b style='color:#B91C1C'>−</b> yapın. "
                     "<b>Rapora yalnızca rehber personeli girilmiş taşıtlar yazdırılır.</b>")
        else:
            ipucu = ("Hücreye tıklayın: boş → <b style='color:#166534'>+</b> → <b style='color:#B91C1C'>−</b> → boş.  "
                     "Gün başlığına <b>sağ tıklayarak</b> o günü tüm taşıtlar için işaretleyebilirsiniz "
                     "(tatil, bayram vb.).  Not sütununa çift tıklayıp yazın.")
        self.lbl_ipucu = QLabel(ipucu)
        self.lbl_ipucu.setStyleSheet("color:#4A5568; font-size:12px;")
        self.lbl_ipucu.setWordWrap(True)
        lay.addWidget(self.lbl_ipucu)

        self.grid = QTableWidget()
        self.grid.setSelectionMode(QAbstractItemView.NoSelection)
        self.grid.setEditTriggers(QAbstractItemView.DoubleClicked | QAbstractItemView.EditKeyPressed)
        self.grid.verticalHeader().setVisible(False)
        self.grid.verticalHeader().setDefaultSectionSize(30)
        self.grid.setStyleSheet("""
            QTableWidget { background:#FFFFFF; border:1px solid #E2E8F0; border-radius:8px; gridline-color:#E2E8F0; }
            QHeaderView::section { background:#F8FAFC; padding:4px 2px; border:none;
                border-right:1px solid #E2E8F0; border-bottom:1px solid #E2E8F0; font-weight:bold; color:#475569; }
        """)
        self.grid.cellClicked.connect(self._hucre_tiklandi)
        self.grid.itemChanged.connect(self._hucre_degisti)
        hh = self.grid.horizontalHeader()
        hh.setContextMenuPolicy(Qt.CustomContextMenu)
        hh.customContextMenuRequested.connect(self._baslik_menu)
        lay.addWidget(self.grid, 1)

        if grup == "ozel":
            bos_metin = ("Özel eğitim taşıması olarak işaretlenmiş sorumlu taşıt yok.\n\n"
                         "1) Güzergahlar sayfasında ilgili güzergahın  Özel Eğitim  kutusunu işaretleyin.\n"
                         "2) Yukarıdaki  🚌 Sorumlu Taşıtlar  butonundan o taşıtı seçin.")
        else:
            bos_metin = ("Henüz sorumlu taşıt seçilmedi.\n\n"
                         "Başlamak için yukarıdaki  🚌 Sorumlu Taşıtlar  butonuna basın.\n"
                         "(Özel eğitim güzergahları bu sayfada değil, Özel Eğitim Taşıma sayfasında yer alır.)")
        self.lbl_bos = QLabel(bos_metin)
        self.lbl_bos.setAlignment(Qt.AlignCenter)
        self.lbl_bos.setStyleSheet("color:#94A3B8; font-size:15px;")
        lay.addWidget(self.lbl_bos, 1)

    # ---------- yükleme ----------
    def showEvent(self, e):
        super().showEvent(e)
        self.yukle()

    def _kol_gun(self, c):
        """Sütun bir gün sütunuysa gün numarası, değilse None."""
        g = c - len(self.SABIT) + 1
        return g if 1 <= g <= self.n_gun else None

    def _tarih(self, g):
        return f"{self.donem.yil():04d}-{self.donem.ay():02d}-{g:02d}"

    def yukle(self):
        yil, ay = self.donem.yil(), self.donem.ay()
        self.araclar = sorumlu_araclar(self.grup)
        self.n_gun = calendar.monthrange(yil, ay)[1]
        bos = not self.araclar
        self.grid.setVisible(not bos)
        self.lbl_bos.setVisible(bos)
        for b in (self.btn_doldur, self.btn_temizle, self.btn_onizle, self.btn_pdf, self.btn_yazdir):
            b.setEnabled(not bos)
        if bos:
            return

        gunler, notlar = takip_oku(yil, ay, self.tur)
        s = len(self.SABIT)
        self.col_toplam = s + self.n_gun
        self.col_not = self.col_toplam + 1

        self.grid.blockSignals(True)
        self.grid.clear()
        self.grid.setColumnCount(self.col_not + 1)
        self.grid.setRowCount(len(self.araclar))
        basliklar = self.SABIT + [
            f"{g:02d}\n{GUN_KISA[calendar.weekday(yil, ay, g)]}" for g in range(1, self.n_gun + 1)
        ] + ["Gün", "Not"]
        self.grid.setHorizontalHeaderLabels(basliklar)

        for r, a in enumerate(self.araclar):
            sabitler = [str(r + 1), a["guzergah_adi"] or "", a["plaka"] or "", str(a["ogr"] or 0)]
            if self.rehber:
                sabitler += [a["rehber_ad"] or "", a["rehber_tc"] or ""]
            for c, val in enumerate(sabitler):
                it = QTableWidgetItem(val)
                if self.rehber and c >= 4:
                    it.setFlags(Qt.ItemIsEnabled | Qt.ItemIsEditable | Qt.ItemIsSelectable)
                    it.setBackground(QBrush(QColor("#FFFBEB")))      # elle girilecek alan
                    it.setToolTip("Çift tıklayıp yazın")
                else:
                    it.setFlags(Qt.ItemIsEnabled)
                if c != 1 and not (self.rehber and c == 4):
                    it.setTextAlignment(Qt.AlignCenter)
                if c == 1:
                    it.setToolTip(f"{val}\nŞoför: {a['sofor_ad'] or '-'}")
                self.grid.setItem(r, c, it)
            if self.rehber:
                self._tc_renk(r)
            for g in range(1, self.n_gun + 1):
                it = QTableWidgetItem()
                it.setFlags(Qt.ItemIsEnabled)
                it.setTextAlignment(Qt.AlignCenter)
                self.grid.setItem(r, s + g - 1, it)
                self._hucre_boya(r, g, gunler.get((a["id"], g)))
            t = QTableWidgetItem()
            t.setFlags(Qt.ItemIsEnabled)
            t.setTextAlignment(Qt.AlignCenter)
            self.grid.setItem(r, self.col_toplam, t)
            nt = QTableWidgetItem(notlar.get(a["id"], ""))
            nt.setFlags(Qt.ItemIsEnabled | Qt.ItemIsEditable)
            nt.setToolTip("Çift tıklayıp not yazın (taşınmayan günler, aksaklıklar)")
            self.grid.setItem(r, self.col_not, nt)
            self._toplam_guncelle(r)
        self.grid.blockSignals(False)

        hh = self.grid.horizontalHeader()
        hh.setSectionResizeMode(QHeaderView.Fixed)
        for c, w in enumerate(self.GENISLIK):
            self.grid.setColumnWidth(c, w)
        for g in range(self.n_gun):
            self.grid.setColumnWidth(s + g, 34)
        self.grid.setColumnWidth(self.col_toplam, 44)
        hh.setSectionResizeMode(self.col_not, QHeaderView.Stretch)
        self.grid.setColumnWidth(self.col_not, 220)

    # ---------- hücreler ----------
    def _hucre_boya(self, r, g, deger):
        it = self.grid.item(r, len(self.SABIT) + g - 1)
        it.setData(Qt.UserRole, deger)
        it.setText(GOSTER.get(deger, ""))
        f = it.font()
        f.setBold(True)
        f.setPointSize(12)
        it.setFont(f)
        if deger in self.RENK:
            bg, fg = self.RENK[deger]
        else:
            hs = calendar.weekday(self.donem.yil(), self.donem.ay(), g) >= 5
            bg, fg = (self.HAFTASONU_BG if hs else QColor("#FFFFFF")), QColor("#1F2937")
        it.setBackground(QBrush(bg))
        it.setForeground(QBrush(fg))

    def _toplam_guncelle(self, r):
        s = len(self.SABIT)
        n = sum(self.grid.item(r, s + g).data(Qt.UserRole) == ARTI for g in range(self.n_gun))
        self.grid.item(r, self.col_toplam).setText(str(n))

    def _tc_renk(self, r):
        """T.C. 11 haneli rakam değilse (ve boş değilse) kırmızı gösterilir."""
        it = self.grid.item(r, 5)
        t = it.text().strip()
        gecerli = (not t) or (t.isdigit() and len(t) == 11)
        it.setForeground(QBrush(QColor("#1F2937" if gecerli else "#B91C1C")))
        it.setToolTip("Çift tıklayıp yazın" if gecerli else "T.C. kimlik numarası 11 haneli olmalıdır")

    def _hucre_tiklandi(self, r, c):
        g = self._kol_gun(c)
        if not g:
            return
        mevcut = self.grid.item(r, c).data(Qt.UserRole)
        yeni = {None: ARTI, ARTI: EKSI, EKSI: None}[mevcut]
        takip_yaz([(self.araclar[r]["id"], self._tarih(g), yeni)], self.tur)
        self.grid.blockSignals(True)
        self._hucre_boya(r, g, yeni)
        self._toplam_guncelle(r)
        self.grid.blockSignals(False)

    def _hucre_degisti(self, it):
        r, c = it.row(), it.column()
        if c == getattr(self, "col_not", -1):
            not_yaz(self.araclar[r]["id"], self.donem.yil(), self.donem.ay(), it.text(), self.tur)
        elif self.rehber and c in (4, 5):
            ad = self.grid.item(r, 4).text().strip()
            tc = self.grid.item(r, 5).text().replace(" ", "")
            if c == 4:
                ad = tr_upper(ad)
            self.grid.blockSignals(True)
            self.grid.item(r, 4).setText(ad)
            self.grid.item(r, 5).setText(tc)
            self._tc_renk(r)
            self.grid.blockSignals(False)
            self.araclar[r]["rehber_ad"], self.araclar[r]["rehber_tc"] = ad, tc
            rehber_yaz(self.araclar[r]["id"], ad, tc)

    def _toplu(self, degisiklikler):
        """degisiklikler: [(satir, gun, deger)] — veritabanına yazar ve ekranı günceller."""
        if not degisiklikler:
            return
        takip_yaz([(self.araclar[r]["id"], self._tarih(g), d) for r, g, d in degisiklikler], self.tur)
        self.grid.blockSignals(True)
        for r, g, d in degisiklikler:
            self._hucre_boya(r, g, d)
        for r in {r for r, _, _ in degisiklikler}:
            self._toplam_guncelle(r)
        self.grid.blockSignals(False)

    def _doldur(self):
        """Şoför: yalnızca hafta içi. Rehber: hafta sonu dahil tüm günler, yalnızca rehber personeli GİRİLMİŞ satırlar.
        İkisi de sadece BOŞ hücreleri doldurur."""
        s = len(self.SABIT)
        yil, ay = self.donem.yil(), self.donem.ay()
        satirlar = range(len(self.araclar))
        if self.rehber:
            satirlar = [r for r in satirlar if self.grid.item(r, 4).text().strip()]
            if not satirlar:
                QMessageBox.information(self, "Rehber Personel",
                                        "Önce rehber personeli olan taşıtların Rehber Personel Adı Soyadı hücrelerini doldurun.")
                return
        self._toplu([(r, g, ARTI) for r in satirlar for g in range(1, self.n_gun + 1)
                     if (self.rehber or calendar.weekday(yil, ay, g) < 5)
                     and not self.grid.item(r, s + g - 1).data(Qt.UserRole)])

    def _ayi_temizle(self):
        if QMessageBox.question(self, "Ayı Temizle",
                                f"{self.donem.ay_adi()} {self.donem.yil()} için tüm + / − işaretleri silinsin mi?\n"
                                "(Notlar ve rehber bilgileri korunur.)", QMessageBox.Yes | QMessageBox.No) != QMessageBox.Yes:
            return
        self._toplu([(r, g, None) for r in range(len(self.araclar)) for g in range(1, self.n_gun + 1)])

    def _baslik_menu(self, pos):
        c = self.grid.horizontalHeader().logicalIndexAt(pos)
        g = self._kol_gun(c)
        if not g:
            return
        tarih = datetime.date(self.donem.yil(), self.donem.ay(), g)
        m = QMenu(self)
        m.addSection(f"{tarih:%d.%m.%Y} {GUNLER[tarih.weekday()]} — tüm taşıtlar")
        a_eksi = m.addAction("−  Taşıma yapılmadı (tatil, bayram...)")
        a_arti = m.addAction("+  Taşıma yapıldı")
        a_bos = m.addAction("Temizle")
        sec = m.exec(self.grid.horizontalHeader().mapToGlobal(pos))
        deger = {a_eksi: EKSI, a_arti: ARTI, a_bos: None}.get(sec, "yok")
        if deger != "yok":
            self._toplu([(r, g, deger) for r in range(len(self.araclar))])

    def _sorumlu_ac(self):
        if SorumluTasitlarDialog(self).exec():
            self.sorumlu_degisti.emit()

    # ---------- rapor ----------
    def _cizici(self):
        """Rapor çizicisini döndürür; rehber sekmesinde hiç rehber girilmemişse None."""
        veri = rapor_verisi(self.donem.yil(), self.donem.ay(), self.tur, self.grup)
        if self.rehber and not veri["araclar"]:
            QMessageBox.information(self, "Rehber Personel",
                                    "Rapora yazdırılacak taşıt yok.\nEn az bir taşıt için Rehber Personel Adı Soyadı girin.")
            return None
        return TakipCizici(veri)

    def _onizle(self):
        c = self._cizici()
        if not c:
            return
        d = QDialog(self)
        d.setWindowTitle("Takip Çizelgesi Önizleme")
        d.resize(1150, 820)
        l = QVBoxLayout(d)
        alan = OnizlemeAlani()
        l.addWidget(alan)
        alan.goster([c.resim(i, dpi=130) for i in range(len(c.sayfalar))])
        d.exec()

    def _pdf(self):
        c = self._cizici()
        if not c:
            return
        onek = ("Ozel_Egitim_" if self.grup == "ozel" else "") + (
            "Rehber_Personel_Takip_Cizelgesi" if self.rehber else "Tasima_Takip_Cizelgesi")
        ad = f"{onek}_{self.donem.ay_adi()}_{self.donem.yil()}.pdf"
        yol, _ = QFileDialog.getSaveFileName(self, "PDF Olarak Kaydet", guvenli_dosya_adi(ad), "PDF Dosyası (*.pdf)")
        if not yol:
            return
        try:
            printer = QPrinter(QPrinter.HighResolution)
            printer.setOutputFormat(QPrinter.PdfFormat)
            printer.setOutputFileName(yol)
            a4_yatay_printer(printer)
            c.yazdir(printer)
            QMessageBox.information(self, "Başarılı", f"PDF kaydedildi:\n{yol}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"PDF kaydedilirken hata oluştu:\n{e}")

    def _yazdir(self):
        c = self._cizici()
        if not c:
            return
        try:
            printer = QPrinter(QPrinter.HighResolution)
            a4_yatay_printer(printer)
            dlg = QPrintDialog(printer, self)
            dlg.setWindowTitle("Takip Çizelgesini Yazdır")
            if dlg.exec() == QPrintDialog.Accepted:
                c.yazdir(printer)
        except Exception as e:
            QMessageBox.critical(self, "Yazdırma Hatası", f"Yazdırma başlatılamadı:\n{e}")


class NormalTakipPage(QWidget):
    """Aylık Taşıma Takibi › Normal Taşıma: özel eğitim dışındaki sorumlu taşıtlar (rehber personel yok)."""

    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 8, 24, 20)
        self.sekme = TakipSekmesi("sofor", "normal")
        lay.addWidget(self.sekme)
        self.sekme.sorumlu_degisti.connect(self.sekme.yukle)


class OzelEgitimTakipPage(QWidget):
    """Aylık Taşıma Takibi › Özel Eğitim Taşıma: 'Taşıt Şoförü' ve 'Rehber Personel' sekmeleri."""

    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 8, 24, 20)

        self.sofor = TakipSekmesi("sofor", "ozel")
        self.rehber = TakipSekmesi("rehber", "ozel")
        self.tabs = QTabWidget()
        self.tabs.addTab(self.sofor, "Taşıt Şoförü")
        self.tabs.addTab(self.rehber, "Rehber Personel")
        lay.addWidget(self.tabs)

        # İki sekmede seçili ay aynı kalsın
        self.sofor.donem.degisti.connect(self.rehber.donem.ayarla)
        self.rehber.donem.degisti.connect(self.sofor.donem.ayarla)
        # Sorumlu taşıt listesi değişince sekmeler yenilensin
        for sekme in (self.sofor, self.rehber):
            sekme.sorumlu_degisti.connect(self._yenile)
        self.tabs.currentChanged.connect(lambda _: self._yenile())

    def _yenile(self):
        self.tabs.currentWidget().yukle()
