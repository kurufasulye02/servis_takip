# app/importer.py

import pandas as pd
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from app.database import get_connection

class ExcelImporter:
    def __init__(self):
        self.conn = get_connection()

    def _clean_number(self, val):
        """Float olarak gelen sayıları (örn: 258.0) int'e çevirip string yapar."""
        if pd.isna(val): return ""
        if isinstance(val, float): return str(int(val))
        return str(val).strip()

    def _sinif_kisalt(self, sinif_str):
        """'1. Sınıf / A Şubesi' -> '1/A' dönüşümü yapar."""
        if not sinif_str or str(sinif_str).strip().lower() == "nan":
            return ""
        s = str(sinif_str).strip()
        # Örnek: "1. Sınıf / A Şubesi" veya "1. Sınıf-Hafif Zihinsel / A Şubesi"
        if "Sınıf" in s and "Şube" in s:
            try:
                numara_kismi = s.split(".")[0].strip() # "1"
                sube_kismi = s.split("/")[-1].replace("Şubesi", "").strip() # "A"
                return f"{numara_kismi}/{sube_kismi}"
            except:
                return s
        return s

    def import_eokul(self, file_path):
        """e-Okul Taşımalı Öğrenci Listesini (XLS) içeri aktarır."""
        try:
            df = pd.read_excel(file_path, engine='xlrd', skiprows=6)
            df.columns = [str(c).strip() for c in df.columns]
            df = df.dropna(subset=['S.No', 'Adı', 'Soyadı'])
            
            cursor = self.conn.cursor()
            eklenen = 0

            for _, row in df.iterrows():
                ad_soyad = f"{str(row['Adı']).strip()} {str(row['Soyadı']).strip()}".upper()
                okul_no = self._clean_number(row['Öğrenci No'])
                sinif = self._sinif_kisalt(row['Sınıfı/Şubesi'])
                cinsiyet = str(row['Cinsiyeti']).strip()

                # Öğrenci zaten var mı?
                cursor.execute("SELECT id FROM Ogrenciler WHERE okul_no = ? OR ad_soyad = ?", (okul_no, ad_soyad))
                mevcut = cursor.fetchone()
                
                if mevcut:
                    # Varsa sadece eksik olan (boş olan) alanları güncelle
                    cursor.execute("""
                        UPDATE Ogrenciler 
                        SET sinif = COALESCE(NULLIF(?, ''), sinif), 
                            cinsiyet = COALESCE(NULLIF(?, ''), cinsiyet),
                            okul_no = COALESCE(NULLIF(?, ''), okul_no)
                        WHERE id = ?
                    """, (sinif, cinsiyet, okul_no, mevcut['id']))
                else:
                    cursor.execute("""
                        INSERT INTO Ogrenciler (okul_no, ad_soyad, sinif, cinsiyet)
                        VALUES (?, ?, ?, ?)
                    """, (okul_no, ad_soyad, sinif, cinsiyet))
                    eklenen += 1

            self.conn.commit()
            return True, f"e-Okul aktarıldı. {eklenen} yeni öğrenci eklendi, mevcutlar tamamlandı."
        except Exception as e:
            return False, f"Hata: {str(e)}"

    def import_meb_raporu(self, file_path):
        """MEB Raporunu (xlsx) içeri aktarır ve e-Okul verileriyle eşleştirir."""
        try:
            df = pd.read_excel(file_path, engine='openpyxl')
            df.columns = [str(c).strip() for c in df.columns]
            
            cursor = self.conn.cursor()
            
            okul_adi = df['Kurum'].iloc[0]
            il = df['İl'].iloc[0]
            ilce = df['İlçe'].iloc[0]
            
            cursor.execute("INSERT OR IGNORE INTO Okullar (okul_adi, il, ilce) VALUES (?, ?, ?)", (okul_adi, il, ilce))
            cursor.execute("SELECT id FROM Okullar WHERE okul_adi = ?", (okul_adi,))
            okul_id = cursor.fetchone()['id']

            eslesen = 0
            guncellenen = 0

            for _, row in df.iterrows():
                guzergah_raw = str(row['Güzergah'])
                tc_kimlik = self._clean_number(row['Kimlik No'])
                meb_ad = str(row['Öğrenci Adı']).strip().upper()
                veli_ad = str(row['Veli Ad Soyad']).strip() if pd.notna(row['Veli Ad Soyad']) else ""
                veli_tel = self._clean_number(row['Veli Telefon'])

                kod, ad = "", guzergah_raw
                if "-" in guzergah_raw:
                    parts = guzergah_raw.split("-", 1)
                    if parts[0].isdigit():
                        kod = parts[0]
                        ad = parts[1]

                cursor.execute("INSERT OR IGNORE INTO Guzergahlar (guzergah_kodu, guzergah_adi, okul_id) VALUES (?, ?, ?)", (kod, ad, okul_id))
                cursor.execute("SELECT id FROM Guzergahlar WHERE guzergah_adi = ?", (ad,))
                guzergah_id = cursor.fetchone()['id']

                # Önce TC ile, sonra isim ile eşleştir
                ogrenci_id = None
                if tc_kimlik:
                    cursor.execute("SELECT id FROM Ogrenciler WHERE tc_kimlik = ?", (tc_kimlik,))
                    res = cursor.fetchone()
                    if res: ogrenci_id = res['id']
                
                if not ogrenci_id:
                    cursor.execute("SELECT id FROM Ogrenciler WHERE ad_soyad = ?", (meb_ad,))
                    res = cursor.fetchone()
                    if res: ogrenci_id = res['id']

                if ogrenci_id:
                    # Varsa eksikleri tamamla
                    cursor.execute("""
                        UPDATE Ogrenciler 
                        SET tc_kimlik = COALESCE(NULLIF(?, ''), tc_kimlik), 
                            veli_ad = COALESCE(NULLIF(?, ''), veli_ad), 
                            veli_tel = COALESCE(NULLIF(?, ''), veli_tel), 
                            guzergah_id = ?
                        WHERE id = ?
                    """, (tc_kimlik, veli_ad, veli_tel, guzergah_id, ogrenci_id))
                    guncellenen += 1
                else:
                    # Yoksa yeni ekle
                    cursor.execute("""
                        INSERT INTO Ogrenciler (tc_kimlik, ad_soyad, veli_ad, veli_tel, guzergah_id)
                        VALUES (?, ?, ?, ?, ?)
                    """, (tc_kimlik or None, meb_ad, veli_ad, veli_tel, guzergah_id))
                    eslesen += 1

            self.conn.commit()
            return True, f"MEB Raporu aktarıldı. {guncellenen} öğrenci eşleştirildi, {eslesen} yeni eklendi."
            
        except Exception as e:
            return False, f"Hata: {str(e)}"

    # ------------------------------------------------------------------
    # Yardımcılar
    # ------------------------------------------------------------------
    @staticmethod
    def _tr_upper(s):
        return str(s).replace("i", "İ").replace("ı", "I").upper()

    @staticmethod
    def _guzergah_ayir(guzergah_raw):
        """'3043096-ALAOĞLU-GÜNEYÖREN' -> ('3043096', 'ALAOĞLU-GÜNEYÖREN')"""
        guzergah_raw = str(guzergah_raw).strip()
        if "-" in guzergah_raw:
            kod, ad = guzergah_raw.split("-", 1)
            if kod.strip().isdigit():
                return kod.strip(), ad.strip()
        return "", guzergah_raw

    @staticmethod
    def _sablon_yaz(file_path, baslik, satirlar, genislikler):
        wb = Workbook()
        ws = wb.active
        ws.title = "Sayfa1"
        ws.append(baslik)
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="12385A")
            c.alignment = Alignment(horizontal="center", vertical="center")
        for r in satirlar:
            ws.append(r)
        for i, w in enumerate(genislikler):
            ws.column_dimensions[chr(65 + i)].width = w
            for c in ws[chr(65 + i)]:
                c.number_format = "@"          # metin: baştaki sıfırlar kaybolmasın
        ws.freeze_panes = "A2"
        wb.save(file_path)

    # ------------------------------------------------------------------
    # Güzergahlar
    # ------------------------------------------------------------------
    GUZERGAH_BASLIK = ["Güzergah Kodu", "Güzergah Adı"]

    def import_guzergahlar(self, file_path):
        """Hem MEBBİS 'ogrenci-raporu.xlsx' hem de programın boş şablonunu okur."""
        try:
            df = pd.read_excel(file_path, engine="openpyxl", dtype=str)
            df.columns = [str(c).strip() for c in df.columns]

            kayitlar = []   # (kod, ad)
            if "Güzergah" in df.columns:                 # MEBBİS raporu
                for v in df["Güzergah"].dropna().unique():
                    kayitlar.append(self._guzergah_ayir(v))
            elif "Güzergah Adı" in df.columns:            # program şablonu
                for _, row in df.iterrows():
                    ad = self._clean_number(row.get("Güzergah Adı"))
                    if ad:
                        kayitlar.append((self._clean_number(row.get("Güzergah Kodu")), ad))
            else:
                return False, ("Dosyada 'Güzergah' (MEBBİS raporu) veya 'Güzergah Adı' (şablon) "
                               "sütunu bulunamadı.")

            cursor = self.conn.cursor()
            eklenen = guncellenen = 0
            for kod, ad in kayitlar:
                ad = self._tr_upper(ad.strip())
                cursor.execute("SELECT id, guzergah_kodu FROM Guzergahlar WHERE guzergah_adi = ?", (ad,))
                mevcut = cursor.fetchone()
                if mevcut:
                    if kod and not mevcut["guzergah_kodu"]:
                        cursor.execute("UPDATE Guzergahlar SET guzergah_kodu = ? WHERE id = ?", (kod, mevcut["id"]))
                        guncellenen += 1
                else:
                    cursor.execute("INSERT INTO Guzergahlar (guzergah_kodu, guzergah_adi) VALUES (?, ?)", (kod, ad))
                    eklenen += 1
            self.conn.commit()
            return True, f"{eklenen} yeni güzergah eklendi, {guncellenen} güzergahın kodu tamamlandı."
        except Exception as e:
            return False, f"Hata: {str(e)}"

    def export_guzergah_sablonu(self, file_path):
        try:
            self._sablon_yaz(file_path, self.GUZERGAH_BASLIK,
                             [["", "ÖRNEK KÖY-ÖRNEK MAHALLE"]], [18, 60])
            return True, "Şablon kaydedildi."
        except Exception as e:
            return False, f"Hata: {str(e)}"

    # ------------------------------------------------------------------
    # Araçlar / Şoförler
    # ------------------------------------------------------------------
    ARAC_BASLIK = ["Güzergah Adı", "Plaka", "Şoför Adı Soyadı", "Şoför Telefon", "Görevli Öğretmen",
                   "Şoför T.C.", "Ehliyet Yılı", "Ehliyet Sınıfı", "Araç Model Yılı"]
    ARAC_ALANLAR = ["plaka", "sofor_ad", "sofor_tel", "ogretmen_ad",
                    "sofor_tc", "ehliyet_yili", "ehliyet_sinifi", "model_yili"]

    def export_arac_sablonu(self, file_path):
        """Şablonu sistemdeki güzergahlarla (ve varsa mevcut araç bilgileriyle) dolu üretir."""
        try:
            cursor = self.conn.cursor()
            cursor.execute(f"""
                SELECT g.guzergah_adi, {", ".join("a." + a for a in self.ARAC_ALANLAR)}
                FROM Guzergahlar g LEFT JOIN Araclar a ON g.id = a.guzergah_id
                ORDER BY g.guzergah_adi
            """)
            satirlar = [[r[0]] + [r[a] or "" for a in self.ARAC_ALANLAR] for r in cursor.fetchall()]
            self._sablon_yaz(file_path, self.ARAC_BASLIK, satirlar,
                             [50, 12, 25, 15, 25, 14, 12, 12, 14])
            return True, "Şablon kaydedildi."
        except Exception as e:
            return False, f"Hata: {str(e)}"

    def import_arac_cizelgesi(self, file_path):
        try:
            df = pd.read_excel(file_path, engine="openpyxl", dtype=str)
            df.columns = [str(c).strip() for c in df.columns]
            eksik = [b for b in self.ARAC_BASLIK[:3] if b not in df.columns]
            if eksik:
                return False, ("Dosya araç şablonuna uygun değil. Eksik sütun: " + ", ".join(eksik) +
                               "\nLütfen 'Şablon İndir' ile alınan dosyayı kullanın.")

            cursor = self.conn.cursor()
            eklenen = guncellenen = 0
            bulunamayan = []
            for _, row in df.iterrows():
                ad = self._clean_number(row.get("Güzergah Adı"))
                if not ad:
                    continue
                degerler = [self._clean_number(row.get(b)) for b in self.ARAC_BASLIK[1:]]
                if not any(degerler):          # sadece güzergah adı dolu satırları atla
                    continue
                degerler[1] = self._tr_upper(degerler[1]) if degerler[1] else ""   # şoför adı
                degerler[0] = degerler[0].replace(" ", "").upper()                   # plaka

                cursor.execute("SELECT id FROM Guzergahlar WHERE guzergah_adi = ?", (self._tr_upper(ad),))
                g = cursor.fetchone()
                if not g:
                    bulunamayan.append(ad)
                    continue

                cursor.execute("SELECT id FROM Araclar WHERE guzergah_id = ? ORDER BY id LIMIT 1", (g["id"],))
                a = cursor.fetchone()
                if a:
                    set_kismi = ", ".join(f"{k} = COALESCE(NULLIF(?, ''), {k})" for k in self.ARAC_ALANLAR)
                    cursor.execute(f"UPDATE Araclar SET {set_kismi} WHERE id = ?", (*degerler, a["id"]))
                    guncellenen += 1
                else:
                    cursor.execute(f"""
                        INSERT INTO Araclar (guzergah_id, {", ".join(self.ARAC_ALANLAR)})
                        VALUES (?, {", ".join("?" * len(self.ARAC_ALANLAR))})
                    """, (g["id"], *degerler))
                    eklenen += 1

            self.conn.commit()
            mesaj = f"{eklenen} araç eklendi, {guncellenen} araç güncellendi."
            if bulunamayan:
                mesaj += (f"\n\nSistemde bulunamayan {len(bulunamayan)} güzergah atlandı:\n• " +
                          "\n• ".join(bulunamayan[:10]) + ("\n..." if len(bulunamayan) > 10 else ""))
            return True, mesaj
        except Exception as e:
            return False, f"Hata: {str(e)}"

