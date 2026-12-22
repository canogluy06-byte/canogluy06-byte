# -*- coding: utf-8 -*-
"""
Kartpostal profil varlıkları üreticisi (hareketli sürüm).

Profil sayfası bir kartpostal gibi kurulur:
  - ön yüz   : Ankara silueti. Kartta zaman akar: bir dakikada bir gün. Gün batar,
               pencereler yanar, Atakule'nin feneri döner, uçak ayın önünden geçer.
               Koyu temada geceden, açık temada gündüzden başlar.
  - arka yüz : uçak postası kenarı yürür, pul yapışır, damga vurulur, mesaj
               satır satır kendi kendine yazılır.
  - bant     : kayan teknoloji şeridi.
  - pullar   : her depo için tıklanabilir, hafifçe sallanan, simgesi canlı bir pul.
  - etiketler: iletişim için ipinde sallanan bavul etiketleri.

Dış yazı tipi, dış servis, dış istek, JavaScript YOK. Hepsi bu dosyadan üretilir:

    python assets/kartpostal.py

DAYANIKLILIK KURALLARI (canlıda öğrenildi, assets/README.md'de anlatılıyor):
  1. Bilgi taşıyan hiçbir şeyin taban hâli gizli değildir. Animasyon hiç çalışmazsa
     (indirgenmiş hareket, eski görüntüleyici) kart eksiksiz ve okunur görünür.
     Mesajın yazılma efekti SMIL ile yapılır: taban genişlik tamdır, animasyon
     başlarsa sıfırdan açar.
  2. Aynı öğede CSS transform ile SVG transform özniteliği birlikte kullanılmaz.
     Konum dış <g>'de, animasyon iç <g>'de durur. Dönme ve büyüme, merkezi (0,0)
     olan bir iç <g>'de yapılır; transform-origin'e güvenilmez.
  3. Rastgelelik sabit tohumludur: her çalıştırma aynı dosyayı üretir.
  4. İçerik değişince dosya adı da değişir (SURUM): GitHub eski dosyayı önbellekte tutar.
"""
import math
import os
import random

CIKTI = os.path.dirname(os.path.abspath(__file__))
SURUM = "v2"           # içerik değiştiğinde artır; README'deki adlar da değişir

SERIF = "Georgia, Cambria, Times New Roman, DejaVu Serif, serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, Menlo, monospace"

KAGIT = "#F4ECD6"      # kart kâğıdı
KAGIT_KENAR = "#D9CBA4"
MUREKKEP = "#24345C"   # dolma kalem mavisi (el yazısı)
BASKI = "#6F6652"      # soluk matbaa yazısı
DAMGA = "#34343F"      # posta damgası mürekkebi
KREM = "#F8F0DA"

GUN = 60               # saniye: kartta bir tam gün

# Ön yüzün iki sahnesi. Geometri ortak, yalnız renk ve gök cisimleri değişir.
GECE = dict(
    ad="gece",
    gok=[(0, "#070B24"), (0.30, "#1A1650"), (0.50, "#43286E"), (0.62, "#8E4479"),
         (0.70, "#E07E5E"), (0.76, "#F6B26B"), (1, "#F6B26B")],
    uzak_tepe="#5A3468", sehir_arka="#3A2560", sehir_on="#1B1440",
    orta_tepe="#130F30", on_tepe="#0A0C20",
    pencere="#FFD98A", gok_yazi="#F6EEDB",
)
GUNDUZ = dict(
    ad="gunduz",
    gok=[(0, "#4A9EDE"), (0.40, "#9CCFF0"), (0.66, "#F3E9CF"), (0.76, "#F8E2B4"), (1, "#F8E2B4")],
    uzak_tepe="#A9C9C4", sehir_arka="#8FB0C2", sehir_on="#5C8299",
    orta_tepe="#3C6B62", on_tepe="#1E3F4A",
    pencere="#E6F1F6", gok_yazi="#16344C",
)


def n(x):
    """Sayıyı kısa yazar: 12.0 -> 12, 12.345 -> 12.35"""
    return f"{x:.2f}".rstrip("0").rstrip(".")


def ortak_defs():
    """Kâğıt dokusu ve yumuşak gölgeler: bütün varlıklarda aynı."""
    return '''
    <filter id="doku" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="11"/>
      <feColorMatrix type="matrix" values="0 0 0 0 0.36  0 0 0 0 0.28  0 0 0 0 0.14  0 0 0 0.17 0"/>
      <feComposite operator="in" in2="SourceGraphic"/>
    </filter>
    <filter id="golge" x="-10%" y="-10%" width="120%" height="130%">
      <feGaussianBlur stdDeviation="9"/>
    </filter>
    <filter id="golge-kucuk" x="-15%" y="-15%" width="130%" height="130%">
      <feGaussianBlur stdDeviation="3.4"/>
    </filter>'''


AZ_HAREKET = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


# ═══════════════════════════ ÖN YÜZ: ANKARA ═══════════════════════════
def binalar(rnd, x0, x1, taban, hmin, hmax, renk, pencere=None, gece=True, bosluklar=()):
    """Rastgele yükseklikte bina dizisi. bosluklar: (sol, sağ) aralıklarına bina konmaz.
    İki sahnede aynı tohumla çağrılır; rastgele sayı tüketimi sahneden bağımsızdır."""
    s, x = "", x0
    while x < x1:
        w = rnd.randint(30, 60)
        h = rnd.randint(hmin, hmax)
        cikinti, cw, cx_, anten, ax_ = rnd.random(), rnd.randint(8, 16), rnd.random(), rnd.random(), rnd.random()
        bos = any(a < x + w and x < b for a, b in bosluklar)
        ust = taban - h
        if not bos:
            s += f'<rect x="{x}" y="{ust}" width="{w}" height="{h + 30}" fill="{renk}"/>'
            if cikinti < 0.35:   # çatıda küçük çıkıntı (asansör kulesi, su deposu)
                s += f'<rect x="{n(x + 3 + cx_ * (w - cw - 6))}" y="{ust - 7}" width="{cw}" height="8" fill="{renk}"/>'
            if anten < 0.18:
                ax = n(x + 6 + ax_ * (w - 12))
                s += f'<path d="M{ax} {ust} V{ust - 16}" stroke="{renk}" stroke-width="1.5"/>'
        if pencere:
            for py in range(ust + 9, taban - 6, 11):
                for px in range(x + 6, x + w - 8, 9):
                    r = rnd.random()
                    if bos:
                        continue
                    if gece:
                        if r < 0.42:
                            kip = ' class="p2"' if r < 0.035 else ""
                            s += f'<rect{kip} x="{px}" y="{py}" width="4" height="5" fill="{pencere}"/>'
                    elif r < 0.75:
                        s += f'<rect x="{px}" y="{py}" width="4" height="5" fill="{pencere}" opacity="0.5"/>'
        x += w + rnd.choice([0, 0, 2, 5])
    return s


