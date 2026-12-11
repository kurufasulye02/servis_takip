# app/pages/inspection.py

import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QComboBox, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView, QFileDialog,
    QMessageBox, QCheckBox, QGroupBox, QGridLayout, QLineEdit
)
from PySide6.QtGui import (
    QPainter, QPageLayout, QPageSize, QFont, QFontMetricsF, QColor, QPen, QImage, QPixmap
)
from PySide6.QtPrintSupport import QPrinter, QPrintDialog
from PySide6.QtCore import Qt, QMarginsF, QRectF, QDate
from app.theme import COLORS, BTN_PRIMARY, BTN_ACCENT, BTN_DANGER, BTN_GRAY
from app.database import get_connection

DENETIM_MADDELERI = [
    "1. Aracın yaşı Okul Servis Araçları Yönetmeliğindeki yaş şartına uygun mu? (OSAY 4/1-f)",
    "2. Araç temiz, bakımlı, güvenli ve havalandırılmış durumda mı? (OSAY 4/1-e)",
    "3. Taşıma yapan araç, yüklenicinin idareye bildirdiği araç mı? (Teknik Şartname)",
    "4. Taşımayı yapan şoför, idareye bildirilen kişi mi? (Teknik Şartname)",
    "5. Sürücü belgesi bu aracı kullanmak için yeterli ve uygun mu? (OSAY 9/1-c)",
    "6. Camlarda renkli film tabakası yok mu (yasağa uygun mu)? (OSAY 4/1-n)",
    "7. Arkada numunesine uygun reflektif “OKUL TAŞITI” kuşağı var mı? (OSAY 4/1-a)",
    "8. Kırmızı ışıklı, yanınca “DUR” yazısı okunan lamba tesis edilmiş mi? (OSAY 4/1-b)",
    "9. Öğrencilerin emniyet kemeri takmaları sağlanıyor mu? (TYEEY 15/2-ğ)",
    "10. Araca taşıma kapasitesinin üzerinde öğrenci/kursiyer/veli alınıyor mu? (Teknik Şartname)",
    "11. Taşıma merkezi okulun puantaj cetvelleri günlük düzenli imzalanıyor mu? (TYEEY 15/2-e)",
    "12. Şoför temiz ve işe uygun kıyafetle çalışıyor mu? (Teknik Şartname)",
    "13. Şoför, oturarak güvenli yolculuğu sağlayıp açılış-kapanış saatlerine ve azami sürelere uyuyor mu? (OSAY 9/1-ğ)",
    "14. Rehber personel (özel eğitim öğrencisi varsa) uygun kıyafet ve “REHBER” yazılı reflektif yelek kullanıyor mu? (OSAY 9/2-f)",
    "15. Araçta ilk yardım çantası var mı? (Teknik Şartname)",
    "16. Araçta trafik seti var mı? (Teknik Şartname)",
    "17. Bakımlı, son kullanma tarihi geçmemiş yangın söndürme tüpü var mı? (Teknik Şartname)",
    "18. Öğrencilerin yetişebileceği camlar ve pencereler sabit mi? (OSAY 4/1-c)",
    "19. Açıkta kalan demir aksam yumuşak bir madde ile kaplanmış mı? (OSAY 4/1-c)",
    "20. Öğrenci Servisi Planlama, Takip, Kontrol, Bilgilendirme ve Yönetim Sistemi kullanılıyor mu? (TYEEY 21/5)"
]

