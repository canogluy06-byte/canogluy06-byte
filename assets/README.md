# Profil tasarım varlıkları

Profil sayfası bir **kartpostal** gibi kurulmuştur. Bu klasördeki bütün SVG'ler
elle yazılmış ve koddan üretilmiştir; hiçbir üçüncü parti görsel servisine,
dış yazı tipine ya da dış isteğe bağımlı değildir.

```bash
python assets/kartpostal.py   # ön yüz, arka yüz, bant, pullar, etiketler
python assets/generate.py     # yetkinlik matrisi ve mimari şeması
```

| Dosya | İçerik |
|---|---|
| `kart-on-gece-v2.svg`, `kart-on-gunduz-v2.svg` | Ön yüz: Ankara silueti. Kartta zaman akar, bir dakikada bir gün. İki dosya aynı günü oynatır; koyu temadaki geceden, açık temadaki gündüzden başlar |
| `kart-arka-v2.svg` | Arka yüz: uçak postası kenarı yürür, pul yapışır, damga vurulur, mesaj satır satır yazılır |
| `bant-v2.svg` | Kayan teknoloji şeridi |
| `pul-*-v2.svg` | Her depo için bir pul; hafifçe sallanır, simgesi kendi küçük hareketini yapar |
| `etiket-*-v2.svg` | İletişim için ipinde sallanan bavul etiketleri |
| `yetkinlik-*.svg` | Yetkinlik × sistem kanıt matrisi |
| `profile-systems-*.svg` | Tek API / üç istemci mimari şeması |

Yeni bir depo eklemek için `kartpostal.py` içindeki `PULLAR` listesine bir satır
eklemek ve README'ye bağlantısını koymak yeter.

## Tasarım kuralları

Bunlar keyfi tercih değil, bu varlıklar geliştirilirken **canlıda karşılaşılıp
teşhis edilen** kısıtlardır.

**Bilgi taşıyan hiçbir şeyin taban hâli gizli değildir.** Animasyon hiç
çalışmasa da (indirgenmiş hareket tercihi, statik önizleme, eski render) kart
eksiksiz okunur. Mesajın "yazılma" efekti bu yüzden CSS ile değil SMIL ile
yapılır: kırpma alanının taban genişliği tamdır, animasyon başlarsa sıfırdan
açar. `prefers-reduced-motion` ayrıca onurlandırılır.

**Hareket JavaScript'siz ve dış kaynaksızdır.** GitHub SVG'yi `<img>` olarak
gösterir; orada betik çalışmaz, dış dosya yüklenmez. Bütün hareket SVG'nin
içindeki CSS `@keyframes` ve SMIL ile yapılır.

**Dönme ve büyüme, merkezi (0,0) olan bir iç `<g>`'de yapılır.**
`transform-origin` SVG'de görüntüleyiciden görüntüleyiciye farklı
yorumlanabildiği için ona güvenilmez: öge önce `translate` ile yerine konur,
içindeki `<g>` kendi orijini çevresinde döner.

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
kırmaz. Bu yüzden üretici dosya adlarına bir sürüm eki koyar (`SURUM = "v2"`);
içerik değişince eki artırın ve README'deki adları da güncelleyin.