def atakule(t, gece):
    """Ankara'nın simgesi: ince gövde, tepsi gibi seyir katı, kubbe ve anten."""
    c = t["sehir_on"]
    cx = 262
    s = f'<g fill="{c}">'
    s += f'<path d="M{cx - 7} 362 L{cx - 4.5} 224 H{cx + 4.5} L{cx + 7} 362 Z"/>'
    s += f'<ellipse cx="{cx}" cy="224" rx="15" ry="5"/>'
    s += f'<path d="M{cx - 36} 204 Q{cx} 190 {cx + 36} 204 Q{cx + 30} 219 {cx} 221 Q{cx - 30} 219 {cx - 36} 204 Z"/>'
    s += f'<path d="M{cx - 25} 199 Q{cx} 172 {cx + 25} 199 Z"/>'
    s += f'<rect x="{cx - 3}" y="166" width="6" height="18"/>'
    s += f'<path d="M{cx} 168 V134" stroke="{c}" stroke-width="2.2"/>'
    s += '</g>'
    for i in range(11):   # seyir katının ışıklı pencere şeridi
        px = cx - 30 + i * 6
        py = 205.5 + 2.2 * math.sin(math.pi * i / 10)
        op = "1" if gece else "0.55"
        s += f'<rect x="{n(px)}" y="{n(py)}" width="3.6" height="3.4" fill="{t["pencere"]}" opacity="{op}"/>'
    kip = ' class="fener"' if gece else ""
    s += f'<circle{kip} cx="{cx}" cy="133" r="3" fill="#FF5A4A"/>'
    return s


def santiye(t, gece):
    """Şantiye: kule vinç ve yükselen bina iskeleti. ERP'nin doğduğu yer."""
    c = t["sehir_on"]
    s = f'<g stroke="{c}" fill="none" stroke-linecap="round" stroke-linejoin="round">'
    for kx in range(764, 856, 18):     # kolonlar
        s += f'<path d="M{kx} 362 V268" stroke-width="2.6"/>'
    for ky in range(268, 362, 16):     # döşemeler
        s += f'<path d="M762 {ky} H856" stroke-width="2.2"/>'
    s += '<path d="M734 362 V166 M742 362 V166" stroke-width="2"/>'      # vinç gövdesi
    zig = "M734 362"
    for i, y in enumerate(range(350, 166, -12)):
        zig += f" L{742 if i % 2 == 0 else 734} {y}"
    s += f'<path d="{zig}" stroke-width="1.1"/>'
    s += '<path d="M742 161 H902 M742 168 H898 L902 161" stroke-width="1.8"/>'   # bom
    zig = "M742 168"
    for i, x in enumerate(range(752, 900, 10)):
        zig += f" L{x} {161 if i % 2 == 0 else 168}"
    s += f'<path d="{zig}" stroke-width="1"/>'
    s += '<path d="M734 164 H686" stroke-width="2.2"/>'                           # denge kolu
    s += '<path d="M734 164 L738 138 L742 164" stroke-width="1.8"/>'              # tepe
    s += '<path d="M738 138 L880 161 M738 138 L690 164" stroke-width="1"/>'       # gergiler
    s += '</g>'
    s += f'<rect x="729" y="158" width="18" height="11" rx="1.5" fill="{c}"/>'    # kabin
    s += f'<rect x="684" y="164" width="18" height="13" fill="{c}"/>'             # denge ağırlığı
    kip = ' class="fener"' if gece else ""
    s += f'<circle{kip} style="animation-delay:.9s" cx="738" cy="136" r="2.8" fill="#FF5A4A"/>'
    # kancadaki yük: sallanır (konum dış g, hareket iç g)
    s += (f'<g transform="translate(846 169)"><g class="yuk">'
          f'<path d="M0 0 V58" stroke="{c}" stroke-width="1.2"/>'
          f'<path d="M0 58 L-9 68 M0 58 L9 68" stroke="{c}" stroke-width="1"/>'
          f'<rect x="-11" y="68" width="22" height="13" fill="{c}"/>'
          f'</g></g>')
    return s


def direk(x, y, h, renk):
    """Enerji nakil direği. y: taban, h: yükseklik."""
    w, ust = h * 0.2, y - h
    s = f'<g stroke="{renk}" fill="none" stroke-width="1.5" stroke-linecap="round">'
    s += f'<path d="M{n(x - w)} {y} L{x - 2} {n(ust + h * 0.3)} V{n(ust)} M{n(x + w)} {y} L{x + 2} {n(ust + h * 0.3)} V{n(ust)}"/>'
    s += f'<path d="M{n(x - w * 0.72)} {n(y - h * 0.2)} L{n(x + w * 0.5)} {n(y - h * 0.42)} M{n(x + w * 0.72)} {n(y - h * 0.2)} L{n(x - w * 0.5)} {n(y - h * 0.42)}" stroke-width="1"/>'
    for oran, gen in ((0.04, 0.34), (0.2, 0.46), (0.36, 0.34)):
        yy, g = ust + h * oran, h * gen / 2
        s += f'<path d="M{n(x - g)} {n(yy)} H{n(x + g)}"/>'
    return s + '</g>'


PW, PH = 1068, 508      # ön yüzdeki resim alanı


def sahne_defs(t):
    k = t["ad"]
    gok = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in t["gok"])
    hale = ('<stop offset="0" stop-color="#FFF1C9" stop-opacity="0.42"/><stop offset="1" stop-color="#FFF1C9" stop-opacity="0"/>'
            if k == "gece" else
            '<stop offset="0" stop-color="#FFFBE6" stop-opacity="0.9"/><stop offset="1" stop-color="#FFFBE6" stop-opacity="0"/>')
    return (f'<linearGradient id="gok-{k}" x1="0" y1="0" x2="0" y2="1">{gok}</linearGradient>'
            f'<radialGradient id="hale-{k}">{hale}</radialGradient>')