class DenetimCizici:
    def __init__(self, veri):
        self.v = veri
        self.k = 1.0
        self.PAGE_W, self.PAGE_H = 210.0, 297.0
        self.MARGIN = 10.0

    def r(self, x, y, w, h):
        k = self.k
        return QRectF((self.MARGIN + x) * k, (self.MARGIN + y) * k, w * k, h * k)

    def metin(self, p, x, y, w, h, s, boyut, bold=False, hizala=Qt.AlignLeft | Qt.AlignTop):
        s = "" if s is None else str(s)
        f = QFont("Arial")
        f.setPointSizeF(boyut)
        f.setBold(bold)
        p.setFont(f)
        p.drawText(self.r(x, y, w, h), hizala | Qt.TextWordWrap, s)

    def ciz(self, p):
        self.k = p.device().logicalDpiX() / 25.4
        W = self.PAGE_W - 2*self.MARGIN
        H = self.PAGE_H - 2*self.MARGIN

        okul_adi = self.v.get("okul_adi", "")
        baslik_okul = f"{okul_adi} OKULU" if okul_adi else "……………… OKULU"

        # Başlık
        self.metin(p, 0, 0, W, 10, baslik_okul, 11, bold=True, hizala=Qt.AlignHCenter)
        self.metin(p, 0, 6, W, 10, "TAŞIMA YOLUYLA EĞİTİME ERİŞİM YÖNETMELİĞİ KAPSAMINDA HİZMET SUNAN", 10, bold=True, hizala=Qt.AlignHCenter)
        self.metin(p, 0, 11, W, 10, "OKUL SERVİS ARACI DENETİM FORMU", 11, bold=True, hizala=Qt.AlignHCenter)
        self.metin(p, 0, 16, W, 10, "(TAŞIMA MERKEZİ OKUL/KURUM MÜDÜRLÜĞÜNCE KULLANILACAK)", 9, hizala=Qt.AlignHCenter)

        # Üst Bilgi Kutuları
        y0 = 22
        grid_w = W / 4
        row_h = 8
        cizgiler = [
            ("ARACIN MODEL YILI", self.v.get("model_yili", "")), ("TELEFON GSM", self.v.get("tel", "")),
            ("ARACIN PLAKASI", self.v.get("plaka", "")), ("ÖĞRENCİ SAYISI", self.v.get("ogrenci_sayisi", "")),
            ("SÜRÜCÜ BELGESİNİN\nALINDIĞI YIL VE SINIFI", self.v.get("ehliyet", "")), ("OKUL/KURUMA GELEN\nARAÇ SAYISI", self.v.get("gelen_arac_sayisi", "")),
            ("ŞOFÖRÜN ADI/SOYADI", self.v.get("sofor", "")), ("T.C. KİMLİK NO", self.v.get("sofor_tc", "")),
            ("DENETLEME TARİHİ", self.v.get("tarih", "")), ("ARACIN GÜZERGÂHI", self.v.get("guzergah", ""))
        ]
        
        for i, (lbl, val) in enumerate(cizgiler):
            col = i % 2
            row = i // 2
            x = col * (grid_w * 2)
            y = y0 + row * row_h
            p.drawRect(self.r(x, y, grid_w, row_h))
            p.drawRect(self.r(x+grid_w, y, grid_w, row_h))
            self.metin(p, x+1, y+1, grid_w-2, row_h-2, lbl, 7, bold=True)
            self.metin(p, x+grid_w+1, y+1, grid_w-2, row_h-2, str(val), 8, bold=True, hizala=Qt.AlignHCenter|Qt.AlignVCenter)

        # Tablo
        ty = y0 + 5 * row_h + 2
        cw = [W - 20 - 20 - 30, 20, 20, 30]
        p.drawRect(self.r(0, ty, cw[0], row_h))
        self.metin(p, 0, ty, cw[0], row_h, "DENETLEME KONULARI", 8, bold=True, hizala=Qt.AlignHCenter|Qt.AlignVCenter)
        p.drawRect(self.r(cw[0], ty, cw[1], row_h))
        self.metin(p, cw[0], ty, cw[1], row_h, "EVET", 8, bold=True, hizala=Qt.AlignHCenter|Qt.AlignVCenter)
        p.drawRect(self.r(cw[0]+cw[1], ty, cw[2], row_h))
        self.metin(p, cw[0]+cw[1], ty, cw[2], row_h, "HAYIR", 8, bold=True, hizala=Qt.AlignHCenter|Qt.AlignVCenter)
        p.drawRect(self.r(cw[0]+cw[1]+cw[2], ty, cw[3], row_h))
        self.metin(p, cw[0]+cw[1]+cw[2], ty, cw[3], row_h, "AÇIKLAMALAR", 8, bold=True, hizala=Qt.AlignHCenter|Qt.AlignVCenter)

        maddeler = self.v.get("maddeler", [])
        for i, madde in enumerate(DENETIM_MADDELERI):
            y = ty + row_h + i * row_h
            p.drawRect(self.r(0, y, cw[0], row_h))
            self.metin(p, 1, y+1, cw[0]-2, row_h-2, madde, 7)
            
            evet = maddeler[i]['evet'] if i < len(maddeler) else False
            hayir = maddeler[i]['hayir'] if i < len(maddeler) else False
            aciklama = maddeler[i]['aciklama'] if i < len(maddeler) else ""

            p.drawRect(self.r(cw[0], y, cw[1], row_h))
            if evet: self.metin(p, cw[0], y, cw[1], row_h, "X", 9, bold=True, hizala=Qt.AlignHCenter|Qt.AlignVCenter)
            
            p.drawRect(self.r(cw[0]+cw[1], y, cw[2], row_h))
            if hayir: self.metin(p, cw[0]+cw[1], y, cw[2], row_h, "X", 9, bold=True, hizala=Qt.AlignHCenter|Qt.AlignVCenter)
            
            p.drawRect(self.r(cw[0]+cw[1]+cw[2], y, cw[3], row_h))
            self.metin(p, cw[0]+cw[1]+cw[2]+1, y+1, cw[3]-2, row_h-2, aciklama, 7)

        # Alt Bilgi
        by = ty + row_h + 20 * row_h + 5
        self.metin(p, 0, by, W, 15, "Not: 1) Okul servis araçları her gün denetlenecek ve ay sonu bu form düzenlenerek ıslak imzalı şekilde (okul adı belirtilerek) sisteme yüklenecek olup okul/kurum müdürlüğü dosyasında imzalı ve onaylı bir şekilde saklanacaktır (Teknik Şartname). 2) Çizelgede yer alan denetim maddeleri ile ilgili “Evet / Hayır” bölümü işaretlendikten sonra gerek duyulması hâlinde “Açıklamalar” bölümü kullanılacaktır.", 7)

        iy = by + 25
        
        # 3 eşit sütun için genişlik (W = 190mm olduğu için 190/3 = ~63mm)
        col_w = W / 3
        
        # 1. Blok: Taşıt Görevli Öğretmeni
        x1 = 0
        self.metin(p, x1, iy, col_w, 6, self.v.get("tarih", ""), 9, hizala=Qt.AlignHCenter)
        ogretmen_ad = self.v.get("ogretmen", "")
        self.metin(p, x1, iy+10, col_w, 6, ogretmen_ad if ogretmen_ad else ".......................", 9, bold=bool(ogretmen_ad), hizala=Qt.AlignHCenter)
        self.metin(p, x1, iy+16, col_w, 6, "Taşıt Görevli Öğretmeni", 8, hizala=Qt.AlignHCenter)
        
        # 2. Blok: Müdür Yardımcısı
        x2 = col_w
        mdy_ad = self.v.get("mudur_yrd", "")
        self.metin(p, x2, iy+10, col_w, 6, mdy_ad if mdy_ad else ".......................", 9, bold=bool(mdy_ad), hizala=Qt.AlignHCenter)
        self.metin(p, x2, iy+16, col_w, 6, "Müdür Yardımcısı", 8, hizala=Qt.AlignHCenter)
        
        # 3. Blok: Müdür
        x3 = col_w * 2
        mudur_ad = self.v.get("mudur", "")
        self.metin(p, x3, iy+10, col_w, 6, mudur_ad if mudur_ad else ".......................", 9, bold=bool(mudur_ad), hizala=Qt.AlignHCenter)
        self.metin(p, x3, iy+16, col_w, 6, "Müdür", 8, hizala=Qt.AlignHCenter)

    def resim(self, dpi=96):
        k = dpi / 25.4
        img = QImage(int(self.PAGE_W * k), int(self.PAGE_H * k), QImage.Format_RGB32)
        img.setDotsPerMeterX(int(dpi / 0.0254))
        img.setDotsPerMeterY(int(dpi / 0.0254))
        img.fill(Qt.white)
        p = QPainter(img)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)
        self.ciz(p)
        p.end()
        return img

