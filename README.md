<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="assets/kart-on-gece-v2.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/kart-on-gunduz-v2.svg">
  <img src="assets/kart-on-gece-v2.svg" alt="Ankara'dan selamlar: Yunus Emre Canoğlu. Kurumsal iş yazılımı; backend, masaüstü ve saha sistemleri." width="100%">
</picture>

<p align="center">
  <sub>Bu kart canlı: bir dakika bekle. Gün batar, pencereler yanar, Atakule'nin feneri döner, sonra yeniden sabah olur. Koyu temada geceden, açık temada gündüzden başlar.</sub>
</p>

<img src="assets/kart-arka-v2.svg" alt="Kartpostalın arka yüzü. Merhaba, kurumsal iş yazılımı geliştiriyorum. Derdim demo değil; üretimde çalışan, bakımı yapılan, gerçek kullanıcısı olan sistemler. Yazdığım ERP bir mühendislik firmasında her gün on kadar istemciyle çalışıyor. Sunucusunu, ağını, yedeğini de ben kurdum. Yazılım yalnızca kodlanmaz, işletilir. Yunus." width="100%">

<p align="center">
  <a href="https://www.linkedin.com/in/yunuscngluu"><img src="assets/etiket-linkedin-v2.svg" alt="LinkedIn: in/yunuscngluu" width="220"></a>
  <a href="mailto:canogluy06@gmail.com"><img src="assets/etiket-eposta-v2.svg" alt="E-posta gönder" width="220"></a>
  <a href="https://github.com/canogluy06-byte?tab=repositories"><img src="assets/etiket-depolar-v2.svg" alt="Tüm depolar" width="220"></a>
</p>

<img src="assets/bant-v2.svg" alt="Teknolojiler: .NET 10, C#, Clean Architecture, PostgreSQL, REST API, WinForms, PWA, PHP 8, Unity, SQLite, JWT" width="100%">

## Pul koleksiyonu

Her pul bir depo. Tıkla, zarfı aç.

<p align="center">
  <a href="https://github.com/canogluy06-byte/dotnet-erp-clean-architecture"><img src="assets/pul-erp-v2.svg" alt="ERP Suite: .NET 10, Clean Architecture, PostgreSQL, PWA" width="190"></a>
  <a href="https://github.com/canogluy06-byte/Ordinaryunus"><img src="assets/pul-ordinaryunus-v2.svg" alt="Ordinaryunus: C#, WinForms, WebView2" width="190"></a>
  <a href="https://github.com/canogluy06-byte/winforms-finance-tracker"><img src="assets/pul-finans-v2.svg" alt="Finans Takip: .NET 8, WinForms, SQLite" width="190"></a>
  <a href="https://github.com/canogluy06-byte/unity-idle-music-game"><img src="assets/pul-muzik-v2.svg" alt="Idle Music Game: Unity, C#, çalışma zamanında kurulan arayüz" width="190"></a>
  <a href="https://github.com/canogluy06-byte/php-blog-cms"><img src="assets/pul-blog-v2.svg" alt="Flat-File Blog: PHP, JSON, veritabanısız" width="190"></a>
  <a href="https://github.com/canogluy06-byte/csharp-stock-inventory"><img src="assets/pul-stok-v2.svg" alt="Stok ve Ön Muhasebe: C#, tek dosya" width="190"></a>
  <a href="https://github.com/canogluy06-byte/job-application-tracker"><img src="assets/pul-belge-v2.svg" alt="Belge Üretimi: Node.js, JSON'dan Word belgesi" width="190"></a>
  <a href="https://github.com/canogluy06-byte/php-corporate-website"><img src="assets/pul-web-v2.svg" alt="Kurumsal Web Sitesi: PHP, JavaScript, yönetim paneli" width="190"></a>
</p>

| Pul | Ne işe yarar |
|:--|:--|
| **[ERP Suite](https://github.com/canogluy06-byte/dotnet-erp-clean-architecture)** | Şantiye yönetimi için uçtan uca kurumsal sistem. Tek API üç istemciyi besler: REST servis, WinForms masaüstü ve kurulabilir PWA. Puantaj, hakediş, malzeme talep onayı, depo, rol bazlı yetki. |
| **[Ordinaryunus](https://github.com/canogluy06-byte/Ordinaryunus)** | Yapay zekâ ekibini ve Obsidian ikinci beynini tek ekrandan yöneten şifreli Windows uygulaması: onay kapısı, kaldığı yerden devam eden işler, beyin haritası. |
| **[Finans Takip](https://github.com/canogluy06-byte/winforms-finance-tracker)** | Çek ve senet vade takvimi. Takvim hücreleri hazır kontrol değil, kendi `OnPaint` çizimleri. Arşiv, vade bildirimi, zamanlanmış otomatik yedek. |
| **[Idle Music Game](https://github.com/canogluy06-byte/unity-idle-music-game)** | Unity idle oyun prototipi. Arayüzün tamamı çalışma zamanında C# ile kurulur; düzen kaynaktan birebir yeniden üretilir. |

<br/>

<details>
<summary><b>Kartın arkasına sığmayanlar: mühendislik notları</b></summary>

<br/>

### Yetkinlik × Sistem

Yetkinlik listesi yerine **kanıt tablosu**: her satırın hangi sistemde fiilen uygulandığı.

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="assets/yetkinlik-koyu.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/yetkinlik-acik.svg">
  <img src="assets/yetkinlik-koyu.svg" alt="Yetkinlik ve sistem matrisi" width="100%">
</picture>

### Mimari

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="assets/profile-systems-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/profile-systems-light.svg">
  <img src="assets/profile-systems-dark.svg" alt="Sistem mimarisi: tek API, üç istemci" width="100%">
</picture>

Bağımlılıklar içeri doğru akar: `Domain` veritabanını, web çatısını veya arayüzü tanımaz. Pratik kazancı şu: puantaj hesabı değiştiğinde masaüstü, mobil ve tarayıcı **aynı anda** doğru davranır; üç ayrı yerde düzeltme yapılmaz.

### Mühendislik prensipleri

| | |
|:--|:--|
| **Gizli bilgi koda girmez** | Kimlik bilgileri ortam değişkenlerinden okunur; depolarda yalnızca `.env.example` bulunur. Bu profildeki depoların hiçbirinde parola, anahtar veya müşteri verisi yoktur. |
| **Tek kaynak, çok istemci** | İş kuralı bir kez yazılır; masaüstü, mobil ve web aynı sözleşmeyi tüketir. Kural değişirse üç yerde değil, bir yerde değişir. |
| **Veri kaybı varsayılan değildir** | Finansal ve operasyonel kayıtlarda yedekleme bir menü öğesi değil, zamanlanmış bir servistir. |
| **Bağımlılık bilinçli seçilir** | Sekiz yazılık bir blog için veritabanı sunucusu gerekmez; on istemcili bir ERP için tam katmanlı mimari gerekir. Aynı cevabı her soruya vermiyorum. |
| **Görsel de koddur** | Bu sayfadaki kartpostal, pullar ve şemalar dış servisten gelmiyor: depoda duran, [tek bir Python dosyasından üretilen](assets/kartpostal.py), elle yazılmış SVG'ler. Üçüncü parti bir servis düştüğünde profil bozulmaz. |

</details>

<br/>

<p align="center">
  <sub>Müşteri işlerinin depoları <b>portfolyo sürümüdür</b>: kimlik bilgileri, personel kayıtları, tedarikçi ve fiyat bilgileri ile marka varlıkları kaldırılmış, yerlerine jenerik demo değerleri konmuştur. Mimari, kod ve arayüz değişmemiştir.</sub>
</p>
