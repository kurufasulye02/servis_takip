# 🚌 Taşımalı Servis Takip Sistemi

Taşımalı eğitim kapsamında hizmet veren okullar için geliştirilmiş, **öğrenci, araç, şoför ve güzergah yönetimini** ve **aylık taşıma takibini** tek bir merkezden yürüten masaüstü uygulaması.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-6.6%2B-green?logo=qt&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-blue?logo=sqlite&logoColor=white)
![Sürüm](https://img.shields.io/badge/S%C3%BCr%C3%BCm-0.3.0-00D2D3)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 📋 İçindekiler

- [Özellikler](#-özellikler)
- [Kurulum](#-kurulum)
- [Hazır Program (.exe) Oluşturma](#-hazır-program-exe-oluşturma)
- [Kullanım](#-kullanım)
- [Veri Aktarımı](#-veri-aktarımı)
- [Çıktılar ve Belgeler](#-çıktılar-ve-belgeler)
- [Veri Güvenliği ve Yedekleme](#-veri-güvenliği-ve-yedekleme)
- [Teknolojiler](#️-teknolojiler)
- [Sürüm Notları](#-sürüm-notları)
- [Katkıda Bulunma](#-katkıda-bulunma)
- [Lisans](#-lisans)

---

## ✨ Özellikler

### 📊 Merkezi Yönetim Paneli
- Tüm güzergahlar, araçlar, şoförler ve öğrenciler tek bir veritabanında
- Ana sayfada anlık istatistikler ve eksik atama uyarıları
- Okul adı, müdür ve müdür yardımcısı bilgileri tek noktadan yönetilir
- Ana Sayfa'da **adım adım kullanım kılavuzu** (kaydırılabilir)

### 🗺️ Güzergah Yönetimi
- Excel'den toplu güzergah yükleme (MEB `ogrenci-raporu.xlsx` desteği)
- Boş şablon indirme ve doldurup geri yükleme
- Çoklu seçim ile toplu silme
- **Özel Eğitim** işareti: özel eğitim öğrencisi taşıyan güzergahlar ayrı izlenir

### 🚐 Araç ve Şoför Yönetimi
- Güzergah bazlı araç atama
- Şoför bilgileri: Ad, telefon, T.C. kimlik, ehliyet yılı ve sınıfı
- Araç model yılı takibi
- Excel'den toplu yükleme; şablon sistemdeki güzergahlar ve mevcut araç bilgileriyle dolu olarak iner

### 👨‍🎓 Öğrenci Yönetimi
- **e-Okul** ve **MEB Taşımalı Modülü** Excel raporlarını otomatik birleştirme
- Eksik verileri (okul no, TC, veli bilgisi) karşılıklı tamamlama
- Sınıf bilgisini otomatik kısaltma (`1. Sınıf / A Şubesi` → `1/A`)
- Manuel öğrenci ekleme, güncelleme ve silme

### 📆 Aylık Taşıma Takibi
Sol menüdeki akordeon başlıktan iki bölüme ulaşılır:

| Bölüm | Kapsam |
|---|---|
| **Normal Taşıma** | Özel eğitim dışındaki sorumlu taşıtların günlük taşıma takibi |
| **Özel Eğitim Taşıma** | Özel eğitim taşıtları: **Taşıt Şoförü** ve **Rehber Personel** sekmeleri |

- **Sorumlu taşıtlar:** Okul tüm taşıtlardan ya da yalnızca bir kısmından sorumlu olabilir. Tümünü seçin veya listeden işaretleyin; taşıtları **ihaledeki hat sırasına** dizin. Seçim ve sıra kalıcıdır.
- **Hızlı doldurma:** *Hafta İçini Doldur* (rehber sekmesinde *Tümünü Doldur*, hafta sonu dahil) yalnızca boş hücreleri doldurur, elle yapılan işaretleri ezmez.
- **Hücreye tıkla:** boş → `+` → `−` → boş. Gün başlığına sağ tıklayarak tatil/bayram gibi günleri tüm taşıtlar için toplu işaretleyin.
- Taşıt başına aylık **not** alanı (taşınmayan günlerin sebebi vb.)
- Rehber personel her taşıtta bulunmaz; adı ve T.C.'si elle girilir, **rapora yalnızca rehber personeli girilmiş taşıtlar** yazdırılır
- Çizelge, şablona uygun A4 yatay olarak önizlenir, PDF'e kaydedilir veya yazdırılır; satır sayısı taşıt sayısı kadardır

### 🖨️ Çıktılar (QPainter ile Milimetrik Hassasiyet)
Tüm belgeler A4 formatında, Excel şablonlarıyla **birebir uyumlu** olarak çizilir:

| Belge | Format | Açıklama |
|---|---|---|
| **Öğrenci Yoklama Çizelgesi** | A4 Yatay | Aylık, hafta sonu vurgulu |
| **Şoför İmza Föyü** | A4 Dikey | Aylık hakediş takibi; isteğe bağlı **tarih aralığı** (en fazla 31 gün) |
| **Taşıma Takip Çizelgesi** | A4 Yatay | Normal ve özel eğitim taşıtları için aylık takip |
| **Rehber Personel Takip Çizelgesi** | A4 Yatay | Yalnızca rehber personeli girilmiş taşıtlar |
| **Açık Rıza Onayı** | A4 Dikey | Öğrenci bilgileri otomatik dolu |
| **Servis Aracı Denetim Formu** | A4 Dikey | 20 maddelik kontrol listesi |

- Her belge için **önizleme, PDF kaydetme ve yazdırma** desteği
- Çoklu güzergah seçimi: tek PDF veya ayrı ayrı dosyalar
- Modern **ay/yıl seçici** (‹ Aralık 2026 ›) ve takvimli tarih aralığı seçimi

### 🔄 Otomatik Güncelleme
- GitHub Releases üzerinden yeni sürüm kontrolü
- Güncelleme varsa kullanıcıya bildirim ve indirme bağlantısı

### 💾 Veritabanı Güvenliği
- Tek tıkla yedekleme ve geri yükleme (program açıkken de güvenle çalışır)
- Sıfırlama ve geri yükleme öncesinde **otomatik yedek**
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
```

### requirements.txt

```txt
PySide6>=6.6
requests>=2.31.0
pandas>=2.0.0
openpyxl>=3.1.0
xlrd>=2.0.1
chardet<6
```

> Geliştirme sırasında (`python main.py`) veritabanı proje klasöründe `servis_takip.db` olarak oluşur.

---

## 📦 Hazır Program (.exe) Oluşturma

Python kurulu olmayan bilgisayarlarda kullanmak için tek dosyalık Windows programı üretebilirsiniz:

```bash
pip install pyinstaller
pyinstaller --onefile --noconsole --clean --name "ServisTakip" --icon=assets/ikon.ico --add-data "assets;assets" --hidden-import xlrd --hidden-import openpyxl main.py
```

Program `dist\ServisTakip.exe` olarak oluşur. Sürüm bilgisi `app/version.py` dosyasındadır; yeni sürüm yayınlamadan önce güncelleyin ve GitHub'da aynı numaralı (`v0.3.0` gibi) bir **Release** oluşturun.

> `.exe` olarak çalışırken veritabanı `%APPDATA%\ServisTakip` klasöründe saklanır (program klasörü silinse veya güncellense de veriler korunur).

---

## 📖 Kullanım

### İlk Kurulum Sırası (Önerilen)

1. **Ana Sayfa** → Okul adı, müdür ve müdür yardımcısı bilgilerini girin
2. **Güzergahlar** → MEBBİS'ten alınan `ogrenci-raporu.xlsx` dosyasını yükleyin; özel eğitim taşıyan güzergahların **Özel Eğitim** kutusunu işaretleyin
3. **Araçlar & Şoförler** → Şablon indirin, doldurun ve geri yükleyin (veya manuel girin)
4. **Öğrenciler** → Önce e-Okul (`.XLS`), sonra MEB raporu (`.xlsx`) yükleyin
5. **Aylık Taşıma Takibi** → **Sorumlu Taşıtlar** ile sorumlu olduğunuz taşıtları seçip ihale sırasına dizin
6. **Çıktılar / çizelgeler** → İhtiyacınız olan belgeleri seçip PDF olarak kaydedin veya yazdırın

### Aylık Kullanım

1. **Öğrenci Yoklama Çizelgesi** ve **Şoför İmza Çizelgesi** → ayı seçin, güzergahları işaretleyip PDF alın veya yazdırın (imza föyü ay başında boş alınıp ay boyunca imzalatılabilir)
2. Ay sonunda imzalara bakarak **Aylık Taşıma Takibi** → **Normal Taşıma** / **Özel Eğitim Taşıma** sayfalarında çizelgeyi doldurun ve raporu alın
3. Gerekirse **Denetim Modülü** ve **Çıktılar** sekmesinden diğer belgelere ulaşın

### Günlük Kullanım İpuçları
- Ana Sayfa'daki uyarı paneli, eksik atamaları size hatırlatır
- **Çıktılar** sekmesindeki üç alt sekme (Açık Rıza, Toplu Yoklama, Toplu Şoför İmza) ile toplu belge üretebilirsiniz
- Ay/yıl seçicisi ile geriye dönük raporlar alabilirsiniz

---

## 📥 Veri Aktarımı

Sistem iki farklı Excel formatını destekler ve bunları otomatik olarak birleştirir:

| Kaynak | Dosya | İçerik | Kullanım |
|---|---|---|---|
| e-Okul | IOG02015 Taşımalı Öğrenci Listesi (`.XLS`) | Öğrenci no, sınıf, ad-soyad | Öğrencileri sisteme dahil eder |
| MEB Taşımalı Modülü (Çatı Yazılım) | `ogrenci-raporu.xlsx` | Güzergah kodu, TC, veli bilgisi | Güzergahları ve iletişim bilgilerini ekler |
| Araç Şablonu | Programdan indirilen şablon (`.xlsx`) | Plaka, şoför, telefon, T.C., ehliyet | Araç-şoför ataması yapar |

> **Not:** Aynı güzergah adını tüm dosyalarda kullanmaya dikkat edin. Sistem, adı birebir eşleştirerek verileri tamamlar. Dosyaları tekrar yüklemek güvenlidir; mevcut kayıtlar çoğaltılmaz, yalnızca eksik bilgiler tamamlanır.

---

## 🗄️ Veri Güvenliği ve Yedekleme

- Tüm veriler tek bir SQLite dosyasında (`servis_takip.db`) tutulur.
- **Ayarlar → Veritabanını Yedekle** ile düzenli yedek alın ve yedeği ikinci bir yerde saklayın.
- Sıfırlama ve geri yükleme öncesinde program otomatik yedek alır (`yedekler` klasörü).
- Veritabanında öğrencilerin **T.C. kimlik numaraları ve veli telefonları** bulunur; yedek dosyalarını kişisel veri olarak saklayın, paylaşmayın.
- Veritabanı dosyasını GitHub'a veya başka bir açık ortama yüklemeyin.

---

## 🛠️ Teknolojiler

| Katman | Teknoloji |
|---|---|
| Arayüz | PySide6 (Qt for Python) |
| Veritabanı | SQLite 3 |
| Excel İşleme | pandas, openpyxl, xlrd |
| Belge Çizimi | QPainter (milimetrik hassasiyet) |
| PDF / Yazdırma | QPrinter, QPageLayout |
| Güncelleme Kontrolü | requests + GitHub API |
| Paketleme | PyInstaller |

### Proje Yapısı

```text
servis_takip/
├── main.py                    # Giriş noktası
├── requirements.txt
├── assets/
│   └── ikon.ico               # Uygulama simgesi
├── app/
│   ├── theme.py               # Renk paleti ve QSS
│   ├── version.py             # Sürüm bilgisi
│   ├── database.py            # SQLite bağlantısı ve şema
│   ├── importer.py            # Excel okuma/şablon motoru
│   ├── kullanim_kilavuzu.py   # Ana Sayfa'daki kullanım kılavuzu metni
│   ├── main_window.py
│   ├── utils/                 # Güncelleme kontrolü
│   ├── widgets/
│   │   ├── sidebar.py         # Akordeon sol menü
│   │   └── donem_secici.py    # Ay/yıl ve tarih aralığı seçici
│   └── pages/                 # Tüm modüller
│       ├── dashboard.py
│       ├── routes.py
│       ├── vehicles.py
│       ├── students.py
│       ├── attendance.py
│       ├── signature.py
│       ├── tracking.py        # Aylık Taşıma Takibi (Normal / Özel Eğitim)
│       ├── inspection.py
│       ├── documents.py
│       └── settings.py
```

---

## 📝 Sürüm Notları

### v0.3.0
- **Aylık Taşıma Takibi:** Normal Taşıma ve Özel Eğitim Taşıma bölümleri, sorumlu taşıt seçimi ve ihale sırası, hızlı doldurma, toplu gün işaretleme, taşıt başına not
- **Rehber Personel takibi** ve raporu (özel eğitim taşımasında)
- Güzergahlar sayfasına **Özel Eğitim** işareti
- Şoför İmza Föyü için **tarih aralığı** seçimi
- Yeni **ay/yıl seçici**; sol menüde akordeon yapı
- Ana Sayfa'ya adım adım **kullanım kılavuzu**
- Veritabanı yedekleme/geri yükleme/sıfırlama yeniden yazıldı (açık dosya kilidi sorunu giderildi, otomatik yedek eklendi)
- Excel güzergah/araç şablonları ve içe aktarma tamamlandı
- Hata düzeltmeleri: boş T.C. ile birden fazla öğrenci ekleme, tablo sütun genişlikleri, müdür adının föye yansıması, liste yenileme
- Tek dosyalık `.exe` desteği ve uygulama simgesi

---

## 🤝 Katkıda Bulunma

1. Bu depoyu fork'layın
2. Yeni bir özellik dalı açın (`git checkout -b ozellik/yeni-ozellik`)
3. Değişikliklerinizi commit'leyin (`git commit -m 'Yeni özellik eklendi'`)
4. Dalı push'layın (`git push origin ozellik/yeni-ozellik`)
5. Pull Request açın

Hata bildirimi veya özellik talebi için **Issues** sekmesini kullanabilirsiniz.

---

## 📄 Lisans

Bu proje MIT Lisansı altında yayınlanmıştır. Detaylar için [LICENSE](LICENSE) dosyasına bakınız.

---

## 👨‍💻 Geliştirici

**Kurufasulye02**

GitHub: [@kurufasulye02](https://github.com/kurufasulye02)

<p align="center">
  <i>Taşımalı eğitimde okulların işini kolaylaştırmak için ❤️ ile geliştirildi.</i>
</p>