def sahne(t):
    """Bir sahnenin (gece ya da gündüz) resim alanı içindeki tamamı."""
    gece = t["ad"] == "gece"
    k = t["ad"]
    rb = random.Random(6)      # binalar: iki sahnede birebir aynı dizilir
    ry = random.Random(11)     # yıldızlar

    s = f'<rect width="{PW}" height="{PH}" fill="url(#gok-{k})"/>'

    if gece:
        for _ in range(110):
            x, y = ry.uniform(8, PW - 8), ry.uniform(8, 300)
            r = ry.choice([0.7, 0.9, 1.1, 1.5])
            kip = ry.choice(["p1", "p2", "p3", "", ""])
            if x < 560 and 48 < y < 118:               # selam yazısının arkası sade kalsın
                continue
            op = max(0.25, 1 - y / 360)                # ufka yaklaştıkça solar
            ks = f' class="{kip}"' if kip else ""
            s += f'<g opacity="{n(op)}"><circle{ks} cx="{n(x)}" cy="{n(y)}" r="{r}" fill="#FFF8E7"/></g>'
        # ay: doğar, yükselir, batar
        s += f'''
      <g transform="translate(902 104)"><g class="ay">
        <circle r="96" fill="url(#hale-{k})"/>
        <circle r="34" fill="#FFF4D6" mask="url(#hilal)"/>
      </g></g>
      <g transform="translate(700 70)"><g class="kayan">
        <path d="M0 0 L46 -21" stroke="url(#iz)" stroke-width="2" stroke-linecap="round"/></g></g>
      <g transform="translate(640 150) scale(0.7)"><g class="kayan" style="animation-delay:-6s">
        <path d="M0 0 L46 -21" stroke="url(#iz)" stroke-width="2" stroke-linecap="round"/></g></g>
      <g transform="translate(-30 168)"><g class="ucak">
        <circle r="1.6" fill="#FFFFFF"/><circle class="fener" cx="-6" cy="1" r="1.5" fill="#FF5A4A"/></g></g>'''
    else:
        isin = "".join(
            f'<path d="M{n(58 * math.cos(a))} {n(58 * math.sin(a))} L{n(78 * math.cos(a))} {n(78 * math.sin(a))}"/>'
            for a in (math.radians(i * 30) for i in range(12)))
        # güneş: doğar, yükselir, batar
        s += f'''
      <g transform="translate(902 110)"><g class="gunes">
        <circle r="120" fill="url(#hale-{k})"/>
        <g class="isin" stroke="#FFF6CF" stroke-width="3.2" stroke-linecap="round" opacity="0.85">{isin}</g>
        <circle r="42" fill="#FFF6CF"/>
      </g></g>'''
        for bx, by, olcek, kip in ((150, 190, 1.0, "bulut"), (610, 82, 0.8, "bulut2"), (760, 236, 0.62, "bulut")):
            s += (f'<g transform="translate({bx} {by}) scale({olcek})"><g class="{kip}" fill="#FFFFFF" opacity="0.92">'
                  '<ellipse cx="0" cy="0" rx="58" ry="17"/><ellipse cx="-24" cy="-13" rx="26" ry="17"/>'
                  '<ellipse cx="12" cy="-20" rx="32" ry="22"/><ellipse cx="42" cy="-8" rx="22" ry="14"/></g></g>')
        for kx, ky, o in ((430, 160, 1.0), (458, 146, 0.8), (486, 166, 0.7)):
            s += (f'<g transform="translate({kx} {ky}) scale({o})"><path class="kus" d="M-9 0 Q-4 -7 0 0 Q4 -7 9 0" '
                  f'stroke="#16344C" stroke-width="1.8" fill="none" stroke-linecap="round" opacity="0.7"/></g>')
        s += ('<g transform="translate(-30 168)"><g class="ucak">'
              '<path d="M-90 8 L-2 0.6" stroke="url(#buhar)" stroke-width="2.6" stroke-linecap="round"/>'
              '<path d="M-3 2 L8 0 L-3 -2.4 Z" fill="#FFFFFF"/></g></g>')

    s += f'<path d="M0 336 C120 306 240 324 360 328 S600 296 760 318 S980 292 {PW} 306 V{PH} H0 Z" fill="{t["uzak_tepe"]}"/>'

    # enerji nakil hattı (sağ tepeler)
    s += direk(972, 344, 74, t["sehir_on"]) + direk(1040, 330, 54, t["sehir_on"])
    for oran in (0.04, 0.2):
        y1, y2 = 344 - 74 + 74 * oran, 330 - 54 + 54 * oran
        s += (f'<path d="M{n(972 + 17)} {n(y1)} Q1010 {n((y1 + y2) / 2 + 14)} {n(1040 - 12.4)} {n(y2)} '
              f'M{n(1040 + 12.4)} {n(y2)} Q1062 {n(y2 + 9)} 1090 {n(y2 - 4)} '
              f'M{n(972 - 17)} {n(y1)} Q930 {n(y1 + 34)} 900 {n(y1 + 40)}" '
              f'stroke="{t["sehir_on"]}" stroke-width="0.9" fill="none" opacity="0.85"/>')

    s += binalar(rb, -10, 960, 362, 26, 70, t["sehir_arka"])
    if gece:   # Atakule'nin dönen feneri: şehrin arkasında, gökyüzünün önünde
        s += ('<g transform="translate(262 205)"><g class="huzme">'
              '<path d="M0 0 L330 -40 L330 40 Z" fill="url(#huzme)"/></g></g>')
    s += binalar(rb, 14, 930, 362, 44, 122, t["sehir_on"], t["pencere"], gece,
                 bosluklar=((214, 310), (676, 910)))
    s += atakule(t, gece) + santiye(t, gece)

    s += f'<path d="M0 378 C200 362 380 384 560 372 S900 358 {PW} 368 V{PH} H0 Z" fill="{t["orta_tepe"]}"/>'
    s += f'<path d="M0 404 C150 378 330 398 520 390 S860 410 {PW} 378 V{PH} H0 Z" fill="{t["on_tepe"]}"/>'
    s += (f'<text x="44" y="100" font-family="{SERIF}" font-style="italic" font-size="45" '
          f'fill="{t["gok_yazi"]}" transform="rotate(-3 44 100)">Ankara\'dan selamlar,</text>')
    return s


