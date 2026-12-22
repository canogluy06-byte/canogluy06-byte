# Profil tasarım varlıkları

Profil sayfası bir **kartpostal** gibi kurulmuştur. Bu klasördeki bütün SVG'ler
elle yazılmış ve koddan üretilmiştir; hiçbir üçüncü parti görsel servisine,
dış yazı tipine ya da dış isteğe bağımlı değildir.

```bash
python assets/kartpostal.py   # ön yüz, arka yüz, pullar, etiketler
python assets/generate.py     # yetkinlik matrisi ve mimari şeması
```

| Dosya | İçerik |
|---|---|
| `kart-on-gece.svg`, `kart-on-gunduz.svg` | Kartpostalın ön yüzü: Ankara silueti. Koyu temada gece, açık temada gündüz |
| `kart-arka.svg` | Arka yüz: uçak postası kenarı, mesaj, pul, posta damgası, adres satırları |
| `pul-*.svg` | Her depo için bir pul (README'de depoya bağlanır) |
| `etiket-*.svg` | İletişim için bavul etiketleri |
| `yetkinlik-*.svg` | Yetkinlik × sistem kanıt matrisi |
| `profile-systems-*.svg` | Tek API / üç istemci mimari şeması |

Yeni bir depo eklemek için `kartpostal.py` içindeki `PULLAR` listesine bir satır
eklemek ve README'ye bağlantısını koymak yeter.

## Tasarım kuralları

Bunlar keyfi tercih değil, bu varlıklar geliştirilirken **canlıda karşılaşılıp
teşhis edilen** kısıtlardır.

**Görünürlük animasyona bağlanmaz.** Kartın taban hâli eksiksizdir; yıldızların
kırpışması, vinç yükünün sallanması, bulutların süzülmesi yalnızca süstür.
Animasyon hiç çalışmasa da (indirgenmiş hareket tercihi, statik önizleme, eski
render) hiçbir bilgi kaybolmaz. `prefers-reduced-motion` ayrıca onurlandırılır.

**Aynı ögede CSS `transform` ile SVG `transform` özniteliği kullanılmaz.**
CSS özelliği sunum özniteliğini ezer: `transform: none` ile biten bir animasyon,
`transform="translate(...)"` taşıyan bir `<g>`'yi orijine düşürür. Bu yüzden
konumlandırma dış `<g>`'de, animasyon iç `<g>`'de durur.

**Yazı genişliği yazı tipine bırakılmaz.** Dış yazı tipi yüklenmediği için kart
her sistemde o sistemin serif yazı tipiyle çizilir. Taşma riski olan satırlarda
(`textLength`) genişlik sabitlenir; böylece isim her yerde aynı yeri kaplar.

**Rastgelelik sabit tohumludur.** Binalar, pencereler ve yıldızlar rastgele
dizilir ama tohum sabittir; üretici her çalıştığında aynı dosya çıkar ve
depoda gereksiz fark oluşmaz.

**Dosya adı sabit kalıp içerik değişirse GitHub'ın `/raw/` uç noktası eski
sürümü servis etmeye devam edebilir.** `?v=` sorgu parametresi bu önbelleği
kırmaz. Böyle bir durumda dosya adını değiştirin.
