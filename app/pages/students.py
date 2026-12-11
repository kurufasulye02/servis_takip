# app/pages/students.py

import sqlite3
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QTableWidget, QTableWidgetItem, QFileDialog, QMessageBox, 
    QHeaderView, QAbstractItemView, QLineEdit, QComboBox, QGroupBox, QLabel, QGridLayout
)
from PySide6.QtCore import Qt
from app.theme import COLORS, BTN_PRIMARY, BTN_ACCENT, BTN_DANGER, BTN_ORANGE, BTN_GRAY
from app.importer import ExcelImporter
from app.database import get_connection

class StudentsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.importer = ExcelImporter()
        self.selected_ogrenci_id = None
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        # ==================== ÜST KISIM ====================
        top_layout = QVBoxLayout()
        
        btn_layout = QHBoxLayout()
        
        self.btn_eokul = QPushButton("📥 e-Okul Taşımalı Öğrenci Raporu Yükle (.XLS)")
        self.btn_eokul.setStyleSheet(BTN_ACCENT)
        self.btn_eokul.clicked.connect(self._yukle_eokul)
        
        self.btn_meb = QPushButton("📥 Çatı Yazılım Raporu Yükle (.XLSX)")
        self.btn_meb.setStyleSheet(BTN_PRIMARY)
        self.btn_meb.clicked.connect(self._yukle_meb)
        
        self.btn_toplu_sil = QPushButton("🗑️ Seçilenleri Sil")
        self.btn_toplu_sil.setStyleSheet(BTN_ORANGE)
        self.btn_toplu_sil.clicked.connect(self._toplu_sil)

        self.btn_tumunu_sil = QPushButton("🔥 Tümünü Sil")
        self.btn_tumunu_sil.setStyleSheet(BTN_DANGER)
        self.btn_tumunu_sil.clicked.connect(self._tumunu_sil)
        
        btn_layout.addWidget(self.btn_eokul)
        btn_layout.addWidget(self.btn_meb)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_toplu_sil)
        btn_layout.addWidget(self.btn_tumunu_sil)
        
        top_layout.addLayout(btn_layout)

        # Form Grubu
        form_group = QGroupBox("Öğrenci Ekle veya Güncelle")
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

        self.input_okul_no = QLineEdit()
        self.input_okul_no.setPlaceholderText("Örn: 258")
        self.input_okul_no.setStyleSheet(line_style)
        
        self.input_ad = QLineEdit()
        self.input_ad.setPlaceholderText("Örn: AHMET HASAN YILMAZ")
        self.input_ad.setStyleSheet(line_style)
        
        self.input_sinif = QLineEdit()
        self.input_sinif.setPlaceholderText("Örn: 4/B")
        self.input_sinif.setStyleSheet(line_style)

        self.input_tc = QLineEdit()
        self.input_tc.setStyleSheet(line_style)
        
        self.input_veli_ad = QLineEdit()
        self.input_veli_ad.setStyleSheet(line_style)
        
        self.input_veli_tel = QLineEdit()
        self.input_veli_tel.setStyleSheet(line_style)

        self.combo_guzergah = QComboBox()
        self.combo_guzergah.setStyleSheet(line_style)
        self.combo_guzergah.setEditable(False)

        form_layout.addWidget(QLabel("Okul No:"), 0, 0)
        form_layout.addWidget(self.input_okul_no, 0, 1)
        form_layout.addWidget(QLabel("Adı Soyadı:"), 0, 2)
        form_layout.addWidget(self.input_ad, 0, 3)
        form_layout.addWidget(QLabel("Sınıfı:"), 0, 4)
        form_layout.addWidget(self.input_sinif, 0, 5)

        form_layout.addWidget(QLabel("TC Kimlik:"), 1, 0)
        form_layout.addWidget(self.input_tc, 1, 1)
        form_layout.addWidget(QLabel("Veli Adı:"), 1, 2)
        form_layout.addWidget(self.input_veli_ad, 1, 3)
        form_layout.addWidget(QLabel("Veli Tel:"), 1, 4)
        form_layout.addWidget(self.input_veli_tel, 1, 5)

        form_layout.addWidget(QLabel("Güzergah:"), 2, 0)
        form_layout.addWidget(self.combo_guzergah, 2, 1, 1, 3)

        btn_form_layout = QHBoxLayout()
        self.btn_kaydet = QPushButton("➕ Yeni Ekle")
        self.btn_kaydet.setStyleSheet(BTN_ACCENT)
        self.btn_kaydet.clicked.connect(self._kaydet)

        self.btn_guncelle = QPushButton("💾 Güncelle")
        self.btn_guncelle.setStyleSheet(BTN_PRIMARY)
        self.btn_guncelle.clicked.connect(self._guncelle)
        self.btn_guncelle.setVisible(False)

        self.btn_temizle = QPushButton("Temizle")
        self.btn_temizle.setStyleSheet(BTN_GRAY)
        self.btn_temizle.clicked.connect(self._temizle_form)

        btn_form_layout.addWidget(self.btn_kaydet)
        btn_form_layout.addWidget(self.btn_guncelle)
        btn_form_layout.addWidget(self.btn_temizle)
        
        form_layout.addLayout(btn_form_layout, 2, 4, 1, 2)

        top_layout.addWidget(form_group)
        layout.addLayout(top_layout)

        # ==================== ALT KISIM (Tablo) ====================
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Seç", "Okul No", "Adı Soyadı", "Sınıfı", "TC Kimlik", "Veli Adı", "Veli Tel", "Güzergah"
        ])
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Stretch) 
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(7, QHeaderView.ResizeToContents)
        
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setWordWrap(False)
        self.table.itemSelectionChanged.connect(self._on_row_selected)
        
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
            }
            QHeaderView::section {
                background-color: #F8FAFC;
                padding: 8px;
                border: none;
                border-bottom: 1px solid #E2E8F0;
                font-weight: bold;
                color: #475569;
            }
        """)
        
        layout.addWidget(self.table)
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
        self.table.setRowCount(0)
        
        self.combo_guzergah.clear()
        self.combo_guzergah.addItem("-- Güzergah Seçin --", None)
        
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, guzergah_adi FROM Guzergahlar ORDER BY guzergah_adi")
        for g in cursor.fetchall():
            self.combo_guzergah.addItem(g['guzergah_adi'], g['id'])
        
        query = """
            SELECT o.id, o.okul_no, o.ad_soyad, o.sinif, o.tc_kimlik, o.veli_ad, o.veli_tel, 
                   g.guzergah_adi, o.guzergah_id
            FROM Ogrenciler o
            LEFT JOIN Guzergahlar g ON o.guzergah_id = g.id
            ORDER BY o.sinif, o.ad_soyad
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        
        for row_idx, row in enumerate(rows):
            self.table.insertRow(row_idx)
            
            check_item = QTableWidgetItem()
            check_item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            check_item.setCheckState(Qt.Unchecked)
            check_item.setData(Qt.UserRole, row['id'])
            self.table.setItem(row_idx, 0, check_item)
            
            self.table.setItem(row_idx, 1, QTableWidgetItem(self._format_cell(row['okul_no'])))
            
            item_ad = QTableWidgetItem(str(row['ad_soyad'] or ""))
            item_ad.setData(Qt.UserRole, row['id'])
            item_ad.setData(Qt.UserRole + 1, row['guzergah_id'])
            self.table.setItem(row_idx, 2, item_ad)
            
            self.table.setItem(row_idx, 3, QTableWidgetItem(str(row['sinif'] or "")))
            self.table.setItem(row_idx, 4, QTableWidgetItem(self._format_cell(row['tc_kimlik'])))
            self.table.setItem(row_idx, 5, QTableWidgetItem(str(row['veli_ad'] or "")))
            self.table.setItem(row_idx, 6, QTableWidgetItem(self._format_cell(row['veli_tel'])))
            self.table.setItem(row_idx, 7, QTableWidgetItem(str(row['guzergah_adi'] or "")))
            
        conn.close()

    def _on_row_selected(self):
        selected = self.table.selectedItems()
        if not selected: return
        row = selected[0].row()
        
        self.selected_ogrenci_id = self.table.item(row, 2).data(Qt.UserRole)
        guzergah_id = self.table.item(row, 2).data(Qt.UserRole + 1)
        
        self.input_okul_no.setText(self.table.item(row, 1).text())
        self.input_ad.setText(self.table.item(row, 2).text())
        self.input_sinif.setText(self.table.item(row, 3).text())
        self.input_tc.setText(self.table.item(row, 4).text())
        self.input_veli_ad.setText(self.table.item(row, 5).text())
        self.input_veli_tel.setText(self.table.item(row, 6).text())
        
        if guzergah_id:
            idx = self.combo_guzergah.findData(guzergah_id)
            if idx >= 0:
                self.combo_guzergah.setCurrentIndex(idx)
        else:
            self.combo_guzergah.setCurrentIndex(0)
            
        self.btn_kaydet.setVisible(False)
        self.btn_guncelle.setVisible(True)

    def _temizle_form(self):
        self.selected_ogrenci_id = None
        self.input_okul_no.clear()
        self.input_ad.clear()
        self.input_sinif.clear()
        self.input_tc.clear()
        self.input_veli_ad.clear()
        self.input_veli_tel.clear()
        if self.combo_guzergah.count() > 0:
            self.combo_guzergah.setCurrentIndex(0)
            
        self.btn_kaydet.setVisible(True)
        self.btn_guncelle.setVisible(False)
        self.table.clearSelection()

    def _kaydet(self):
        ad = self.input_ad.text().strip().upper()
        if not ad:
            QMessageBox.warning(self, "Uyarı", "Öğrenci Adı Soyadı zorunludur.")
            return

        conn = get_connection()
        cursor = conn.cursor()
        
        g_id = self.combo_guzergah.currentData()
        
        try:
            cursor.execute("""
                INSERT INTO Ogrenciler (okul_no, ad_soyad, sinif, tc_kimlik, veli_ad, veli_tel, guzergah_id)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                self.input_okul_no.text().strip(),
                ad,
                self.input_sinif.text().strip(),
                self.input_tc.text().strip() or None,   # boş TC NULL olmalı (UNIQUE)
                self.input_veli_ad.text().strip(),
                self.input_veli_tel.text().strip(),
                g_id
            ))
            conn.commit()
            self._temizle_form()
            self.load_data()
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "Uyarı", "Bu T.C. Kimlik numarası başka bir öğrencide kayıtlı.")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Öğrenci eklenirken hata oluştu:\n{str(e)}")
        finally:
            conn.close()

    def _guncelle(self):
        if not self.selected_ogrenci_id: return
        
        ad = self.input_ad.text().strip().upper()
        if not ad:
            QMessageBox.warning(self, "Uyarı", "Öğrenci Adı Soyadı zorunludur.")
            return

        conn = get_connection()
        cursor = conn.cursor()
        
        g_id = self.combo_guzergah.currentData()
        
        try:
            cursor.execute("""
                UPDATE Ogrenciler 
                SET okul_no = ?, ad_soyad = ?, sinif = ?, tc_kimlik = ?, veli_ad = ?, veli_tel = ?, guzergah_id = ?
                WHERE id = ?
            """, (
                self.input_okul_no.text().strip(),
                ad,
                self.input_sinif.text().strip(),
                self.input_tc.text().strip() or None,   # boş TC NULL olmalı (UNIQUE)
                self.input_veli_ad.text().strip(),
                self.input_veli_tel.text().strip(),
                g_id,
                self.selected_ogrenci_id
            ))
            conn.commit()
            self._temizle_form()
            self.load_data()
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "Uyarı", "Bu T.C. Kimlik numarası başka bir öğrencide kayıtlı.")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Öğrenci güncellenirken hata oluştu:\n{str(e)}")
        finally:
            conn.close()

    def _toplu_sil(self):
        to_delete_ids = []
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            if item and item.checkState() == Qt.Checked:
                to_delete_ids.append(item.data(Qt.UserRole))

        if not to_delete_ids:
            QMessageBox.warning(self, "Uyarı", "Lütfen silmek için en az bir öğrenci işaretleyin.")
            return

        cevap = QMessageBox.question(self, "Emin misiniz?", 
            f"İşaretlediğiniz {len(to_delete_ids)} öğrenciyi sistemden silmek istediğinize emin misiniz?", 
            QMessageBox.Yes | QMessageBox.No)
            
        if cevap == QMessageBox.Yes:
            conn = get_connection()
            cursor = conn.cursor()
            for o_id in to_delete_ids:
                cursor.execute("DELETE FROM Ogrenciler WHERE id = ?", (o_id,))
            conn.commit()
            conn.close()
            self._temizle_form()
            self.load_data()

    def _tumunu_sil(self):
        cevap = QMessageBox.question(self, "DİKKAT! Tümünü Sil", 
            "Sistemdeki TÜM öğrencileri silmek üzeresiniz. Bu işlem geri alınamaz. Onaylıyor musunuz?", 
            QMessageBox.Yes | QMessageBox.No)
            
        if cevap == QMessageBox.Yes:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM Ogrenciler")
            conn.commit()
            conn.close()
            self._temizle_form()
            self.load_data()

    def _yukle_eokul(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "e-Okul Raporu Seç", "", "Excel Dosyası (*.xls *.xlsx)")
        if file_path:
            basarili, mesaj = self.importer.import_eokul(file_path)
            if basarili:
                QMessageBox.information(self, "Başarılı", mesaj)
                self.load_data()
            else:
                QMessageBox.critical(self, "Hata", mesaj)

    def _yukle_meb(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "MEB Raporu Seç", "", "Excel Dosyası (*.xlsx)")
        if file_path:
            basarili, mesaj = self.importer.import_meb_raporu(file_path)
            if basarili:
                QMessageBox.information(self, "Başarılı", mesaj)
                self.load_data()
            else:
                QMessageBox.critical(self, "Hata", mesaj)