def on_yuz(baslangic):
    """baslangic: 'gece' (koyu tema) ya da 'gunduz' (açık tema). İkisi de aynı günü
    oynatır; yalnız günün hangi saatinden başladığı ve taban hâli farklıdır."""
    W, H = 1200, 640
    gunduz_baslar = baslangic == "gunduz"
    kay = f"-{n(GUN * 0.6)}s" if gunduz_baslar else "0s"     # günün %60'ı: öğle
    taban_gun = "1" if gunduz_baslar else "0"
    golge = "0.26" if gunduz_baslar else "0.5"

    css = f"""
    .p1{{animation:pir 3.2s ease-in-out infinite}}
    .p2{{animation:pir 4.6s ease-in-out infinite 1.1s}}
    .p3{{animation:pir 5.8s ease-in-out infinite 2.3s}}
    .fener{{animation:pir 1.8s ease-in-out infinite}}
    .yuk{{animation:salla 7s ease-in-out infinite}}
    .kayan{{animation:kay 13s linear infinite;opacity:0}}
    .bulut{{animation:suzul 60s ease-in-out infinite alternate}}
    .bulut2{{animation:suzul 84s ease-in-out infinite alternate-reverse}}
    .isin{{animation:don 120s linear infinite}}
    .kus{{animation:kanat 1.6s ease-in-out infinite alternate}}
    .huzme{{animation:huzme 5.5s ease-in-out infinite alternate}}
    .ucak{{animation:ucak 46s linear infinite}}
    .kart{{animation:kon 1.3s cubic-bezier(.2,.8,.3,1)}}
    .gun{{animation:gun {GUN}s linear infinite {kay}}}
    .safak{{animation:safak {GUN}s linear infinite {kay}}}
    .gunes{{animation:gunes {GUN}s linear infinite {kay}}}
    .ay{{animation:ay {GUN}s linear infinite {kay}}}
    @keyframes pir{{0%,100%{{opacity:1}}50%{{opacity:.22}}}}
    @keyframes salla{{0%,100%{{transform:rotate(-2.4deg)}}50%{{transform:rotate(2.4deg)}}}}
    @keyframes kay{{0%,84%{{opacity:0;transform:translate(0,0)}}86%{{opacity:1}}
                   95%{{opacity:1}}100%{{opacity:0;transform:translate(-250px,114px)}}}}
    @keyframes suzul{{from{{transform:translateX(-46px)}}to{{transform:translateX(64px)}}}}
    @keyframes don{{to{{transform:rotate(360deg)}}}}
    @keyframes kanat{{from{{transform:scaleY(1)}}to{{transform:scaleY(.45)}}}}
    @keyframes huzme{{from{{transform:scaleX(1)}}to{{transform:scaleX(-1)}}}}
    @keyframes ucak{{from{{transform:translate(0,0)}}to{{transform:translate(1140px,-96px)}}}}
    @keyframes kon{{from{{transform:translateY(-9px) rotate(-.8deg)}}to{{transform:none}}}}
    /* bir gün: gece -> şafak -> gündüz -> gün batımı -> gece */
    @keyframes gun{{0%,30%{{opacity:0}}42%,80%{{opacity:1}}92%,100%{{opacity:0}}}}
    @keyframes safak{{0%,27%{{opacity:0}}36%{{opacity:.72}}46%,76%{{opacity:0}}86%{{opacity:.8}}95%,100%{{opacity:0}}}}
    @keyframes gunes{{0%,30%{{transform:translate(-150px,250px)}}46%{{transform:translate(-50px,40px)}}
                     60%{{transform:translate(0,0)}}76%{{transform:translate(60px,56px)}}
                     92%,100%{{transform:translate(150px,260px)}}}}
    @keyframes ay{{0%{{transform:translate(-26px,8px)}}12%{{transform:translate(0,0)}}
                  30%{{transform:translate(50px,70px)}}42%{{transform:translate(110px,250px)}}
                  88%{{transform:translate(-150px,250px)}}100%{{transform:translate(-26px,8px)}}}}
    {AZ_HAREKET}
    """
    etiket = "gündüzden" if gunduz_baslar else "geceden"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"
     role="img" aria-label="Ankara'dan selamlar: Yunus Emre Canoğlu. Kurumsal iş yazılımı; backend, masaüstü ve saha sistemleri. Hareketli kartpostal ön yüzü: bir dakikada bir gün akar, {etiket} başlar.">
  <defs>{ortak_defs()}
    <style>{css}</style>
    {sahne_defs(GECE)}{sahne_defs(GUNDUZ)}
    <linearGradient id="iz" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="buhar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="0.95"/>
    </linearGradient>
    <linearGradient id="huzme" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#FFF1C2" stop-opacity="0.55"/><stop offset="1" stop-color="#FFF1C2" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="kizil" cx="0.55" cy="0.72" r="0.75">
      <stop offset="0" stop-color="#FF9A4A" stop-opacity="0.95"/><stop offset="0.45" stop-color="#F0597A" stop-opacity="0.5"/>
      <stop offset="1" stop-color="#F0597A" stop-opacity="0"/>
    </radialGradient>
    <!-- isimdeki yaldız: krem zemin üstünden ara sıra geçen altın parıltı -->
    <linearGradient id="yaldiz" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="230" y2="0">
      <stop offset="0" stop-color="{KREM}"/><stop offset="0.42" stop-color="#FFFFFF"/>
      <stop offset="0.6" stop-color="#FFE39A"/><stop offset="1" stop-color="{KREM}"/>
      <animateTransform attributeName="gradientTransform" type="translate"
        values="-300 0;-300 0;1150 0" keyTimes="0;0.6;1" dur="8s" repeatCount="indefinite"/>
    </linearGradient>
    <mask id="hilal"><rect x="-50" y="-50" width="100" height="100" fill="#fff"/>
      <circle cx="15" cy="-9" r="29" fill="#000"/></mask>
    <clipPath id="resim"><rect width="{PW}" height="{PH}" rx="3"/></clipPath>
  </defs>

  <g transform="rotate(-1.1 600 320)"><g class="kart">
    <rect x="40" y="52" width="1120" height="560" rx="10" fill="#000" opacity="{golge}" filter="url(#golge)"/>
    <rect x="40" y="40" width="1120" height="560" rx="10" fill="{KAGIT}"/>

    <g transform="translate(66 66)">
      <g clip-path="url(#resim)">
        <g>{sahne(GECE)}</g>
        <g class="gun" opacity="{taban_gun}">{sahne(GUNDUZ)}</g>
        <rect class="safak" width="{PW}" height="{PH}" fill="url(#kizil)" opacity="0"/>

        <text x="46" y="465" font-family="{SERIF}" font-weight="700" font-size="58" fill="#000" opacity="0.4"
              textLength="700" lengthAdjust="spacingAndGlyphs">YUNUS EMRE CANOĞLU</text>
        <text x="44" y="462" font-family="{SERIF}" font-weight="700" font-size="58" fill="url(#yaldiz)"
              textLength="700" lengthAdjust="spacingAndGlyphs">YUNUS EMRE CANOĞLU</text>
        <text x="46" y="491" font-family="{MONO}" font-size="13" fill="#CDC8E0" letter-spacing="2.2"
              textLength="604" lengthAdjust="spacing">KURUMSAL İŞ YAZILIMI · BACKEND, MASAÜSTÜ VE SAHA SİSTEMLERİ</text>

        <text x="1028" y="472" font-family="{MONO}" font-size="11.5" fill="#CDC8E0" letter-spacing="2.4"
              text-anchor="end">ANKARA · TÜRKİYE</text>
        <text x="1028" y="491" font-family="{MONO}" font-size="11.5" fill="#CDC8E0" letter-spacing="1.6"
              text-anchor="end" opacity="0.8">39°55′ K · 32°51′ D</text>
      </g>
      <rect width="{PW}" height="{PH}" rx="3" fill="none" stroke="#000" stroke-opacity="0.28"/>
    </g>

    <rect x="40" y="40" width="1120" height="560" rx="10" fill="#fff" filter="url(#doku)"/>
    <rect x="40.5" y="40.5" width="1119" height="559" rx="10" fill="none" stroke="{KAGIT_KENAR}"/>
  </g></g>
