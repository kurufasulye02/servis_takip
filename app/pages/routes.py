# app/pages/routes.py

import sqlite3
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QTableWidget, QTableWidgetItem, QFileDialog, QMessageBox, 
    QHeaderView, QAbstractItemView, QLineEdit, 
    QGroupBox, QLabel, QGridLayout
)
from PySide6.QtCore import Qt
from app.theme import COLORS, BTN_PRIMARY, BTN_ACCENT, BTN_DANGER, BTN_ORANGE, BTN_GRAY
from app.importer import ExcelImporter
from app.database import get_connection

class RoutesPage(QWidget):
    def __init__(self):
        super().__init__()
        self.importer = ExcelImporter()
        self.selected_guzergah_id = None
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(16)

        # ==================== YARDIM METNİ ====================
        help_box = QGroupBox("Bilgilendirme ve Yükleme Kuralları")
        help_box.setStyleSheet("""
            QGroupBox {
                font-weight: bold; border: 1px solid #CBD5E0; border-radius: 8px;
                margin-top: 10px; background-color: #F8FAFC;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; color: #2D3748; }
        """)
        help_layout = QVBoxLayout(help_box)
        help_layout.setContentsMargins(15, 20, 15, 15)
        
        help_text = QLabel("""
        <ul>
            <li><b>MEBBİS Kullanıcıları:</b> MEBBİS ana ekrandan giriş yaparak <i>Taşımalı Öğrenci Modülü / Çatı yazılıma geçiş yapmak için tıklayınız</i> butonu ile ilgili modülde <b>Servise Yerleştirilen Öğrenciler</b> sekmesinden <i>Excel Dışa Aktar</i> butonu ile alabileceğiniz <b>"ogrenci-raporu.xlsx"</b> dosyasını yükleyerek güzergah bilgilerini <i>Excel'den Güzergah Yükle</i> butonu ile otomatik olarak yükleyebilirsiniz.</li>
            <li><b>Henüz bu işlemi yapmadıysanız:</b> <i>Boş Şablon İndir</i> butonuna tıklayarak bilgisayarınıza indireceğiniz dosyaya güzergah isimlerini yazarak <i>Excel'den Güzergah Yükle</i> butonunu kullanarak otomatik olarak yükleyebilirsiniz.</li>
        </ul>
        """)
        help_text.setWordWrap(True)
        help_text.setStyleSheet("color: #4A5568; font-size: 13px;")
        help_layout.addWidget(help_text)
        
        main_layout.addWidget(help_box)

        # ==================== BUTONLAR VE FORM ====================
        top_layout = QVBoxLayout()
        
        btn_top_layout = QHBoxLayout()
        
        self.btn_yukle = QPushButton("📥 Excel'den Güzergah Yükle")
        self.btn_yukle.setStyleSheet(BTN_ACCENT)
        self.btn_yukle.clicked.connect(self._excel_yukle)
        
        self.btn_sablon = QPushButton("📄 Boş Şablon İndir")
        self.btn_sablon.setStyleSheet(BTN_GRAY)
        self.btn_sablon.clicked.connect(self._sablon_indir)
        
        self.btn_toplu_sil = QPushButton("🗑️ İşaretlileri Sil")
        self.btn_toplu_sil.setStyleSheet(BTN_ORANGE)
        self.btn_toplu_sil.clicked.connect(self._toplu_sil)

        self.btn_tumunu_sil = QPushButton("🔥 Tümünü Sil")
        self.btn_tumunu_sil.setStyleSheet(BTN_DANGER)
        self.btn_tumunu_sil.clicked.connect(self._tumunu_sil)
        
        btn_top_layout.addWidget(self.btn_yukle)
        btn_top_layout.addWidget(self.btn_sablon)
        btn_top_layout.addStretch() 
        btn_top_layout.addWidget(self.btn_toplu_sil)
        btn_top_layout.addWidget(self.btn_tumunu_sil)
        
        top_layout.addLayout(btn_top_layout)

        form_group = QGroupBox("Güzergah Ekle veya Güncelle (Kod opsiyoneldir)")
        form_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold; border: 1px solid #E2E8F0; border-radius: 8px;
                margin-top: 10px; background-color: white;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }
        """)
        
        form_layout = QGridLayout(form_group)
        form_layout.setSpacing(10)
        form_layout.setContentsMargins(15, 25, 15, 15)

        line_style = "padding: 6px; border: 1px solid #CBD5E0; border-radius: 4px; background-color: white;"

        self.input_kod = QLineEdit()
        self.input_kod.setPlaceholderText("Örn: 3043096 (Zorunlu değil)")
        self.input_kod.setStyleSheet(line_style)
        
        self.input_ad = QLineEdit()
        self.input_ad.setPlaceholderText("Örn: ALAOĞLU-GÜNEYÖREN-KÜRTOĞLU")
        self.input_ad.setStyleSheet(line_style)

        form_layout.addWidget(QLabel("Güzergah Kodu:"), 0, 0)
        form_layout.addWidget(self.input_kod, 0, 1)
        form_layout.addWidget(QLabel("Güzergah Adı:"), 0, 2)
        form_layout.addWidget(self.input_ad, 0, 3)

        btn_layout = QHBoxLayout()
        self.btn_kaydet = QPushButton("➕ Yeni Ekle")
        self.btn_kaydet.setStyleSheet(BTN_ACCENT)
        self.btn_kaydet.clicked.connect(self._kaydet)

        self.btn_guncelle = QPushButton("💾 Güncelle")
        self.btn_guncelle.setStyleSheet(BTN_PRIMARY)
        self.btn_guncelle.clicked.connect(self._guncelle)
        self.btn_guncelle.setVisible(False)

        self.btn_sil = QPushButton("🗑️ Tekli Sil")
        self.btn_sil.setStyleSheet(BTN_DANGER)
        self.btn_sil.clicked.connect(self._sil)
        self.btn_sil.setVisible(False)

        self.btn_temizle = QPushButton("Temizle")
        self.btn_temizle.setStyleSheet(BTN_GRAY)
        self.btn_temizle.clicked.connect(self._temizle_form)

        btn_layout.addWidget(self.btn_kaydet)
        btn_layout.addWidget(self.btn_guncelle)
        btn_layout.addWidget(self.btn_sil)
        btn_layout.addWidget(self.btn_temizle)
        
        form_layout.addLayout(btn_layout, 0, 4, 1, 1)
        top_layout.addWidget(form_group)
        main_layout.addLayout(top_layout)

        # ==================== TABLO ====================
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "Seç", "Güzergah Kodu", "Güzergah Adı", "Öğrenci Sayısı", "Araç Sayısı", "Özel Eğitim"
        ])
        
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self.table.itemChanged.connect(self._ozel_egitim_degisti)
        
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.itemSelectionChanged.connect(self._on_row_selected)
        
        self.table.setStyleSheet("""
            QTableWidget { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; }
            QHeaderView::section { background-color: #F8FAFC; padding: 8px; border: none; border-bottom: 1px solid #E2E8F0; font-weight: bold; color: #475569; }
        """)
        
        main_layout.addWidget(self.table, 1)
        self.load_data()

    def showEvent(self, event):
        super().showEvent(event)
        self.load_data()

    def load_data(self):
        self.table.blockSignals(True)
        self.table.setRowCount(0)
        conn = get_connection()
        cursor = conn.cursor()
        
        query = """
            SELECT 
                g.id, g.guzergah_kodu, g.guzergah_adi, COALESCE(g.ozel_egitim, 0) AS ozel_egitim,
                (SELECT COUNT(*) FROM Ogrenciler o WHERE o.guzergah_id = g.id) as ogr_sayisi,
                (SELECT COUNT(*) FROM Araclar a WHERE a.guzergah_id = g.id) as arac_sayisi
            FROM Guzergahlar g
            ORDER BY g.guzergah_adi
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        
        for row_idx, row in enumerate(rows):
            self.table.insertRow(row_idx)
            
            self.table.setVerticalHeaderItem(row_idx, QTableWidgetItem(str(row_idx + 1)))
            
            check_item = QTableWidgetItem()
            check_item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            check_item.setCheckState(Qt.Unchecked)
            self.table.setItem(row_idx, 0, check_item)
            
            self.table.setItem(row_idx, 1, QTableWidgetItem(str(row['guzergah_kodu'] or "")))
            
            item_ad = QTableWidgetItem(str(row['guzergah_adi'] or ""))
            item_ad.setData(Qt.UserRole, row['id'])
            self.table.setItem(row_idx, 2, item_ad)
            
            self.table.setItem(row_idx, 3, QTableWidgetItem(str(row['ogr_sayisi'])))
            self.table.setItem(row_idx, 4, QTableWidgetItem(str(row['arac_sayisi'])))

            ozel = QTableWidgetItem()
            ozel.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            ozel.setCheckState(Qt.Checked if row['ozel_egitim'] else Qt.Unchecked)
            ozel.setToolTip("İşaretlenirse bu güzergah Aylık Taşıma Takibi'nde 'Özel Eğitim Taşıma' bölümünde izlenir")
            self.table.setItem(row_idx, 5, ozel)
            
        conn.close()
        self.table.blockSignals(False)

    def _ozel_egitim_degisti(self, item):
        if item.column() != 5:
            return
        g_id = self.table.item(item.row(), 2).data(Qt.UserRole)
        conn = get_connection()
        conn.execute("UPDATE Guzergahlar SET ozel_egitim = ? WHERE id = ?",
                     (1 if item.checkState() == Qt.Checked else 0, g_id))
        conn.commit()
        conn.close()

    def _on_row_selected(self):
        selected = self.table.selectedItems()
        if not selected: return
        
        row = selected[0].row()
        self.selected_guzergah_id = self.table.item(row, 2).data(Qt.UserRole)
        self.input_kod.setText(self.table.item(row, 1).text())
        self.input_ad.setText(self.table.item(row, 2).text())

        self.btn_kaydet.setVisible(False)
        self.btn_guncelle.setVisible(True)
        self.btn_sil.setVisible(True)

    def _temizle_form(self):
        self.selected_guzergah_id = None
        self.input_kod.clear()
        self.input_ad.clear()
        self.btn_kaydet.setVisible(True)
        self.btn_guncelle.setVisible(False)
        self.btn_sil.setVisible(False)
        self.table.clearSelection()

    def _kaydet(self):
        ad = self.input_ad.text().strip().upper()
        if not ad:
            QMessageBox.warning(self, "Uyarı", "Güzergah Adı zorunludur.")
            return

        conn = get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("INSERT INTO Guzergahlar (guzergah_kodu, guzergah_adi) VALUES (?, ?)", 
                           (self.input_kod.text().strip(), ad))
            conn.commit()
            self._temizle_form()
            self.load_data()
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "Hata", "Bu güzergah adı zaten sistemde kayıtlı.")
        finally:
            conn.close()

    def _guncelle(self):
        if not self.selected_guzergah_id: return
        ad = self.input_ad.text().strip().upper()
        
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE Guzergahlar SET guzergah_kodu = ?, guzergah_adi = ? WHERE id = ?", 
                           (self.input_kod.text().strip(), ad, self.selected_guzergah_id))
            conn.commit()
            self._temizle_form()
            self.load_data()
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "Hata", "Bu güzergah adı başka bir kayıtta mevcut.")
        finally:
            conn.close()

    def _sil(self):
        if not self.selected_guzergah_id: return
        
        cevap = QMessageBox.question(self, "Emin misiniz?", 
            "Bu güzergahı silmek istediğinize emin misiniz?\n(Bu güzergaha bağlı öğrencilerin güzergah bilgisi boşaltılacaktır.)", 
            QMessageBox.Yes | QMessageBox.No)
            
        if cevap == QMessageBox.Yes:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE Ogrenciler SET guzergah_id = NULL WHERE guzergah_id = ?", (self.selected_guzergah_id,))
            cursor.execute("UPDATE Araclar SET guzergah_id = NULL WHERE guzergah_id = ?", (self.selected_guzergah_id,))
            cursor.execute("DELETE FROM Guzergahlar WHERE id = ?", (self.selected_guzergah_id,))
            conn.commit()
            conn.close()
            self._temizle_form()
            self.load_data()

    def _toplu_sil(self):
        to_delete_ids = []
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0) 
            if item and item.checkState() == Qt.Checked:
                g_id = self.table.item(row, 2).data(Qt.UserRole)
                to_delete_ids.append(g_id)

        if not to_delete_ids:
            QMessageBox.warning(self, "Uyarı", "Lütfen silmek için tablodan en az bir güzergah işaretleyin.")
            return

        cevap = QMessageBox.question(self, "Emin misiniz?", 
            f"İşaretlediğiniz {len(to_delete_ids)} güzergahı silmek istediğinize emin misiniz?\nBağlı öğrencilerin güzergah bilgisi boşaltılacaktır.", 
            QMessageBox.Yes | QMessageBox.No)
            
        if cevap == QMessageBox.Yes:
            conn = get_connection()
            cursor = conn.cursor()
            for g_id in to_delete_ids:
                cursor.execute("UPDATE Ogrenciler SET guzergah_id = NULL WHERE guzergah_id = ?", (g_id,))
                cursor.execute("UPDATE Araclar SET guzergah_id = NULL WHERE guzergah_id = ?", (g_id,))
                cursor.execute("DELETE FROM Guzergahlar WHERE id = ?", (g_id,))
            conn.commit()
            conn.close()
            self._temizle_form()
            self.load_data()

    def _tumunu_sil(self):
        cevap = QMessageBox.question(self, "DİKKAT! Tümünü Sil", 
            "Sistemdeki TÜM güzergahları silmek üzeresiniz. Bu işlem geri alınamaz. Onaylıyor musunuz?", 
            QMessageBox.Yes | QMessageBox.No)
            
        if cevap == QMessageBox.Yes:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE Ogrenciler SET guzergah_id = NULL")
            cursor.execute("UPDATE Araclar SET guzergah_id = NULL")
            cursor.execute("DELETE FROM Guzergahlar")
            conn.commit()
            conn.close()
            self._temizle_form()
            self.load_data()

    def _excel_yukle(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Güzergah Excel Dosyası Seç", "", "Excel Dosyası (*.xlsx)")
        if file_path:
            basarili, mesaj = self.importer.import_guzergahlar(file_path)
            if basarili:
                QMessageBox.information(self, "Başarılı", mesaj)
                self.load_data()
            else:
                QMessageBox.critical(self, "Hata", mesaj)

    def _sablon_indir(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Şablonu Kaydet", "Guzergah_Sablonu.xlsx", "Excel Dosyası (*.xlsx)")
        if file_path:
            basarili, mesaj = self.importer.export_guzergah_sablonu(file_path)
            if basarili:
                QMessageBox.information(self, "Başarılı", "Şablon başarıyla kaydedildi.")
            else:
                QMessageBox.critical(self, "Hata", mesaj)