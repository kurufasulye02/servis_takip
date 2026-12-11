# app/pages/vehicles.py

import sqlite3
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QTableWidget, QTableWidgetItem, QFileDialog, QMessageBox, 
    QHeaderView, QAbstractItemView, QFormLayout, QLineEdit, 
    QComboBox, QGroupBox, QLabel, QGridLayout
)
from PySide6.QtCore import Qt, QTimer
from app.theme import COLORS, BTN_PRIMARY, BTN_ACCENT, BTN_DANGER, BTN_ORANGE, BTN_GRAY
from app.importer import ExcelImporter
from app.database import get_connection

class VehiclesPage(QWidget):
    def __init__(self):
        super().__init__()
        self.importer = ExcelImporter()
        self.selected_arac_id = None
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(16)

        # ==================== ÜST KISIM ====================
        top_layout = QVBoxLayout()
        
        btn_top_layout = QHBoxLayout()
        
        self.btn_yukle = QPushButton("📥 Excel'den Araç Yükle")
        self.btn_yukle.setStyleSheet(BTN_ACCENT)
        self.btn_yukle.clicked.connect(self._excel_yukle)
        
        self.btn_sablon = QPushButton("📄 Şablon İndir")
        self.btn_sablon.setStyleSheet(BTN_GRAY)
        self.btn_sablon.clicked.connect(self._sablon_indir)
        
        self.btn_kaydet = QPushButton("➕ Ekle / Güncelle")
        self.btn_kaydet.setStyleSheet(BTN_ACCENT)
        self.btn_kaydet.clicked.connect(self._kaydet)

        self.btn_temizle = QPushButton("Temizle")
        self.btn_temizle.setStyleSheet(BTN_GRAY)
        self.btn_temizle.clicked.connect(self._temizle_form)

        self.btn_toplu_sil = QPushButton("🗑️ İşaretlileri Sil")
        self.btn_toplu_sil.setStyleSheet(BTN_ORANGE)
        self.btn_toplu_sil.clicked.connect(self._toplu_sil)

        self.btn_tumunu_sil = QPushButton("🔥 Tümünü Sil")
        self.btn_tumunu_sil.setStyleSheet(BTN_DANGER)
        self.btn_tumunu_sil.clicked.connect(self._tumunu_sil)
        
        btn_top_layout.addWidget(self.btn_yukle)
        btn_top_layout.addWidget(self.btn_sablon)
        btn_top_layout.addWidget(self.btn_kaydet)
        btn_top_layout.addWidget(self.btn_temizle)
        btn_top_layout.addStretch()
        btn_top_layout.addWidget(self.btn_toplu_sil)
        btn_top_layout.addWidget(self.btn_tumunu_sil)
        
        top_layout.addLayout(btn_top_layout)

        # Form Grubu
        form_group = QGroupBox("Araç / Şoför Ekle veya Güncelle")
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

        self.combo_guzergah = QComboBox()
        self.combo_guzergah.setStyleSheet(line_style)
        self.combo_guzergah.setEditable(False) 
        
        self.input_plaka = QLineEdit()
        self.input_plaka.setPlaceholderText("Örn: 74M2136")
        self.input_plaka.setStyleSheet(line_style)
        
        self.input_sofor = QLineEdit()
        self.input_sofor.setStyleSheet(line_style)
        
        self.input_tel = QLineEdit()
        self.input_tel.setStyleSheet(line_style)
        
        self.input_ogretmen = QLineEdit()
        self.input_ogretmen.setStyleSheet(line_style)

        self.input_tc = QLineEdit()
        self.input_tc.setPlaceholderText("Şoförün T.C. Kimlik No")
        self.input_tc.setStyleSheet(line_style)

        self.input_ehliyet_yili = QLineEdit()
        self.input_ehliyet_yili.setPlaceholderText("Örn: 2015")
        self.input_ehliyet_yili.setStyleSheet(line_style)

        self.input_ehliyet_sinifi = QLineEdit()
        self.input_ehliyet_sinifi.setPlaceholderText("Örn: E, B")
        self.input_ehliyet_sinifi.setStyleSheet(line_style)

        self.input_model_yili = QLineEdit()
        self.input_model_yili.setPlaceholderText("Örn: 2019")
        self.input_model_yili.setStyleSheet(line_style)

        # Yerleşim
        form_layout.addWidget(QLabel("Güzergah:"), 0, 0)
        form_layout.addWidget(self.combo_guzergah, 0, 1)
        form_layout.addWidget(QLabel("Plaka:"), 0, 2)
        form_layout.addWidget(self.input_plaka, 0, 3)
        form_layout.addWidget(QLabel("Şoför Adı:"), 0, 4)
        form_layout.addWidget(self.input_sofor, 0, 5)

        form_layout.addWidget(QLabel("Telefon:"), 1, 0)
        form_layout.addWidget(self.input_tel, 1, 1)
        form_layout.addWidget(QLabel("Görevli Öğretmen:"), 1, 2)
        form_layout.addWidget(self.input_ogretmen, 1, 3)
        form_layout.addWidget(QLabel("Şoför T.C.:"), 1, 4)
        form_layout.addWidget(self.input_tc, 1, 5)

        form_layout.addWidget(QLabel("Ehliyet Yılı:"), 2, 0)
        form_layout.addWidget(self.input_ehliyet_yili, 2, 1)
        form_layout.addWidget(QLabel("Ehliyet Sınıfı:"), 2, 2)
        form_layout.addWidget(self.input_ehliyet_sinifi, 2, 3)
        form_layout.addWidget(QLabel("Araç Model Yılı:"), 2, 4)
        form_layout.addWidget(self.input_model_yili, 2, 5)

        top_layout.addWidget(form_group)
        main_layout.addLayout(top_layout)

        # ==================== ALT KISIM (Tablo) ====================
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            "Seç", "Güzergah Kodu", "Güzergah Adı", "Plaka", "Şoför Adı", "Telefon", "Görevli Öğretmen", "Şoför TC", "Ehliyet (Yıl/Sınıf)", "Model Yılı"
        ])
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Interactive) 
        header.setStretchLastSection(False) 
        
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setWordWrap(False)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded) 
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

    def _format_cell(self, val):
        if val is None: return ""
        val_str = str(val)
        if val_str.endswith(".0"): return val_str[:-2]
        return val_str

    def load_data(self):
        try:
            self.table.setRowCount(0)
            self.combo_guzergah.clear()
            
            conn = get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT id, guzergah_adi FROM Guzergahlar ORDER BY guzergah_adi")
            for g in cursor.fetchall():
                self.combo_guzergah.addItem(g['guzergah_adi'], g['id'])

            query = """
                SELECT 
                    g.id as guzergah_id, g.guzergah_kodu, g.guzergah_adi,
                    a.id as arac_id, a.plaka, a.sofor_ad, a.sofor_tel, a.ogretmen_ad,
                    a.sofor_tc, a.ehliyet_yili, a.ehliyet_sinifi, a.model_yili
                FROM Guzergahlar g
                LEFT JOIN Araclar a ON g.id = a.guzergah_id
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
                item_ad.setData(Qt.UserRole, {"guzergah_id": row['guzergah_id'], "arac_id": row['arac_id']})
                self.table.setItem(row_idx, 2, item_ad)
                
                self.table.setItem(row_idx, 3, QTableWidgetItem(str(row['plaka'] or "")))
                self.table.setItem(row_idx, 4, QTableWidgetItem(str(row['sofor_ad'] or "")))
                self.table.setItem(row_idx, 5, QTableWidgetItem(self._format_cell(row['sofor_tel'])))
                self.table.setItem(row_idx, 6, QTableWidgetItem(str(row['ogretmen_ad'] or "")))
                self.table.setItem(row_idx, 7, QTableWidgetItem(str(row['sofor_tc'] or "")))
                
                ehliyet_metin = ""
                if row['ehliyet_yili'] or row['ehliyet_sinifi']:
                    ehliyet_metin = f"{row['ehliyet_yili'] or ''} / {row['ehliyet_sinifi'] or ''}"
                self.table.setItem(row_idx, 8, QTableWidgetItem(ehliyet_metin))
                self.table.setItem(row_idx, 9, QTableWidgetItem(str(row['model_yili'] or "")))
                
            conn.close()
            QTimer.singleShot(50, self._auto_resize_columns)
            
        except Exception as e:
            QMessageBox.critical(self, "Veritabanı Hatası", f"Veriler yüklenirken hata:\n{str(e)}")

    def _auto_resize_columns(self):
        self.table.resizeColumnsToContents()
        if self.table.columnWidth(2) > 350:
            self.table.setColumnWidth(2, 350)

    def _on_row_selected(self):
        selected = self.table.selectedItems()
        if not selected: return
        row = selected[0].row()
        
        data = self.table.item(row, 2).data(Qt.UserRole)
        self.selected_guzergah_id = data['guzergah_id']
        self.selected_arac_id = data['arac_id'] 
        
        guzergah_adi = self.table.item(row, 2).text()
        idx = self.combo_guzergah.findText(guzergah_adi)
        if idx >= 0:
            self.combo_guzergah.setCurrentIndex(idx)
            
        self.input_plaka.setText(self.table.item(row, 3).text())
        self.input_sofor.setText(self.table.item(row, 4).text())
        self.input_tel.setText(self.table.item(row, 5).text())
        self.input_ogretmen.setText(self.table.item(row, 6).text())
        self.input_tc.setText(self.table.item(row, 7).text())
        
        ehliyet_metin = self.table.item(row, 8).text()
        if " / " in ehliyet_metin:
            yil, sinif = ehliyet_metin.split(" / ", 1)
            self.input_ehliyet_yili.setText(yil)
            self.input_ehliyet_sinifi.setText(sinif)
        else:
            self.input_ehliyet_yili.clear()
            self.input_ehliyet_sinifi.clear()
            
        self.input_model_yili.setText(self.table.item(row, 9).text())

    def _temizle_form(self):
        self.selected_arac_id = None
        self.selected_guzergah_id = None
        self.input_plaka.clear()
        self.input_sofor.clear()
        self.input_tel.clear()
        self.input_ogretmen.clear()
        self.input_tc.clear()
        self.input_ehliyet_yili.clear()
        self.input_ehliyet_sinifi.clear()
        self.input_model_yili.clear()
        if self.combo_guzergah.count() > 0:
            self.combo_guzergah.setCurrentIndex(0)
            
        self.table.clearSelection()

    def _kaydet(self):
        if self.selected_arac_id:
            self._guncelle()
        else:
            if self.combo_guzergah.currentIndex() == -1:
                QMessageBox.warning(self, "Uyarı", "Lütfen bir güzergah seçin.")
                return
            g_id = self.combo_guzergah.currentData()
            
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO Araclar (guzergah_id, plaka, sofor_ad, sofor_tel, ogretmen_ad, sofor_tc, ehliyet_yili, ehliyet_sinifi, model_yili)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (g_id, self.input_plaka.text().strip(), self.input_sofor.text().strip(), 
                  self.input_tel.text().strip(), self.input_ogretmen.text().strip(),
                  self.input_tc.text().strip(), self.input_ehliyet_yili.text().strip(), 
                  self.input_ehliyet_sinifi.text().strip(), self.input_model_yili.text().strip()))
            
            conn.commit()
            conn.close()
            self._temizle_form()
            self.load_data()

    def _guncelle(self):
        if not self.selected_arac_id: return
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Araclar 
            SET plaka=?, sofor_ad=?, sofor_tel=?, ogretmen_ad=?, sofor_tc=?, ehliyet_yili=?, ehliyet_sinifi=?, model_yili=?
            WHERE id = ?
        """, (self.input_plaka.text().strip(), self.input_sofor.text().strip(), 
              self.input_tel.text().strip(), self.input_ogretmen.text().strip(),
              self.input_tc.text().strip(), self.input_ehliyet_yili.text().strip(), 
              self.input_ehliyet_sinifi.text().strip(), self.input_model_yili.text().strip(), self.selected_arac_id))
        
        conn.commit()
        conn.close()
        self._temizle_form()
        self.load_data()

    def _toplu_sil(self):
        to_delete_ids = []
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0) 
            if item and item.checkState() == Qt.Checked:
                data = self.table.item(row, 2).data(Qt.UserRole)
                if data['arac_id'] is not None:
                    to_delete_ids.append(data['arac_id'])

        if not to_delete_ids:
            QMessageBox.warning(self, "Uyarı", "Lütfen silmek için en az bir ARAÇ ATANMIŞ güzergah işaretleyin.")
            return

        cevap = QMessageBox.question(self, "Emin misiniz?", f"İşaretlediğiniz {len(to_delete_ids)} araca ait tüm bilgiler silinecek.", QMessageBox.Yes | QMessageBox.No)
        if cevap == QMessageBox.Yes:
            conn = get_connection()
            cursor = conn.cursor()
            for a_id in to_delete_ids:
                cursor.execute("DELETE FROM Araclar WHERE id = ?", (a_id,))
            conn.commit()
            conn.close()
            self._temizle_form()
            self.load_data()

    def _tumunu_sil(self):
        cevap = QMessageBox.question(self, "DİKKAT! Tümünü Sil", "TÜM araç ve şoför atamalarını silmek üzeresiniz.", QMessageBox.Yes | QMessageBox.No)
        if cevap == QMessageBox.Yes:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM Araclar")
            conn.commit()
            conn.close()
            self._temizle_form()
            self.load_data()

    def _excel_yukle(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Araç Excel Dosyası Seç", "", "Excel Dosyası (*.xlsx)")
        if file_path:
            basarili, mesaj = self.importer.import_arac_cizelgesi(file_path)
            if basarili:
                QMessageBox.information(self, "Başarılı", mesaj)
                self.load_data()
            else:
                QMessageBox.critical(self, "Hata", mesaj)

    def _sablon_indir(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Şablonu Kaydet", "Arac_Atama_Sablonu.xlsx", "Excel Dosyası (*.xlsx)")
        if file_path:
            basarili, mesaj = self.importer.export_arac_sablonu(file_path)
            if basarili:
                QMessageBox.information(self, "Başarılı", "Şablon başarıyla kaydedildi.")
            else:
                QMessageBox.critical(self, "Hata", mesaj)