</svg>
'''


# ═══════════════════════════ ARKA YÜZ ═══════════════════════════
def delikli_maske(kimlik, x, y, w, h, r=5, adim=15):
    """Pul kenarı: dikdörtgenin çevresinden yarım daireler oyan maske."""
    nx, ny = round(w / adim), round(h / adim)
    sx, sy = w / nx, h / ny
    d = ""
    for i in range(nx):
        cx = x + (i + 0.5) * sx
        d += f'<circle cx="{n(cx)}" cy="{n(y)}" r="{r}"/><circle cx="{n(cx)}" cy="{n(y + h)}" r="{r}"/>'
    for j in range(ny):
        cy = y + (j + 0.5) * sy
        d += f'<circle cx="{n(x)}" cy="{n(cy)}" r="{r}"/><circle cx="{n(x + w)}" cy="{n(cy)}" r="{r}"/>'
    return (f'<mask id="{kimlik}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff"/>'
            f'<g fill="#000">{d}</g></mask>')


def yazdir(kimlik, x, y, gen, bas, sure=0.62):
    """Bir satırı soldan sağa 'yazan' kırpma alanı.
    Taban genişlik TAMDIR (yazı görünür). SMIL çalışırsa genişliği önce sıfırlar,
    bas saniyesinde açmaya başlar; çalışmazsa satır olduğu gibi okunur."""
    top = bas + sure
    return (f'<clipPath id="{kimlik}"><rect x="{x}" y="{y - 27}" width="{n(gen)}" height="40">'
            f'<animate attributeName="width" values="0;0;{n(gen)}" keyTimes="0;{bas / top:.3f};1" '
            f'dur="{n(top)}s" fill="freeze"/></rect></clipPath>')


def arka_yuz():
    W, H = 1200, 640
    kirpma, govde = "", ""

    # sol: mesaj (satır satır yazılır)
    satirlar = [
        (190, 27, "", "Merhaba,"),
        (232, 21, "", "Kurumsal iş yazılımı geliştiriyorum."),
        (262, 21, "", "Derdim demo değil; üretimde çalışan,"),
        (292, 21, "", "bakımı yapılan, gerçek kullanıcısı"),
        (322, 21, "", "olan sistemler."),
        (368, 21, "", "Yazdığım ERP bir mühendislik firmasında"),
        (398, 21, "", "her gün on kadar istemciyle çalışıyor."),
        (428, 21, "", "Sunucusunu, ağını, yedeğini de ben kurdum."),
        (474, 22, ' font-weight="700"', "Yazılım yalnızca kodlanmaz, işletilir."),
    ]
    t0, adim = 1.5, 0.5
    for i, (y, punto, kalin, m) in enumerate(satirlar):
        gen = min(510, len(m) * punto * 0.58 + 30)
        kirpma += yazdir(f"s{i}", 88, y, gen, t0 + i * adim)
        govde += (f'<text clip-path="url(#s{i})" x="94" y="{y}" font-family="{SERIF}" font-style="italic"{kalin} '
                  f'font-size="{punto}" fill="{MUREKKEP}">{m}</text>')
    t_imza = t0 + len(satirlar) * adim
    kirpma += yazdir("imza", 420, 532, 160, t_imza, 0.7)
    t_cizgi = t_imza + 0.7
    govde += (f'<text clip-path="url(#imza)" x="566" y="532" font-family="{SERIF}" font-style="italic" font-size="31" '
              f'fill="{MUREKKEP}" text-anchor="end">— Yunus</text>'
              f'<path d="M432 546 C470 536 520 538 572 544" stroke="{MUREKKEP}" stroke-width="1.5" fill="none" '
              f'stroke-linecap="round" opacity="0.8" pathLength="1" stroke-dasharray="1">'
              f'<animate attributeName="stroke-dashoffset" values="1;1;0" keyTimes="0;{t_cizgi / (t_cizgi + 0.5):.3f};1" '
              f'dur="{n(t_cizgi + 0.5)}s" fill="freeze"/></path>')

    # sağ: adres satırları (mesajla aynı anda yazılır)
    adres = ""
    for j, (y, m) in enumerate(((330, "Kime:  bu sayfaya uğrayan herkese"), (382, "linkedin.com/in/yunuscngluu"),
                                (434, "github.com/canogluy06-byte"), (486, "06 · Ankara · Türkiye"))):
        kirpma += yazdir(f"a{j}", 652, y - 11, len(m) * 12.2 + 30, 2.2 + j * 1.1, 0.8)
        adres += (f'<path d="M650 {y} H1102" stroke="{BASKI}" stroke-width="1" opacity="0.55"/>'
                  f'<text clip-path="url(#a{j})" x="658" y="{y - 11}" font-family="{SERIF}" font-style="italic" '
                  f'font-size="21" fill="{MUREKKEP}">{m}</text>')

    dalga = "".join(
        f'<path d="M56 {y} q11 -7 22 0 t22 0 t22 0 t22 0 t22 0 t22 0 t22 0"/>' for y in (-27, -9, 9, 27))

    # puldaki küçük Atakule ve yıldızlar
    kule = ('<path d="M-3.5 96 L-2.2 52 H2.2 L3.5 96 Z"/><ellipse cx="0" cy="52" rx="7" ry="2.4"/>'
            '<path d="M-17 43 Q0 36 17 43 Q14 50 0 51 Q-14 50 -17 43 Z"/><path d="M-12 40.5 Q0 27 12 40.5 Z"/>'
            '<path d="M0 30 V14" stroke-width="1.4" stroke="#F8F0DA"/>')
    yildiz = "".join(f'<circle class="p{1 + i % 3}" cx="{x}" cy="{y}" r="{r}"/>' for i, (x, y, r) in enumerate(
        ((-44, 22, 1.2), (-30, 40, 0.9), (-48, 58, 1), (38, 20, 1.1), (46, 46, 0.9),
         (28, 62, 1), (-20, 16, 0.8), (18, 34, 0.8), (-38, 78, 0.8), (44, 80, 1))))

    css = f"""
    .p1{{animation:pir 3.2s ease-in-out infinite}}
    .p2{{animation:pir 4.6s ease-in-out infinite 1.1s}}
    .p3{{animation:pir 5.8s ease-in-out infinite 2.3s}}
    .fener{{animation:pir 1.8s ease-in-out infinite}}
    .kart{{animation:kon 1.3s cubic-bezier(.2,.8,.3,1)}}
    .yapis{{animation:yapis .7s cubic-bezier(.2,.9,.3,1.25) .25s backwards}}
    .vur{{animation:vur .5s cubic-bezier(.3,1.6,.5,1) 1s backwards}}
    @keyframes pir{{0%,100%{{opacity:1}}50%{{opacity:.22}}}}
    @keyframes kon{{from{{transform:translateY(-9px) rotate(.8deg)}}to{{transform:none}}}}
    @keyframes yapis{{from{{opacity:0;transform:translate(46px,-60px) rotate(16deg) scale(1.25)}}to{{opacity:1;transform:none}}}}
    @keyframes vur{{from{{opacity:0;transform:scale(1.9) rotate(-16deg)}}to{{opacity:1;transform:none}}}}
    {AZ_HAREKET}
    """

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"
     role="img" aria-label="Kartpostalın arka yüzü. Merhaba, kurumsal iş yazılımı geliştiriyorum. Derdim demo değil; üretimde çalışan, bakımı yapılan, gerçek kullanıcısı olan sistemler. Yazdığım ERP bir mühendislik firmasında her gün on kadar istemciyle çalışıyor. Sunucusunu, ağını, yedeğini de ben kurdum. Yazılım yalnızca kodlanmaz, işletilir. Yunus.">
  <defs>{ortak_defs()}
    <style>{css}</style>
    <!-- uçak postası kenarı: şeritler ağır ağır yürür -->
    <pattern id="ucak" width="44" height="44" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
      <rect x="0" width="11" height="44" fill="#C8402F"/><rect x="22" width="11" height="44" fill="#2F4E9E"/>
      <animateTransform attributeName="patternTransform" type="translate" from="0 0" to="44 0"
        dur="5s" repeatCount="indefinite" additive="sum"/>
    </pattern>
    <clipPath id="kart"><rect x="40" y="40" width="1120" height="560" rx="10"/></clipPath>
    <linearGradient id="pulgok" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#1A1650"/><stop offset="0.7" stop-color="#6B3F86"/><stop offset="1" stop-color="#E88F5C"/>
    </linearGradient>
    {delikli_maske("pulkenar", 0, 0, 144, 172, r=4.6, adim=13)}
    <path id="ustyay" d="M-42 0 A42 42 0 0 1 42 0"/>
    <path id="altyay" d="M-51 0 A51 51 0 0 0 51 0"/>
    {kirpma}
  </defs>

  <g transform="rotate(0.9 600 320)"><g class="kart">
    <rect x="40" y="52" width="1120" height="560" rx="10" fill="#000" opacity="0.36" filter="url(#golge)"/>
    <g clip-path="url(#kart)">
      <rect x="40" y="40" width="1120" height="560" fill="{KAGIT}"/>
      <path fill="url(#ucak)" fill-rule="evenodd" d="M40 40h1120v560h-1120z M53 53h1094v534h-1094z"/>
    </g>

    <text x="600" y="108" font-family="{SERIF}" font-size="25" fill="{BASKI}" letter-spacing="13"
          text-anchor="middle">KARTPOSTAL</text>
    <text x="600" y="130" font-family="{MONO}" font-size="10" fill="{BASKI}" letter-spacing="2.6"
          text-anchor="middle" opacity="0.85">ELLE YAZILMIŞ SVG · DIŞ SERVİS YOK · JAVASCRIPT YOK</text>
    <path d="M612 152 V556" stroke="{BASKI}" stroke-width="1.2" opacity="0.55"/>

    {govde}

    <!-- pul: karta yapışır -->
    <g transform="translate(1030 166) rotate(2.2)"><g class="yapis"><g transform="translate(-72 -86)">
      <rect x="3" y="6" width="144" height="172" fill="#000" opacity="0.22" filter="url(#golge)"/>
      <g mask="url(#pulkenar)">
        <rect width="144" height="172" fill="#FBF6E6"/>
        <rect x="11" y="11" width="122" height="112" fill="url(#pulgok)"/>
        <g fill="#FFF8E7" opacity="0.9" transform="translate(72 14)">{yildiz}</g>
        <g fill="#F8F0DA" transform="translate(72 24)">{kule}</g>
        <circle class="fener" cx="72" cy="37" r="1.8" fill="#FF5A4A"/>
        <path d="M11 110 Q50 98 80 106 T133 102 V123 H11 Z" fill="#17123A"/>
        <rect x="14.5" y="14.5" width="115" height="105" fill="none" stroke="#F8F0DA" stroke-opacity="0.55"/>
        <text x="72" y="143" font-family="{SERIF}" font-weight="700" font-size="15" fill="{DAMGA}"
              letter-spacing="3.4" text-anchor="middle">ANKARA</text>
        <text x="72" y="160" font-family="{MONO}" font-size="10" fill="{BASKI}" letter-spacing="1.6"
              text-anchor="middle">.NET 10 · C#</text>
      </g>
    </g></g></g>

    <!-- posta damgası: pulun üstüne vurulur -->
    <g transform="translate(902 178) rotate(-11)" opacity="0.74"><g class="vur" fill="none" stroke="{DAMGA}">
      <circle r="56" stroke-width="2.2"/><circle r="36" stroke-width="1.2"/>
      <g stroke-width="1.5" stroke-linecap="round">{dalga}</g>
      <g stroke="none" fill="{DAMGA}" font-family="{MONO}" text-anchor="middle">
        <text font-size="10" letter-spacing="1.3"><textPath href="#ustyay" startOffset="50%">ANKARA · TÜRKİYE</textPath></text>
        <text font-size="10.5" letter-spacing="3"><textPath href="#altyay" startOffset="50%">★ 06 ★</textPath></text>
        <text y="-2" font-size="13.5" font-weight="700" letter-spacing="1">22 XII</text>
        <text y="15" font-size="13.5" font-weight="700" letter-spacing="2">2026</text>
      </g>
    </g></g>

    {adres}
    <text x="1102" y="560" font-family="{MONO}" font-size="9.5" fill="{BASKI}" letter-spacing="1.8"
          text-anchor="end" opacity="0.85">NO 06 — EL YAPIMI, TEK DOSYADAN ÜRETİLDİ</text>

    <rect x="40" y="40" width="1120" height="560" rx="10" fill="#fff" filter="url(#doku)"/>
    <rect x="40.5" y="40.5" width="1119" height="559" rx="10" fill="none" stroke="{KAGIT_KENAR}"/>
  </g></g>
</svg>
'''


