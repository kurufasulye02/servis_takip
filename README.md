# 🚌 Taşımalı Servis Takip Sistemi

Taşımalı eğitim kapsamında hizmet veren okullar için geliştirilmiş, **öğrenci, araç, şoför ve güzergah yönetimini** tek bir merkezden yürüten masaüstü uygulaması.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-6.6%2B-green?logo=qt&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-blue?logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 📋 İçindekiler

- [Özellikler](#-özellikler)
- [Ekran Görüntüleri](#-ekran-görüntüleri)
- [Kurulum](#-kurulum)
- [Kullanım](#-kullanım)
- [Veri Aktarımı](#-veri-aktarımı)
- [Çıktılar ve Belgeler](#-çıktılar-ve-belgeler)
- [Teknolojiler](#-teknolojiler)
- [Katkıda Bulunma](#-katkıda-bulunma)
- [Lisans](#-lisans)

---

## ✨ Özellikler

### 📊 Merkezi Yönetim Paneli
- Tüm güzergahlar, araçlar, şoförler ve öğrenciler tek bir veritabanında
- Ana sayfada anlık istatistikler ve eksik atama uyarıları
- Okul adı, müdür ve müdür yardımcısı bilgileri tek noktadan yönetilir

### 🗺️ Güzergah Yönetimi
- Excel'den toplu güzergah yükleme (MEB `ogrenci-raporu.xlsx` desteği)
- Boş şablon indirme ve doldurup geri yükleme
- Çoklu seçim ile toplu silme

### 🚐 Araç ve Şoför Yönetimi
- Güzergah bazlı araç atama
- Şoför bilgileri: Ad, telefon, T.C. kimlik, ehliyet yılı ve sınıfı
- Araç model yılı takibi
- Excel'den toplu yükleme ve şablon desteği

### 👨‍🎓 Öğrenci Yönetimi
- **e-Okul** ve **MEB Taşımalı Modülü** Excel raporlarını otomatik birleştirme
- Eksik verileri (okul no, TC, veli bilgisi) karşılıklı tamamlama
- Sınıf bilgisini otomatik kısaltma (`1. Sınıf / A Şubesi` → `1/A`)
- Manuel öğrenci ekleme, güncelleme ve silme

### 🖨️ Çıktılar (QPainter ile Milimetrik Hassasiyet)
Tüm belgeler A4 formatında, Excel şablonlarıyla **birebir uyumlu** olarak çizilir:

| Belge | Format | Açıklama |
|---|---|---|
| **Öğrenci Yoklama Çizelgesi** | A4 Yatay | Aylık, hafta sonu vurgulu |
| **Şoför İmza Föyü** | A4 Dikey | Aylık hakediş takibi |
| **Açık Rıza Onayı** | A4 Dikey | Öğrenci bilgileri otomatik dolu |
| **Servis Aracı Denetim Formu** | A4 Dikey | 20 maddelik kontrol listesi |

- Her belge için **önizleme, PDF kaydetme ve yazdırma** desteği
- Çoklu güzergah seçimi: tek PDF veya ayrı ayrı dosyalar

### 🔄 Otomatik Güncelleme
- GitHub Releases üzerinden yeni sürüm kontrolü
- Güncelleme varsa kullanıcıya bildirim ve indirme bağlantısı

### 💾 Veritabanı Güvenliği
- Tek tıkla yedekleme ve geri yükleme
- Yeni eğitim yılı için sıfırlama

---



## 🚀 Kurulum

### Gereksinimler
- Python 3.10 veya üzeri
- Windows / macOS / Linux

### Adım Adım Kurulum

```bash
# 1. Depoyu klonlayın
git clone https://github.com/kurufasulye02/servis_takip.git
cd servis_takip

# 2. Sanal ortam oluşturun (önerilir)
python -m venv .venv

# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# 3. Bağımlılıkları yükleyin
pip install -r requirements.txt

# 4. Uygulamayı çalıştırın
python main.py
requirements.txt
txt
PySide6>=6.6
requests>=2.31.0
pandas>=2.0.0
openpyxl>=3.1.0
xlrd>=2.0.1
chardet<6
📖 Kullanım
İlk Kurulum Sırası (Önerilen)
Ana Sayfa → Okul adı, müdür ve müdür yardımcısı bilgilerini girin

Güzergahlar → MEBBİS'ten alınan ogrenci-raporu.xlsx dosyasını yükleyin

Araçlar & Şoförler → Şablon indirin, doldurun ve geri yükleyin (veya manuel girin)

Öğrenciler → Önce e-Okul (.XLS), sonra MEB raporu (.xlsx) yükleyin

Çıktılar → İhtiyacınız olan belgeleri seçip PDF olarak kaydedin veya yazdırın

Günlük Kullanım
Ana Sayfa'daki uyarı paneli, eksik atamaları size hatırlatır

Çıktılar sekmesindeki üç alt sekme ile tüm belgelere ulaşabilirsiniz

Ay/Yıl seçicileri ile geriye dönük raporlar alabilirsiniz

📥 Veri Aktarımı
Sistem iki farklı Excel formatını destekler ve bunları otomatik olarak birleştirir:

Kaynak	Dosya	İçerik	Kullanım
e-Okul	taşımalı e okul raporu.XLS	Öğrenci no, sınıf, ad-soyad	Öğrencileri sisteme dahil eder
MEB Taşımalı Modülü	ogrenci-raporu.xlsx	Güzergah kodu, TC, veli bilgisi	Güzergahları ve iletişim bilgilerini ekler
Şoför Çizelgesi	ŞOFÖR İMZA ÇİZELGESİ.xlsx	Plaka, şoför, telefon	Araç-şoför ataması yapar
Not: Aynı güzergah adını her iki dosyada da kullanmaya dikkat edin. Sistem, adı birebir eşleştirerek verileri tamamlar.

🛠️ Teknolojiler
Katman	Teknoloji
Arayüz	PySide6 (Qt for Python)
Veritabanı	SQLite 3
Excel İşleme	pandas, openpyxl, xlrd
Belge Çizimi	QPainter (milimetrik hassasiyet)
PDF / Yazdırma	QPrinter, QPageLayout
Güncelleme Kontrolü	requests + GitHub API
Proje Yapısı
text
servis_takip/
├── main.py                 # Giriş noktası
├── requirements.txt
├── app/
│   ├── theme.py            # Renk paleti ve QSS
│   ├── version.py          # Sürüm bilgisi
│   ├── database.py         # SQLite bağlantısı
│   ├── importer.py         # Excel okuma motoru
│   ├── utils/              # Güncelleme kontrolü
│   ├── widgets/            # Sidebar vb.
│   └── pages/              # Tüm modüller
│       ├── dashboard.py
│       ├── routes.py
│       ├── vehicles.py
│       ├── students.py
│       ├── attendance.py
│       ├── signature.py
│       ├── inspection.py
│       ├── documents.py
│       └── settings.py
🤝 Katkıda Bulunma
Bu depoyu fork'layın

Yeni bir özellik dalı açın (git checkout -b ozellik/yeni-ozellik)

Değişikliklerinizi commit'leyin (git commit -m 'Yeni özellik eklendi')

Dalı push'layın (git push origin ozellik/yeni-ozellik)

Pull Request açın

Hata bildirimi veya özellik talebi için Issues sekmesini kullanabilirsiniz.

📄 Lisans
Bu proje MIT Lisansı altında yayınlanmıştır. Detaylar için LICENSE dosyasına bakınız.

👨‍💻 Geliştirici
Kurufasulye02

GitHub: @kurufasulye02

<p align="center"> <i>Taşımalı eğitimde okulların işini kolaylaştırmak için ❤️ ile geliştirildi.</i> </p> ```