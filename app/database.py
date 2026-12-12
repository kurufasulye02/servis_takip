# app/database.py

import sqlite3
import os

import sys


def _veri_klasoru():
    """
    exe (PyInstaller) olarak çalışırken: %APPDATA%\\ServisTakip
      -> --onefile exe her açılışta geçici bir klasöre açılır; veritabanı oraya yazılırsa
         program kapanınca SİLİNİR. Ayrıca Program Files yazılamaz.
    'python main.py' ile geliştirirken: proje klasörü (eskisi gibi)
    """
    if getattr(sys, "frozen", False):
        klasor = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "ServisTakip")
    else:
        klasor = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(klasor, exist_ok=True)
    return klasor


DB_PATH = os.path.join(_veri_klasoru(), "servis_takip.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row # Sözlük (dict) gibi erişim sağlar
    return conn

def _sutun_ekle(cursor, tablo, sutun, tip):
    """Sütun yoksa ekler. Her sütun ayrı kontrol edildiği için biri varsa diğerleri atlanmaz."""
    mevcut = {r[1] for r in cursor.execute(f"PRAGMA table_info({tablo})").fetchall()}
    if sutun not in mevcut:
        cursor.execute(f"ALTER TABLE {tablo} ADD COLUMN {sutun} {tip}")


def init_db():
    """Tabloları oluşturur."""
    conn = get_connection()
    cursor = conn.cursor()

    # Okullar Tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Okullar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            okul_adi TEXT UNIQUE,
            il TEXT,
            ilce TEXT
        )
    """)

    # Güzergahlar Tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Guzergahlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            guzergah_kodu TEXT,
            guzergah_adi TEXT UNIQUE,
            okul_id INTEGER,
            FOREIGN KEY(okul_id) REFERENCES Okullar(id)
        )
    """)

    # Öğrenciler Tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Ogrenciler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            okul_no TEXT,
            tc_kimlik TEXT UNIQUE,
            ad_soyad TEXT,
            sinif TEXT,
            cinsiyet TEXT,
            veli_ad TEXT,
            veli_tel TEXT,
            guzergah_id INTEGER,
            FOREIGN KEY(guzergah_id) REFERENCES Guzergahlar(id)
        )
    """)
    
        # Araçlar ve Şoförler Tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Araclar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            guzergah_id INTEGER,
            plaka TEXT,
            sofor_ad TEXT,
            sofor_tel TEXT,
            ogretmen_ad TEXT,
            FOREIGN KEY(guzergah_id) REFERENCES Guzergahlar(id)
        )
    """)

    # Mevcut veritabanına yeni sütunları ekle (her biri ayrı kontrol edilir)
    _sutun_ekle(cursor, "Araclar", "sofor_tc", "TEXT")
    _sutun_ekle(cursor, "Araclar", "ehliyet_yili", "TEXT")
    _sutun_ekle(cursor, "Araclar", "ehliyet_sinifi", "TEXT")
        
    # Okul Bilgileri Tablosu (Tek satırlık ayar tablosu)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Ayarlar (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            okul_adi TEXT,
            mudur_yardimcisi TEXT,
            mudur TEXT
        )
    """)
    # Varsayılan boş satırı oluştur
    cursor.execute("INSERT OR IGNORE INTO Ayarlar (id, okul_adi, mudur_yardimcisi, mudur) VALUES (1, '', '', '')")

    _sutun_ekle(cursor, "Araclar", "model_yili", "TEXT")

    # --- Aylık Taşıma Takibi ---
    _sutun_ekle(cursor, "Guzergahlar", "ozel_egitim", "INTEGER DEFAULT 0")   # özel eğitim taşıması mı
    _sutun_ekle(cursor, "Araclar", "sorumlu", "INTEGER DEFAULT 0")   # okul bu taşıttan sorumlu mu
    _sutun_ekle(cursor, "Araclar", "sira", "INTEGER")                # ihaledeki hat sırası
    _sutun_ekle(cursor, "Araclar", "rehber_ad", "TEXT")              # rehber personel (varsa)
    _sutun_ekle(cursor, "Araclar", "rehber_tc", "TEXT")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS RehberGunleri (
            arac_id INTEGER NOT NULL,
            tarih   TEXT    NOT NULL,
            deger   TEXT    NOT NULL,
            PRIMARY KEY (arac_id, tarih)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS RehberNotlari (
            arac_id INTEGER NOT NULL,
            yil     INTEGER NOT NULL,
            ay      INTEGER NOT NULL,
            notu    TEXT,
            PRIMARY KEY (arac_id, yil, ay)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS TakipGunleri (
            arac_id INTEGER NOT NULL,
            tarih   TEXT    NOT NULL,          -- 'YYYY-MM-DD'
            deger   TEXT    NOT NULL,          -- '+' taşıma yapıldı, '-' yapılmadı
            PRIMARY KEY (arac_id, tarih)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS TakipNotlari (
            arac_id INTEGER NOT NULL,
            yil     INTEGER NOT NULL,
            ay      INTEGER NOT NULL,
            notu    TEXT,
            PRIMARY KEY (arac_id, yil, ay)
        )
    """)

    # Eski sürümlerde boş TC '' olarak kaydediliyordu -> UNIQUE çakışması. NULL'a çevir.
    cursor.execute("UPDATE Ogrenciler SET tc_kimlik = NULL WHERE TRIM(COALESCE(tc_kimlik, '')) = ''")
    
    conn.commit()
    conn.close()

# Uygulama başlarken veritabanını hazırla
init_db()