# ═══════════════════════════ KAYAN BANT ═══════════════════════════
BANT_KELIMELER = ["UÇAK İLE", ".NET 10", "C#", "CLEAN ARCHITECTURE", "POSTGRESQL", "REST API", "WINFORMS",
                  "PWA", "PHP 8", "UNITY", "SQLITE", "JWT", "PAR AVION"]


def bant():
    """Kartla pullar arasındaki şerit: teknolojiler durmadan kayar."""
    W, H, L = 1200, 84, 1620
    metin = "".join(f'<tspan fill="{BASKI}">{k}</tspan><tspan fill="#C8402F">   ✦   </tspan>' for k in BANT_KELIMELER)
    satir = (f'<text x="{{x}}" y="50" font-family="{MONO}" font-size="16" font-weight="700" letter-spacing="3.2" '
             f'textLength="{L - 40}" lengthAdjust="spacing" xml:space="preserve">{metin}</text>')
    css = f"""
    .kay{{animation:kay 42s linear infinite}}
    @keyframes kay{{to{{transform:translateX(-{L}px)}}}}
    {AZ_HAREKET}
    """
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"
     role="img" aria-label="Teknolojiler: {', '.join(BANT_KELIMELER[1:-1])}">
  <defs>{ortak_defs()}
    <style>{css}</style>
    <linearGradient id="sonuk" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#000"/><stop offset="0.08" stop-color="#fff"/>
      <stop offset="0.92" stop-color="#fff"/><stop offset="1" stop-color="#000"/>
    </linearGradient>
    <mask id="kenar"><rect x="60" y="0" width="1080" height="{H}" fill="url(#sonuk)"/></mask>
    <clipPath id="serit"><rect x="60" y="18" width="1080" height="48" rx="5"/></clipPath>
  </defs>
  <rect x="62" y="23" width="1080" height="48" rx="5" fill="#000" opacity="0.3" filter="url(#golge-kucuk)"/>
  <g clip-path="url(#serit)">
    <rect x="60" y="18" width="1080" height="48" fill="{KAGIT}"/>
    <rect x="60" y="18" width="1080" height="4" fill="#C8402F"/>
    <rect x="60" y="62" width="1080" height="4" fill="#2F4E9E"/>
    <g mask="url(#kenar)"><g class="kay">{satir.format(x=80)}{satir.format(x=80 + L)}</g></g>
    <rect x="60" y="18" width="1080" height="48" fill="#fff" filter="url(#doku)"/>
  </g>