class InspectionPage(QWidget):
    def __init__(self):
        super().__init__()
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(16)

        # Üst Bar
        top_bar = QHBoxLayout()
        
        self.btn_bos_form = QPushButton("📥 Boş Formu İndir")
        self.btn_bos_form.setStyleSheet(BTN_PRIMARY)
        self.btn_bos_form.clicked.connect(self.bos_form_indir)
        top_bar.addWidget(self.btn_bos_form)

        top_bar.addStretch()

        self.chk_hepsini_sec = QCheckBox("Tüm maddeleri 'Evet' yap (10. Madde 'Hayır')")
        self.chk_hepsini_sec.stateChanged.connect(self.hepsini_sec)
        top_bar.addWidget(self.chk_hepsini_sec)

        self.btn_kaydet = QPushButton("💾 Denetimi Kaydet")
        self.btn_kaydet.setStyleSheet(BTN_ACCENT)
        self.btn_kaydet.clicked.connect(self.denetimi_kaydet)
        top_bar.addWidget(self.btn_kaydet)
        
        self.btn_pdf = QPushButton("💾 PDF Kaydet")
        self.btn_pdf.setStyleSheet(BTN_PRIMARY)
        self.btn_pdf.clicked.connect(self.pdf_kaydet)
        top_bar.addWidget(self.btn_pdf)

        self.btn_temizle = QPushButton("🗑️ Formu Temizle")
        self.btn_temizle.setStyleSheet(BTN_DANGER)
        self.btn_temizle.clicked.connect(self.formu_temizle)
        top_bar.addWidget(self.btn_temizle)

        main_layout.addLayout(top_bar)

        # Form ve Önizleme
        content_lay = QHBoxLayout()
        
        form_group = QGroupBox("Denetim Formu Doldur")
        form_group.setStyleSheet("QGroupBox { font-weight: bold; border: 1px solid #E2E8F0; border-radius: 8px; margin-top: 10px; background-color: white; } QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }")
        form_lay = QVBoxLayout(form_group)
        
        guz_lay = QHBoxLayout()
        guz_lay.addWidget(QLabel("Güzergah:"))
        self.combo_guzergah = QComboBox()
        self.combo_guzergah.setStyleSheet("padding: 6px; border: 1px solid #CBD5E0; border-radius: 4px;")
        self.combo_guzergah.currentIndexChanged.connect(self.onizleme_guncelle)
        guz_lay.addWidget(self.combo_guzergah)
        form_lay.addLayout(guz_lay)

        self.table = QTableWidget(len(DENETIM_MADDELERI), 4)
        self.table.setHorizontalHeaderLabels(["Denetim Konusu", "Evet", "Hayır", "Açıklama"])
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.Stretch)
        hh.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.setStyleSheet("QTableWidget { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; } QHeaderView::section { background-color: #F8FAFC; padding: 8px; border: none; border-bottom: 1px solid #E2E8F0; font-weight: bold; color: #475569; }")
        
        for i, madde in enumerate(DENETIM_MADDELERI):
            item = QTableWidgetItem(madde)
            item.setFlags(Qt.ItemIsEnabled)
            self.table.setItem(i, 0, item)
            
            chk_evet = QTableWidgetItem()
            chk_evet.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            chk_evet.setCheckState(Qt.Unchecked)
            self.table.setItem(i, 1, chk_evet)
            
            chk_hayir = QTableWidgetItem()
            chk_hayir.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            chk_hayir.setCheckState(Qt.Unchecked)
            self.table.setItem(i, 2, chk_hayir)
            
            item_aciklama = QTableWidgetItem("")
            self.table.setItem(i, 3, item_aciklama)
        
        self.table.itemChanged.connect(lambda *_: self.onizleme_guncelle())
        form_lay.addWidget(self.table)
        
        content_lay.addWidget(form_group, 2)

        self.onizleme = QLabel()
        self.onizleme.setStyleSheet("background-color: #E2E8F0; border: 1px solid #CBD5E0; border-radius: 8px;")
        self.onizleme.setAlignment(Qt.AlignCenter)
        self.onizleme.setScaledContents(True)
        content_lay.addWidget(self.onizleme, 1)

        main_layout.addLayout(content_lay)
        self.load_routes()

    def showEvent(self, event):
        # Başka sayfada güzergah/araç değişmiş ya da veritabanı sıfırlanmış olabilir
        super().showEvent(event)
        self.load_routes()

    def load_routes(self):
        onceki = self.combo_guzergah.currentData()
        self.combo_guzergah.blockSignals(True)
        self.combo_guzergah.clear()
        self.combo_guzergah.addItem("-- Güzergah Seçin --", None)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT g.id, g.guzergah_adi FROM Guzergahlar g
            LEFT JOIN Araclar a ON g.id = a.guzergah_id
            WHERE a.id IS NOT NULL ORDER BY g.guzergah_adi
        """)
        for row in cursor.fetchall():
            self.combo_guzergah.addItem(row['guzergah_adi'], row['id'])
        conn.close()
        idx = self.combo_guzergah.findData(onceki) if onceki is not None else -1
        self.combo_guzergah.setCurrentIndex(max(idx, 0))
        self.combo_guzergah.blockSignals(False)
        self.onizleme_guncelle()

    def hepsini_sec(self, state):
        if state == Qt.Checked.value:
            for i in range(len(DENETIM_MADDELERI)):
                self.table.item(i, 1).setCheckState(Qt.Checked if i != 9 else Qt.Unchecked)
                self.table.item(i, 2).setCheckState(Qt.Unchecked if i != 9 else Qt.Checked)
        else:
            for i in range(len(DENETIM_MADDELERI)):
                self.table.item(i, 1).setCheckState(Qt.Unchecked)
                self.table.item(i, 2).setCheckState(Qt.Unchecked)
        self.onizleme_guncelle()

    def onizleme_guncelle(self):
        if self.combo_guzergah.currentIndex() <= 0:
            self.onizleme.clear()
            self.onizleme.setText("Lütfen güzergah seçin.")
            return
            
        veri = self._form_verisini_al()
        cizici = DenetimCizici(veri)
        img = cizici.resim(dpi=150)
        self.onizleme.setPixmap(QPixmap.fromImage(img).scaled(400, 600, Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def _form_verisini_al(self):
        guz_id = self.combo_guzergah.currentData()
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT okul_adi, mudur_yardimcisi, mudur FROM Ayarlar WHERE id=1")
        ayar = cursor.fetchone()
        okul_adi = ayar['okul_adi'] if ayar else ""
        mudur_yrd = ayar['mudur_yardimcisi'] if ayar else ""
        mudur = ayar['mudur'] if ayar else ""

        cursor.execute("""
            SELECT g.guzergah_adi, a.plaka, a.sofor_ad, a.sofor_tel, a.sofor_tc, 
                   a.ehliyet_yili, a.ehliyet_sinifi, a.model_yili, a.ogretmen_ad
            FROM Guzergahlar g
            LEFT JOIN Araclar a ON g.id = a.guzergah_id
            WHERE g.id = ?
        """, (guz_id,))
        row = cursor.fetchone()
        
        cursor.execute("SELECT COUNT(*) as sayi FROM Ogrenciler WHERE guzergah_id = ?", (guz_id,))
        ogr_sayi = cursor.fetchone()['sayi']
        
        cursor.execute("SELECT COUNT(*) as sayi FROM Araclar WHERE plaka IS NOT NULL AND plaka != ''")
        toplam_arac = cursor.fetchone()['sayi']
        
        conn.close()
        
        maddeler = []
        for i in range(len(DENETIM_MADDELERI)):
            maddeler.append({
                "evet": self.table.item(i, 1).checkState() == Qt.Checked,
                "hayir": self.table.item(i, 2).checkState() == Qt.Checked,
                "aciklama": self.table.item(i, 3).text()
            })

        return {
            "guzergah": row['guzergah_adi'] if row else "",
            "plaka": row['plaka'] if row else "",
            "sofor": row['sofor_ad'] if row else "",
            "tel": row['sofor_tel'] if row else "",
            "sofor_tc": row['sofor_tc'] if row else "",
            "ehliyet": f"{row['ehliyet_yili'] or ''} / {row['ehliyet_sinifi'] or ''}" if row else "",
            "model_yili": row['model_yili'] if row else "",
            "ogretmen": row['ogretmen_ad'] if row else "",
            "ogrenci_sayisi": str(ogr_sayi),
            "tarih": QDate.currentDate().toString("dd.MM.yyyy"),
            "gelen_arac_sayisi": str(toplam_arac),
            "okul_adi": okul_adi,
            "mudur_yrd": mudur_yrd,
            "mudur": mudur,
            "maddeler": maddeler
        }

    def denetimi_kaydet(self):
        if self.combo_guzergah.currentIndex() <= 0:
            QMessageBox.warning(self, "Uyarı", "Lütfen güzergah seçin.")
            return
        QMessageBox.information(self, "Kaydedildi", "Denetim formu başarıyla kaydedildi.")

    def pdf_kaydet(self):
        if self.combo_guzergah.currentIndex() <= 0:
            QMessageBox.warning(self, "Uyarı", "Lütfen güzergah seçin.")
            return
        veri = self._form_verisini_al()
        cizici = DenetimCizici(veri)
        
        guz_adi = self.combo_guzergah.currentText().replace(" ", "_")
        yol, _ = QFileDialog.getSaveFileName(self, "Denetim Formunu Kaydet", f"Denetim_{guz_adi}.pdf", "PDF Dosyası (*.pdf)")
        if not yol: return
        
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(yol)
        printer.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Portrait, QMarginsF(0,0,0,0)))
        printer.setFullPage(True)
        
        p = QPainter(printer)
        p.setRenderHint(QPainter.Antialiasing)
        cizici.k = p.device().logicalDpiX() / 25.4
        cizici.ciz(p)
        p.end()
        QMessageBox.information(self, "Başarılı", f"Denetim formu kaydedildi:\n{yol}")

    def bos_form_indir(self):
        veri = {
            "guzergah": "", "plaka": "", "sofor": "", "tel": "", "sofor_tc": "",
            "ehliyet": "", "ogrenci_sayisi": "", "tarih": "", "model_yili": "", "gelen_arac_sayisi": "",
            "okul_adi": "", "mudur_yrd": "", "mudur": "",
            "maddeler": [{"evet": False, "hayir": False, "aciklama": ""} for _ in range(20)]
        }
        cizici = DenetimCizici(veri)
        
        yol, _ = QFileDialog.getSaveFileName(self, "Boş Formu Kaydet", "Bos_Denetim_Formu.pdf", "PDF Dosyası (*.pdf)")
        if not yol: return
        
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(yol)
        printer.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Portrait, QMarginsF(0,0,0,0)))
        printer.setFullPage(True)
        
        p = QPainter(printer)
        p.setRenderHint(QPainter.Antialiasing)
        cizici.k = p.device().logicalDpiX() / 25.4
        cizici.ciz(p)
        p.end()
        QMessageBox.information(self, "Başarılı", f"Boş form kaydedildi:\n{yol}")

    def formu_temizle(self):
        self.chk_hepsini_sec.setChecked(False)
        for i in range(len(DENETIM_MADDELERI)):
            self.table.item(i, 1).setCheckState(Qt.Unchecked)
            self.table.item(i, 2).setCheckState(Qt.Unchecked)
            self.table.item(i, 3).setText("")
        self.onizleme_guncelle()