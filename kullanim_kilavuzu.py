# app/kullanim_kilavuzu.py
# Ana Sayfa'daki "Nasıl Kullanılır?" metni. Metni değiştirmek için sadece bu dosyayı düzenleyin.

KILAVUZ_HTML = """
<style>
  h3 { color:#12385A; margin:14px 0 4px 0; font-size:15px; }
  p, li { color:#374151; font-size:13px; line-height:150%; }
  ol, ul { margin-top:2px; margin-bottom:2px; }
  .ipucu { background:#E6FAFA; border-left:4px solid #00D2D3; padding:6px 10px; color:#0C2740; }
  .uyari { background:#FFF7E6; border-left:4px solid #F59E0B; padding:6px 10px; color:#7C4A03; }
  b.yol { color:#12385A; }
</style>

<p>Program ilk kez kullanılırken aşağıdaki adımları <b>sırasıyla</b> uygulayın. Kurulum bir kez yapılır;
sonrasında her ay yalnızca <b>7., 8. ve 9. adımlar</b> tekrarlanır.</p>

<h3>1. Kurum bilgilerini girin</h3>
<ol>
  <li>Bu sayfadaki <b>Kurum / Okul Bilgileri</b> alanına okul adını, müdür yardımcısı ve müdür adını yazın.</li>
  <li><b>Bilgileri Kaydet</b> butonuna basın.</li>
</ol>
<p>Bu bilgiler çizelge başlıklarında ve imza alanlarında kullanılır.</p>

<h3>2. Güzergahları yükleyin</h3>
<ol>
  <li>MEBBİS'e girin: <b class="yol">Taşımalı Öğrenci Modülü → Çatı yazılıma geçiş → Servise Yerleştirilen Öğrenciler</b>.</li>
  <li><b>Excel Dışa Aktar</b> ile <b>ogrenci-raporu.xlsx</b> dosyasını indirin.</li>
  <li>Programda <b>Güzergahlar</b> sekmesine geçip <b>Excel'den Güzergah Yükle</b> ile bu dosyayı seçin.</li>
</ol>
<p class="ipucu">MEBBİS dosyanız yoksa <b>Boş Şablon İndir</b> ile şablonu alıp güzergah adlarını yazarak yükleyebilir
ya da güzergahları formdan tek tek ekleyebilirsiniz.</p>
<p class="ipucu">Özel eğitim öğrencisi taşıyan güzergahların satırındaki <b>Özel Eğitim</b> kutusunu işaretleyin.
Bu güzergahlar Aylık Taşıma Takibi'nde <b>Özel Eğitim Taşıma</b> bölümünde izlenir; işaretlenmeyenler <b>Normal Taşıma</b> bölümüne düşer.</p>

<h3>3. Öğrencileri aktarın</h3>
<ol>
  <li><b>e-Okul - Öğrenci İşlemleri - Yazdır</b>'dan IOG02015 Taşımalı Öğrenci Listesini <b>.XLS</b> olarak indirin.</li>
  <li><b>Öğrenciler</b> sekmesinde <b>e-Okul Taşımalı Öğrenci Raporu Yükle (.XLS)</b> ile yükleyin. Okul numarası ve sınıf bilgileri gelir.</li>
  <li>Ardından 2. adımdaki <b>ogrenci-raporu.xlsx</b> dosyasını <b>Çatı Yazılım Raporu Yükle (.XLSX)</b> ile yükleyin.
      T.C. kimlik, veli bilgileri ve öğrencinin güzergahı eşleştirilir.</li>
</ol>
<p class="ipucu">Dosyaları tekrar yüklemek güvenlidir: mevcut öğrenciler çoğaltılmaz, yalnızca eksik bilgileri tamamlanır.
Listede olmayan bir öğrenciyi formdan elle ekleyebilirsiniz.</p>

<h3>4. Araç ve şoför bilgilerini girin</h3>
<ol>
  <li><b>Araçlar &amp; Şoförler</b> sekmesinde <b>Şablon İndir</b>'e basın. Şablon, sistemdeki tüm güzergahlar yazılı olarak gelir.</li>
  <li>Her güzergahın karşısına plaka, şoför adı, telefon, görevli öğretmen ve diğer bilgileri yazıp kaydedin.</li>
  <li><b>Excel'den Araç Yükle</b> ile dosyayı geri yükleyin.</li>
</ol>
<p class="ipucu">Tek bir aracı değiştirmek için tablodan seçip formdan <b>Ekle / Güncelle</b> butonunu kullanabilirsiniz.
Şablonda boş bıraktığınız hücreler mevcut bilgiyi silmez.</p>

<h3>5. Sorumlu olduğunuz taşıtları belirleyin</h3>
<p>Okula gelen tüm taşıtlardan sorumlu olabileceğiniz gibi, ilçenin planlamasına göre yalnızca bir kısmından da sorumlu olabilirsiniz.</p>
<ol>
  <li>Sol menüde <b>Aylık Taşıma Takibi</b>'ne tıklayın, açılan <b>Normal Taşıma</b> veya <b>Özel Eğitim Taşıma</b> sayfasında
      <b>Sorumlu Taşıtlar</b> butonuna basın.</li>
  <li>Tüm taşıtlardan sorumluysanız <b>Tümünü seç</b>'i işaretleyin; değilse listeden yalnızca sorumlu olduklarınızı seçin.</li>
  <li><b>▲ Yukarı / ▼ Aşağı</b> butonlarıyla taşıtları <b>ihaledeki hat sırasına</b> dizin ve <b>Kaydet</b>'e basın.</li>
</ol>
<p class="ipucu">Seçim ve sıralama kalıcıdır, her ay yeniden yapmanız gerekmez. Liste iki bölümde ortaktır;
her taşıt, güzergahının <b>Özel Eğitim</b> işaretine göre ilgili bölümde görünür (listede <b>Tür</b> sütunundan da bakabilirsiniz).</p>

<h3>6. Eksikleri kontrol edin</h3>
<p>Bu sayfanın üstündeki <b>Sistem Durumu</b> kartı <b>Hazır ✅</b> olana kadar yukarıda listelenen eksikleri tamamlayın.
Araç atanmamış veya öğrencisi olmayan güzergahlar burada görünür.</p>

<h3>7. Aylık çizelgeleri hazırlayın <span style="color:#00A8A9;">(her ay)</span></h3>
<ol>
  <li><b>Öğrenci Yoklama Çizelgesi</b> sekmesinde üstteki ay seçicide <b>‹ ›</b> oklarıyla ayı değiştirin ya da ortadaki
      ay adına tıklayıp açılan takvimden <b>ay</b> ve <b>yıl</b>ı seçin.</li>
  <li>Soldaki listeden güzergahları işaretleyin (<b>Tümünü seç</b> ile hepsini seçebilirsiniz).
      Bir satıra tıkladığınızda sağda önizlemesi görünür.</li>
  <li><b>Seçilenleri PDF Yap</b> ya da <b>Seçilenleri Yazdır</b>'a basın. Birden fazla güzergah seçtiyseniz
      <b>tek PDF</b> veya <b>her güzergah ayrı PDF</b> seçeneklerinden birini seçin.</li>
  <li>Aynı işlemi <b>Şoför İmza Çizelgesi</b> sekmesinde tekrarlayın. Doğrudan temin ile yürütülen ya da farklı bir sebeple eksik yapılacak taşıma işlemlerinde tarih aralığını seçerek listenizde gereksiz satırları kaldırabilirsiniz.
      Bunun için <b>Tarih aralığı</b> düğmesine basıp başlangıç ve bitiş tarihini seçin (en fazla 31 gün); düğme kapalıyken ayın tamamı kullanılır.</li>
</ol>
<p class="ipucu">Tek PDF yazıcıdan hepsini bir seferde basmak için, ayrı PDF'ler ise şoförlere veya ilgili okula
göndermek için uygundur.</p>

<h3>8. Aylık taşıma takip çizelgesini doldurun <span style="color:#00A8A9;">(her ay sonu)</span></h3>
<p>Ay boyunca imzalatılan şoför imza föylerine bakarak ilçeye gönderilen <b>Taşımalı Eğitim Öğrenci Servisi Takip Çizelgesi</b>'ni hazırlarsınız.</p>
<ol>
  <li>Sol menüde <b>Aylık Taşıma Takibi</b>'ni açın. Özel eğitim dışındaki taşıtlar için <b>Normal Taşıma</b>,
      özel eğitim taşıtları için <b>Özel Eğitim Taşıma</b> sayfasına geçin ve üstten ayı seçin.</li>
  <li><b>Hafta İçini Doldur</b> butonu, hafta içine denk gelen boş günlere <b>+</b> koyar.</li>
  <li>Taşıma yapılmayan günler için hücreye tıklayın: boş → <b>+</b> → <b>−</b> → boş şeklinde değişir.
      Hafta sonu taşıma yapıldıysa o günün hücresine tıklayıp <b>+</b> koyun.</li>
  <li>Tatil, bayram gibi tüm taşıtlar için geçerli günlerde <b>gün başlığına sağ tıklayıp</b> o günü toplu olarak <b>−</b> yapın.</li>
  <li>Taşınmayan günlerin sebebini (araç arızası, izin vb.) satırın sonundaki <b>Not</b> hücresine çift tıklayıp yazın; rapora basılır.</li>
  <li><b>Önizle</b>, <b>PDF</b> veya <b>Yazdır</b> ile çizelgeyi alın.</li>
</ol>
<p><b>Özel Eğitim Taşıma</b> sayfasında iki sekme vardır: <b>Taşıt Şoförü</b> ve <b>Rehber Personel</b>.</p>
<ul>
  <li>Rehber personel her taşıtta bulunmaz. <b>Rehber Personel</b> sekmesinde yalnızca rehberi olan taşıtların
      <b>Adı Soyadı</b> ve <b>T.C.</b> hücrelerine çift tıklayıp bilgileri yazın.</li>
  <li><b>Tümünü Doldur</b> butonu, rehber personeli girilmiş taşıtlarda ayın her gününe (hafta sonu dahil) <b>+</b> koyar.
      Devamsızlık olan günleri tıklayıp <b>−</b> yapın.</li>
  <li>Rehber çizelgesine yalnızca rehber personeli girilmiş taşıtlar yazdırılır.</li>
</ul>
<p class="ipucu"><b>Hafta İçini Doldur</b> ve <b>Tümünü Doldur</b> yalnızca <b>boş</b> hücreleri doldurur; elle yaptığınız
<b>+</b> / <b>−</b> işaretleri korunur. Çizelgede satır sayısı, sorumlu olduğunuz taşıt sayısı kadardır.</p>

<h3>9. Ay sonunda hakediş</h3>
<p>Doldurulup imzalanan şoför imza föylerinde gün sayısı ve varsa ceza günleri elle yazılır, müdür onayına sunulur.
İmza föylerini ay başında boş olarak alıp ay boyunca imzalatabilirsiniz.</p>

<h3>10. Denetim ve diğer belgeler <span style="color:#6B7280;">(gerektiğinde)</span></h3>
<ul>
  <li><b>Denetim Modülü:</b> Güzergahı seçin, kontrol maddelerini Evet/Hayır olarak işaretleyin ve <b>PDF Kaydet</b> ile çıktı alın.
      Elle doldurmak için <b>Boş Formu İndir</b>'i kullanabilirsiniz.</li>
  <li><b>Çıktılar:</b> Öğrenci açık rıza onaylarını ve toplu yoklama / imza föylerini buradan üretebilirsiniz.</li>
</ul>
<p class="uyari">Denetim formundaki işaretlemeler şimdilik programa kaydedilmez. Denetimi bitirdikten sonra mutlaka
<b>PDF Kaydet</b> ile çıktısını alın.</p>

<h3>11. Yedekleme</h3>
<ul>
  <li>Ayda en az bir kez <b>Ayarlar → Veritabanını Yedekle</b> ile yedek alın ve yedeği USB bellek gibi ikinci bir yerde saklayın.</li>
  <li>Bilgisayar değiştirdiğinizde yeni bilgisayarda <b>Yedekten Geri Yükle</b> ile verilerinizi taşıyabilirsiniz.</li>
  <li>Sıfırlama ve geri yükleme öncesinde program otomatik yedek alır (<b>yedekler</b> klasörü).</li>
  <li>Program tek dosyalık <b>.exe</b> olarak çalışıyorsa veriler <b>%APPDATA%&#92;ServisTakip</b> klasöründe saklanır
      (klasörü açmak için Windows'ta <b>Win + R</b> tuşlarına basıp <b>%APPDATA%</b> yazabilirsiniz).</li>
</ul>
<p class="uyari">Veritabanında öğrencilerin T.C. kimlik numaraları ve veli telefonları bulunur. Yedek dosyalarını
kişisel veri olarak saklayın, paylaşmayın.</p>

<h3>Yeni eğitim-öğretim yılında</h3>
<p>Servis ihalesi ve güzergahlar değiştiyse önce yedek alın, ardından <b>Güzergahlar</b> ve <b>Öğrenciler</b> sekmelerindeki
<b>Tümünü Sil</b> ile eski kayıtları temizleyip 2–5. adımları yeni dosyalarla tekrarlayın.
Özel eğitim işaretlerini, sorumlu taşıtları ve rehber personel bilgilerini de yeni döneme göre güncelleyin.</p>
"""