</svg>
'''


# ═══════════════════════════ PUL KOLEKSİYONU ═══════════════════════════
def _ikon(ad):
    """Pul resmi: krem çizgiyle, kendi küçük hareketi olan simge.
    Koordinatlar pul içi (panel 28..212 x 28..172). Büyüyen/dönen parçalar,
    merkezi (0,0) olacak şekilde bir dış <g translate> içinde durur."""
    def nokta(x, y, r, kip="nabiz", gecikme=0.0, ek=""):
        return (f'<g transform="translate({x} {y})"><circle class="{kip}" style="animation-delay:{n(gecikme)}s" '
                f'r="{r}" fill="#F8F0DA" stroke="none"{ek}/></g>')

    if ad == "katman":       # katmanlı mimari: katmanlar sırayla nefes alır
        s = ""
        for k in (2, 1, 0):
            y = 80 + k * 21
            dolgu = ' fill="#F8F0DA" fill-opacity="0.28"' if k == 0 else ""
            s += f'<g class="zip" style="animation-delay:{n(-k * 0.35)}s"><path d="M120 {y - 17} L172 {y} L120 {y + 17} L68 {y} Z"{dolgu}/></g>'
        return s
    if ad == "ag":           # beyin haritası: bağlardan veri akar, düğümler atar
        uclar = [(76, 70), (166, 66), (174, 118), (122, 146), (70, 124)]
        s = "".join(f'<path class="akis" d="M120 100 L{x} {y}" stroke-dasharray="3 5"/>' for x, y in uclar)
        s += '<path d="M76 70 L166 66 M174 118 L122 146 M70 124 L76 70" stroke-width="1.4" opacity="0.7"/>'
        s += "".join(nokta(x, y, 6, gecikme=-i * 0.45) for i, (x, y) in enumerate(uclar))
        return s + nokta(120, 100, 10)
    if ad == "takvim":       # vade takvimi: vade günü çağrı verir
        s = '<rect x="78" y="62" width="84" height="80" rx="7"/><path d="M78 82 H162 M98 54 V68 M142 54 V68"/>'
        for j in range(3):
            for i in range(4):
                x, y = 93 + i * 18, 97 + j * 15
                if (i, j) == (2, 1):
                    s += (f'<g transform="translate({x} {y})"><circle class="halka" r="7" stroke-width="2"/>'
                          f'<circle r="7" fill="#F8F0DA" stroke="none"/></g>')
                else:
                    s += f'<circle cx="{x}" cy="{y}" r="2" fill="#F8F0DA" stroke="none"/>'
        return s
    if ad == "nota":         # müzik: nota zıplar, ses dalgası yayılır
        return ('<g transform="translate(166 78)"><circle class="halka" r="8" stroke-width="2"/></g>'
                '<g class="zip">'
                '<ellipse cx="98" cy="130" rx="11" ry="8" fill="#F8F0DA" transform="rotate(-18 98 130)"/>'
                '<ellipse cx="146" cy="120" rx="11" ry="8" fill="#F8F0DA" transform="rotate(-18 146 120)"/>'
                '<path d="M108 128 V72 L156 62 V118"/><path d="M108 72 L156 62 V74 L108 84 Z" fill="#F8F0DA"/></g>')
    if ad == "yazi":         # blog yazısı: satırlar yazılır, imleç yanıp söner
        s = '<path d="M88 56 H134 L154 76 V146 H88 Z"/><path d="M134 56 V76 H154"/>'
        for i, (y, x2) in enumerate(((94, 142), (108, 142), (122, 142), (136, 122))):
            s += (f'<path class="ciz" style="animation-delay:{n(i * 0.35)}s" d="M100 {y} H{x2}" '
                  f'stroke-width="2.2" pathLength="1" stroke-dasharray="1"/>')
        return s + '<rect class="goz" x="127" y="129" width="3" height="13" fill="#F8F0DA" stroke="none"/>'
    if ad == "koli":         # stok: üstteki koli rafa iner
        s = ""
        for x, y in ((76, 104), (122, 104)):
            s += f'<rect x="{x}" y="{y}" width="42" height="38" rx="2"/><path d="M{x + 21} {y} V{y + 12}" stroke-width="2"/>'
        return s + '<g class="dus"><rect x="99" y="64" width="42" height="38" rx="2"/><path d="M120 64 V76" stroke-width="2"/></g>'
    if ad == "belge":        # JSON'dan belge: ok ileri gider
        return (f'<text x="84" y="113" font-family="{SERIF}" font-weight="700" font-size="38" fill="#F8F0DA" '
                f'stroke="none" text-anchor="middle">{{ }}</text>'
                '<g class="it"><path d="M110 100 H132 M125 93 L133 100 L125 107"/></g>'
                '<path d="M144 70 H166 L178 82 V130 H144 Z"/>'
                + "".join(f'<path class="ciz" style="animation-delay:{n(0.5 + i * 0.3)}s" d="M152 {y} H{x2}" '
                          f'stroke-width="2" pathLength="1" stroke-dasharray="1"/>'
                          for i, (y, x2) in enumerate(((96, 170), (108, 170), (120, 164)))))
    if ad == "web":          # tarayıcı: sayfa yüklenir
        return ('<rect x="68" y="62" width="104" height="80" rx="7"/>'
                '<path class="ciz" d="M68 80 H172" pathLength="1" stroke-dasharray="1"/>'
                '<circle cx="79" cy="71" r="2.2" fill="#F8F0DA" stroke="none"/>'
                '<circle cx="88" cy="71" r="2.2" fill="#F8F0DA" stroke="none"/>'
                '<circle cx="97" cy="71" r="2.2" fill="#F8F0DA" stroke="none"/>'
                '<rect class="p1" x="80" y="92" width="34" height="38" rx="2"/>'
                + "".join(f'<path class="ciz" style="animation-delay:{n(0.6 + i * 0.3)}s" d="M124 {y} H{x2}" '
                          f'stroke-width="2.2" pathLength="1" stroke-dasharray="1"/>'
                          for i, (y, x2) in enumerate(((96, 160), (108, 160), (120, 148)))))
    raise ValueError(ad)


# (dosya adı, sıra, başlık, teknoloji satırı, köşe yazısı, renk, simge, eğim)
PULLAR = [
    ("erp",          "01", "ERP Suite",        ".NET 10 · PostgreSQL · PWA", ".NET",  "#2E3A78", "katman", -1.6),
    ("ordinaryunus", "02", "Ordinaryunus",     "C# · WinForms · WebView2",   "C#",    "#6A3B78", "ag",      1.3),
    ("finans",       "03", "Finans Takip",     ".NET 8 · WinForms · SQLite", ".NET",  "#2C6A50", "takvim", -0.8),
    ("muzik",        "04", "Idle Music Game",  "Unity · C# · runtime UI",    "Unity", "#B24A3A", "nota",    1.8),
    ("blog",         "05", "Flat-File Blog",   "PHP · JSON · veritabanısız", "PHP",   "#B5832A", "yazi",    1.1),
    ("stok",         "06", "Stok &amp; Muhasebe", "C# · tek dosya, 500 satır", "C#",  "#2A6C7C", "koli",   -1.4),
    ("belge",        "07", "Belge Üretimi",    "Node.js · JSON → Word",      "JS",    "#465C8C", "belge",   0.7),
    ("web",          "08", "Kurumsal Web",     "PHP · JS · yönetim paneli",  "PHP",   "#B0602E", "web",    -1.9),
]

PUL_CSS = f"""
    .sal{{animation:sal 7s ease-in-out infinite}}
    .pari{{animation:pari 6.5s ease-in-out infinite}}
    .zip{{animation:zip 2.8s ease-in-out infinite}}
    .nabiz{{animation:nabiz 2.25s ease-in-out infinite}}
    .halka{{animation:halka 2.2s ease-out infinite}}
    .akis{{animation:akis 1.4s linear infinite}}
    .goz{{animation:goz 1.1s steps(1,end) infinite}}
    .dus{{animation:dus 4.4s cubic-bezier(.3,1.5,.5,1) infinite}}
    .it{{animation:it 1.3s ease-in-out infinite}}
    .ciz{{animation:ciz 4.2s ease-in-out infinite}}
    .p1{{animation:pir 3s ease-in-out infinite}}
    @keyframes sal{{0%,100%{{transform:rotate(-1.1deg)}}50%{{transform:rotate(1.1deg)}}}}
    @keyframes pari{{0%,58%{{transform:translateX(0)}}100%{{transform:translateX(340px)}}}}
    @keyframes zip{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-5px)}}}}
    @keyframes nabiz{{0%,100%{{transform:scale(1)}}50%{{transform:scale(1.4)}}}}
    @keyframes halka{{0%{{transform:scale(.7);opacity:.95}}100%{{transform:scale(2.6);opacity:0}}}}
    @keyframes akis{{to{{stroke-dashoffset:-16}}}}
    @keyframes goz{{50%{{opacity:0}}}}
    @keyframes dus{{0%,10%{{transform:translateY(-30px);opacity:0}}28%,100%{{transform:translateY(0);opacity:1}}}}
    @keyframes it{{0%,100%{{transform:translateX(0)}}50%{{transform:translateX(6px)}}}}
    @keyframes ciz{{0%{{stroke-dashoffset:1}}30%,100%{{stroke-dashoffset:0}}}}
    @keyframes pir{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
    {AZ_HAREKET}
"""


def pul(sira, baslik, teknoloji, kose, renk, simge, egim):
    W, H = 240, 300
    gorunen = baslik.replace("&amp;", "&")
    punto = min(19, 176 / (len(gorunen) * 0.57))
    faz = (int(sira) * 1.7) % 7        # pullar aynı anda sallanmasın, parıltı sırayla geçsin
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"
     role="img" aria-label="Pul {sira}: {baslik}. {teknoloji}">
  <defs>{ortak_defs()}
    <style>{PUL_CSS}</style>
    {delikli_maske("kenar", 12, 12, 216, 272, r=5, adim=15.4)}
    <radialGradient id="isik" cx="0.28" cy="0.2" r="0.9">
      <stop offset="0" stop-color="#fff" stop-opacity="0.2"/><stop offset="1" stop-color="#000" stop-opacity="0.16"/>
    </radialGradient>
    <clipPath id="panel"><rect x="28" y="28" width="184" height="144"/></clipPath>
  </defs>
  <g transform="translate(120 150) rotate({egim}) scale(0.94)"><g class="sal" style="animation-delay:-{n(faz)}s"><g transform="translate(-120 -150)">
    <rect x="14" y="17" width="216" height="272" fill="#000" opacity="0.34" filter="url(#golge-kucuk)"/>
    <g mask="url(#kenar)">
      <rect x="12" y="12" width="216" height="272" fill="#FBF6E6"/>
      <rect x="28" y="28" width="184" height="144" fill="{renk}"/>
      <rect x="28" y="28" width="184" height="144" fill="url(#isik)"/>
      <rect x="33.5" y="33.5" width="173" height="133" fill="none" stroke="#F8F0DA" stroke-opacity="0.5"/>
      <text x="41" y="51" font-family="{MONO}" font-size="10.5" fill="#F8F0DA" letter-spacing="1.4" opacity="0.9">NO {sira}</text>
      <text x="199" y="52" font-family="{SERIF}" font-weight="700" font-size="13.5" fill="#F8F0DA"
            text-anchor="end">{kose}</text>
      <g fill="none" stroke="#F8F0DA" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{_ikon(simge)}</g>
      <g clip-path="url(#panel)"><path class="pari" style="animation-delay:-{n(faz * 0.9)}s"
         d="M-96 172 L-58 28 L-22 28 L-60 172 Z" fill="#fff" opacity="0.2"/></g>
      <text x="120" y="202" font-family="{SERIF}" font-weight="700" font-size="{n(punto)}" fill="#2B2A33"
            text-anchor="middle">{baslik}</text>
      <text x="120" y="223" font-family="{MONO}" font-size="10.6" fill="{BASKI}" text-anchor="middle">{teknoloji}</text>
      <path d="M44 240 H196" stroke="{BASKI}" stroke-width="0.8" opacity="0.5"/>
      <text x="107" y="261" font-family="{MONO}" font-size="9.6" fill="{renk}" letter-spacing="2.2"
            text-anchor="middle" font-weight="700">DEPOYU AÇ</text>
      <g class="it"><path d="M150 257.5 H162 M158 253.5 L162.5 257.5 L158 261.5" stroke="{renk}" stroke-width="1.6"
            fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>
      <rect x="12" y="12" width="216" height="272" fill="#fff" filter="url(#doku)"/>
    </g>
  </g></g></g>
</svg>
'''


# ═══════════════════════════ İLETİŞİM ETİKETLERİ ═══════════════════════════
ETIKETLER = [
    ("linkedin", "LinkedIn",    "in/yunuscngluu",         "#2F4E9E", 0.0),
    ("eposta",   "E-posta",     "bir satır yaz, dönerim", "#C8402F", 1.4),
    ("depolar",  "Tüm depolar", "koleksiyonun tamamı",    "#2C6A50", 2.8),
]


def etiket(baslik, alt, renk, faz):
    W, H = 260, 92
    govde = "M40 17 H238 a6 6 0 0 1 6 6 V69 a6 6 0 0 1 -6 6 H40 L14 46 Z"
    css = f"""
    .sal{{animation:sal 5.2s ease-in-out infinite}}
    @keyframes sal{{0%,100%{{transform:rotate(-1.5deg)}}50%{{transform:rotate(1.5deg)}}}}
    {AZ_HAREKET}
    """
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"
     role="img" aria-label="{baslik}: {alt}">
  <defs>{ortak_defs()}
    <style>{css}</style>
    <mask id="delik"><rect x="-20" y="-20" width="{W + 40}" height="{H + 40}" fill="#fff"/><circle cx="34" cy="46" r="6" fill="#000"/></mask>
  </defs>
  <path d="M34 46 C20 30 12 22 2 20" stroke="#B9A77A" stroke-width="2" fill="none" stroke-linecap="round"/>
  <!-- etiket, ipin bağlandığı deliğin çevresinde sallanır -->
  <g transform="translate(34 46)"><g class="sal" style="animation-delay:-{n(faz)}s"><g transform="translate(-34 -46)">
    <g mask="url(#delik)">
      <path d="{govde}" fill="#000" opacity="0.32" filter="url(#golge-kucuk)" transform="translate(1 3)"/>
      <path d="{govde}" fill="{KAGIT}"/>
      <path d="{govde}" fill="#fff" filter="url(#doku)"/>
      <rect x="232" y="17" width="6" height="58" fill="{renk}"/>
      <circle cx="34" cy="46" r="9.5" fill="none" stroke="{KAGIT_KENAR}" stroke-width="2"/>
      <text x="58" y="44" font-family="{SERIF}" font-weight="700" font-size="22" fill="#2B2A33">{baslik}</text>
      <text x="58" y="62" font-family="{MONO}" font-size="10.8" fill="{BASKI}">{alt}</text>
    </g>
  </g></g></g>
</svg>
'''


def yaz(ad, icerik):
    kok, uzanti = os.path.splitext(ad)
    ad = f"{kok}-{SURUM}{uzanti}"
    yol = os.path.join(CIKTI, ad)
    with open(yol, "w", encoding="utf-8", newline="\n") as f:
        f.write(icerik)
    print(f"  {ad:<30} {os.path.getsize(yol) / 1024:5.1f} KB")


if __name__ == "__main__":
    yaz("kart-on-gece.svg", on_yuz("gece"))
    yaz("kart-on-gunduz.svg", on_yuz("gunduz"))
    yaz("kart-arka.svg", arka_yuz())
    yaz("bant.svg", bant())
    for dosya, sira, baslik, teknoloji, kose, renk, simge, egim in PULLAR:
        yaz(f"pul-{dosya}.svg", pul(sira, baslik, teknoloji, kose, renk, simge, egim))
    for dosya, baslik, alt, renk, faz in ETIKETLER:
        yaz(f"etiket-{dosya}.svg", etiket(baslik, alt, renk, faz))
    print("\nKartpostal hazir: 2 on yuz, 1 arka yuz, 1 bant, 8 pul, 3 etiket")
