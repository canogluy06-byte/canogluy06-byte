# -*- coding: utf-8 -*-
"""
Kartpostal profil varlıkları üreticisi.

Profil sayfası bir kartpostal gibi kurulur:
  - on yüz   : Ankara silueti. Koyu temada gece, açık temada gündüz.
  - arka yüz : uçak postası kenarlı kart, el yazısı mesaj, pul, damga, adres.
  - pullar   : her depo için tıklanabilir bir pul.
  - etiketler: iletişim için bavul etiketleri.

Dış yazı tipi, dış servis, dış istek YOK. Hepsi bu dosyadan üretilir:

    python assets/kartpostal.py

DAYANIKLILIK KURALLARI (canlıda öğrenildi, assets/README.md'de anlatılıyor):
  1. Hiçbir içeriğin GÖRÜNÜRLÜĞÜ animasyona bağlı değildir. Animasyon çalışmasa da
     kart eksiksiz görünür; hareket yalnızca süstür.
  2. Aynı öğede CSS transform ile SVG transform özniteliği birlikte kullanılmaz.
     Konum dış <g>'de, animasyon iç <g>'de durur.
  3. Rastgelelik sabit tohumludur: her çalıştırma aynı dosyayı üretir.
"""
import math
import os
import random

CIKTI = os.path.dirname(os.path.abspath(__file__))

SERIF = "Georgia, Cambria, Times New Roman, DejaVu Serif, serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, Menlo, monospace"

KAGIT = "#F4ECD6"      # kart kâğıdı
KAGIT_KENAR = "#D9CBA4"
MUREKKEP = "#24345C"   # dolma kalem mavisi (el yazısı)
BASKI = "#6F6652"      # soluk matbaa yazısı
DAMGA = "#34343F"      # posta damgası mürekkebi
KREM = "#F8F0DA"

# Ön yüzün iki hâli. Geometri ortak, yalnız renk ve gök cisimleri değişir.
GECE = dict(
    ad="gece",
    gok=[(0, "#070B24"), (0.30, "#1A1650"), (0.50, "#43286E"), (0.62, "#8E4479"),
         (0.70, "#E07E5E"), (0.76, "#F6B26B"), (1, "#F6B26B")],
    uzak_tepe="#5A3468", sehir_arka="#3A2560", sehir_on="#1B1440",
    orta_tepe="#130F30", on_tepe="#0A0C20",
    pencere="#FFD98A", gok_yazi="#F6EEDB", ad_yazi="#F6EEDB", alt_yazi="#B9B0DA",
    golge="0.50",
)
GUNDUZ = dict(
    ad="gunduz",
    gok=[(0, "#4A9EDE"), (0.40, "#9CCFF0"), (0.66, "#F3E9CF"), (0.76, "#F8E2B4"), (1, "#F8E2B4")],
    uzak_tepe="#A9C9C4", sehir_arka="#8FB0C2", sehir_on="#5C8299",
    orta_tepe="#3C6B62", on_tepe="#1E3F4A",
    pencere="#E6F1F6", gok_yazi="#16344C", ad_yazi="#FBF4E2", alt_yazi="#BFD9D6",
    golge="0.26",
)


def n(x):
    """Sayıyı kısa yazar: 12.0 -> 12, 12.345 -> 12.35"""
    return f"{x:.2f}".rstrip("0").rstrip(".")


def ortak_defs():
    """Kâğıt dokusu ve yumuşak gölge: bütün varlıklarda aynı."""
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


# ═══════════════════════════ ÖN YÜZ: ANKARA ═══════════════════════════
def binalar(rnd, x0, x1, taban, hmin, hmax, renk, pencere=None, gece=True, bosluklar=()):
    """Rastgele yükseklikte bina dizisi. bosluklar: (sol, sağ) aralıklarına bina konmaz."""
    s, x = "", x0
    while x < x1:
        w = rnd.randint(30, 60)
        h = rnd.randint(hmin, hmax)
        if not any(a < x + w and x < b for a, b in bosluklar):
            ust = taban - h
            s += f'<rect x="{x}" y="{ust}" width="{w}" height="{h + 30}" fill="{renk}"/>'
            if rnd.random() < 0.35:   # çatıda küçük çıkıntı (asansör kulesi, su deposu)
                cw = rnd.randint(8, 16)
                s += f'<rect x="{x + rnd.randint(3, w - cw - 3)}" y="{ust - 7}" width="{cw}" height="8" fill="{renk}"/>'
            if rnd.random() < 0.18:   # anten
                ax = x + rnd.randint(6, w - 6)
                s += f'<path d="M{ax} {ust} V{ust - 16}" stroke="{renk}" stroke-width="1.5"/>'
            if pencere:
                for py in range(ust + 9, taban - 6, 11):
                    for px in range(x + 6, x + w - 8, 9):
                        r = rnd.random()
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
    # seyir katının ışıklı pencere şeridi
    for i in range(11):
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
    # bina iskeleti: kolonlar ve döşemeler
    for kx in range(764, 856, 18):
        s += f'<path d="M{kx} 362 V268" stroke-width="2.6"/>'
    for ky in range(268, 362, 16):
        s += f'<path d="M762 {ky} H856" stroke-width="2.2"/>'
    # vinç gövdesi (kafes)
    s += '<path d="M734 362 V166 M742 362 V166" stroke-width="2"/>'
    zig = "M734 362"
    for i, y in enumerate(range(350, 166, -12)):
        zig += f" L{742 if i % 2 == 0 else 734} {y}"
    s += f'<path d="{zig}" stroke-width="1.1"/>'
    # bom (uzun kol) ve denge kolu
    s += '<path d="M742 161 H902 M742 168 H898 L902 161" stroke-width="1.8"/>'
    zig = "M742 168"
    for i, x in enumerate(range(752, 900, 10)):
        zig += f" L{x} {161 if i % 2 == 0 else 168}"
    s += f'<path d="{zig}" stroke-width="1"/>'
    s += '<path d="M734 164 H686" stroke-width="2.2"/>'
    # tepe ve gergi halatları
    s += '<path d="M734 164 L738 138 L742 164" stroke-width="1.8"/>'
    s += '<path d="M738 138 L880 161 M738 138 L690 164" stroke-width="1"/>'
    s += '</g>'
    s += f'<rect x="729" y="158" width="18" height="11" rx="1.5" fill="{c}"/>'      # kabin
    s += f'<rect x="684" y="164" width="18" height="13" fill="{c}"/>'               # denge ağırlığı
    kip = ' class="fener"' if gece else ""
    s += f'<circle{kip} style="animation-delay:.9s" cx="738" cy="136" r="2.8" fill="#FF5A4A"/>'
    # kancadaki yük: hafifçe sallanır (konum dış g, hareket iç g)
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


def on_yuz(t):
    W, H = 1200, 640
    PW, PH = 1068, 508            # resim alanı
    gece = t["ad"] == "gece"
    rnd = random.Random(6)

    gok = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in t["gok"])

    # ── gökyüzü ──
    gokyuzu = ""
    if gece:
        for _ in range(95):
            x, y = rnd.uniform(8, PW - 8), rnd.uniform(8, 300)
            if math.hypot(x - 902, y - 104) < 62:      # ayın çevresi boş kalsın
                continue
            if x < 560 and 48 < y < 118:               # selam yazısının arkası sade kalsın
                continue
            r = rnd.choice([0.7, 0.9, 1.1, 1.5])
            op = max(0.25, 1 - y / 360)                # ufka yaklaştıkça solar
            kip = rnd.choice(["p1", "p2", "p3", "", ""])
            ks = f' class="{kip}"' if kip else ""
            gokyuzu += f'<g opacity="{n(op)}"><circle{ks} cx="{n(x)}" cy="{n(y)}" r="{r}" fill="#FFF8E7"/></g>'
        gokyuzu += '''
      <circle cx="902" cy="104" r="96" fill="url(#hale)"/>
      <circle cx="902" cy="104" r="34" fill="#FFF4D6" mask="url(#hilal)"/>
      <g transform="translate(700 70)"><g class="kayan">
        <path d="M0 0 L46 -21" stroke="url(#iz)" stroke-width="2" stroke-linecap="round"/>
      </g></g>'''
    else:
        isin = "".join(
            f'<path d="M{n(58 * math.cos(a))} {n(58 * math.sin(a))} L{n(78 * math.cos(a))} {n(78 * math.sin(a))}"/>'
            for a in (math.radians(k * 30) for k in range(12)))
        gokyuzu += f'''
      <circle cx="902" cy="110" r="120" fill="url(#hale)"/>
      <g transform="translate(902 110)"><g class="isin" stroke="#FFF6CF" stroke-width="3.2"
         stroke-linecap="round" opacity="0.85">{isin}</g></g>
      <circle cx="902" cy="110" r="42" fill="#FFF6CF"/>'''
        for bx, by, olcek, kip in ((150, 190, 1.0, "bulut"), (610, 82, 0.8, "bulut2"), (760, 236, 0.62, "bulut")):
            gokyuzu += (f'<g transform="translate({bx} {by}) scale({olcek})"><g class="{kip}" fill="#FFFFFF" opacity="0.92">'
                        '<ellipse cx="0" cy="0" rx="58" ry="17"/><ellipse cx="-24" cy="-13" rx="26" ry="17"/>'
                        '<ellipse cx="12" cy="-20" rx="32" ry="22"/><ellipse cx="42" cy="-8" rx="22" ry="14"/></g></g>')
        for kx, ky, o in ((430, 160, 1.0), (458, 146, 0.8), (486, 166, 0.7)):
            gokyuzu += (f'<g transform="translate({kx} {ky}) scale({o})"><path class="kus" d="M-9 0 Q-4 -7 0 0 Q4 -7 9 0" '
                        f'stroke="#16344C" stroke-width="1.8" fill="none" stroke-linecap="round" opacity="0.7"/></g>')

    # ── şehir ──
    sehir = binalar(rnd, -10, 960, 362, 26, 70, t["sehir_arka"])
    sehir += binalar(rnd, 14, 930, 362, 44, 122, t["sehir_on"], t["pencere"], gece,
                     bosluklar=((214, 310), (676, 910)))
    sehir += atakule(t, gece) + santiye(t, gece)

    # ── enerji nakil hattı (sağ tepeler) ──
    hat = direk(972, 344, 74, t["sehir_on"]) + direk(1040, 330, 54, t["sehir_on"])
    for oran in (0.04, 0.2):
        y1, y2 = 344 - 74 + 74 * oran, 330 - 54 + 54 * oran
        hat += (f'<path d="M{n(972 + 17)} {n(y1)} Q1010 {n((y1 + y2) / 2 + 14)} {n(1040 - 12.4)} {n(y2)} '
                f'M{n(1040 + 12.4)} {n(y2)} Q1062 {n(y2 + 9)} 1090 {n(y2 - 4)} '
                f'M{n(972 - 17)} {n(y1)} Q930 {n(y1 + 34)} 900 {n(y1 + 40)}" '
                f'stroke="{t["sehir_on"]}" stroke-width="0.9" fill="none" opacity="0.85"/>')

    css = """
    .p1{animation:pir 3.2s ease-in-out infinite}
    .p2{animation:pir 4.6s ease-in-out infinite 1.1s}
    .p3{animation:pir 5.8s ease-in-out infinite 2.3s}
    .fener{animation:pir 1.8s ease-in-out infinite}
    .yuk{animation:salla 7s ease-in-out infinite}
    .kayan{animation:kay 13s linear infinite;opacity:0}
    .bulut{animation:suzul 60s ease-in-out infinite alternate}
    .bulut2{animation:suzul 84s ease-in-out infinite alternate-reverse}
    .isin{animation:don 120s linear infinite}
    .kus{animation:kanat 1.6s ease-in-out infinite alternate}
    @keyframes pir{0%,100%{opacity:1}50%{opacity:.22}}
    @keyframes salla{0%,100%{transform:rotate(-2.4deg)}50%{transform:rotate(2.4deg)}}
    @keyframes kay{0%,84%{opacity:0;transform:translate(0,0)}86%{opacity:1}
                   95%{opacity:1}100%{opacity:0;transform:translate(-250px,114px)}}
    @keyframes suzul{from{transform:translateX(-46px)}to{transform:translateX(64px)}}
    @keyframes don{to{transform:rotate(360deg)}}
    @keyframes kanat{from{transform:scaleY(1)}to{transform:scaleY(.45)}}
    @media (prefers-reduced-motion:reduce){*{animation:none!important}}
    """

    hale = ('<stop offset="0" stop-color="#FFF1C9" stop-opacity="0.42"/><stop offset="1" stop-color="#FFF1C9" stop-opacity="0"/>'
            if gece else
            '<stop offset="0" stop-color="#FFFBE6" stop-opacity="0.9"/><stop offset="1" stop-color="#FFFBE6" stop-opacity="0"/>')
    etiket = "gece" if gece else "gündüz"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"
     role="img" aria-label="Ankara'dan selamlar: Yunus Emre Canoğlu. Kurumsal iş yazılımı; backend, masaüstü ve saha sistemleri. Kartpostal ön yüzü, {etiket}.">
  <defs>{ortak_defs()}
    <style>{css}</style>
    <linearGradient id="gok" x1="0" y1="0" x2="0" y2="1">{gok}</linearGradient>
    <radialGradient id="hale">{hale}</radialGradient>
    <linearGradient id="iz" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <mask id="hilal"><rect x="850" y="50" width="110" height="110" fill="#fff"/>
      <circle cx="917" cy="95" r="29" fill="#000"/></mask>
    <clipPath id="resim"><rect width="{PW}" height="{PH}" rx="3"/></clipPath>
  </defs>

  <g transform="rotate(-1.1 600 320)">
    <rect x="40" y="52" width="1120" height="560" rx="10" fill="#000" opacity="{t['golge']}" filter="url(#golge)"/>
    <rect x="40" y="40" width="1120" height="560" rx="10" fill="{KAGIT}"/>

    <g transform="translate(66 66)">
      <g clip-path="url(#resim)">
        <rect width="{PW}" height="{PH}" fill="url(#gok)"/>
        {gokyuzu}
        <path d="M0 336 C120 306 240 324 360 328 S600 296 760 318 S980 292 {PW} 306 V{PH} H0 Z" fill="{t['uzak_tepe']}"/>
        {hat}
        {sehir}
        <path d="M0 378 C200 362 380 384 560 372 S900 358 {PW} 368 V{PH} H0 Z" fill="{t['orta_tepe']}"/>
        <path d="M0 404 C150 378 330 398 520 390 S860 410 {PW} 378 V{PH} H0 Z" fill="{t['on_tepe']}"/>

        <text x="44" y="100" font-family="{SERIF}" font-style="italic" font-size="45"
              fill="{t['gok_yazi']}" transform="rotate(-3 44 100)">Ankara'dan selamlar,</text>

        <text x="46" y="465" font-family="{SERIF}" font-weight="700" font-size="58" fill="#000" opacity="0.4"
              textLength="700" lengthAdjust="spacingAndGlyphs">YUNUS EMRE CANOĞLU</text>
        <text x="44" y="462" font-family="{SERIF}" font-weight="700" font-size="58" fill="{t['ad_yazi']}"
              textLength="700" lengthAdjust="spacingAndGlyphs">YUNUS EMRE CANOĞLU</text>
        <text x="46" y="491" font-family="{MONO}" font-size="13" fill="{t['alt_yazi']}" letter-spacing="2.2"
              textLength="604" lengthAdjust="spacing">KURUMSAL İŞ YAZILIMI · BACKEND, MASAÜSTÜ VE SAHA SİSTEMLERİ</text>

        <text x="1028" y="472" font-family="{MONO}" font-size="11.5" fill="{t['alt_yazi']}" letter-spacing="2.4"
              text-anchor="end">ANKARA · TÜRKİYE</text>
        <text x="1028" y="491" font-family="{MONO}" font-size="11.5" fill="{t['alt_yazi']}" letter-spacing="1.6"
              text-anchor="end" opacity="0.8">39°55′ K · 32°51′ D</text>
      </g>
      <rect width="{PW}" height="{PH}" rx="3" fill="none" stroke="#000" stroke-opacity="0.28"/>
    </g>

    <rect x="40" y="40" width="1120" height="560" rx="10" fill="#fff" filter="url(#doku)"/>
    <rect x="40.5" y="40.5" width="1119" height="559" rx="10" fill="none" stroke="{KAGIT_KENAR}"/>
  </g>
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


def arka_yuz():
    W, H = 1200, 640
    satirlar = [
        (232, "Kurumsal iş yazılımı geliştiriyorum."),
        (262, "Derdim demo değil; üretimde çalışan,"),
        (292, "bakımı yapılan, gerçek kullanıcısı"),
        (322, "olan sistemler."),
        (368, "Yazdığım ERP bir mühendislik firmasında"),
        (398, "her gün on kadar istemciyle çalışıyor."),
        (428, "Sunucusunu, ağını, yedeğini de ben kurdum."),
    ]
    mesaj = "".join(
        f'<text x="94" y="{y}" font-family="{SERIF}" font-style="italic" font-size="21" fill="{MUREKKEP}">{m}</text>'
        for y, m in satirlar)

    adres = ""
    for y, m in ((330, "Kime:  bu sayfaya uğrayan herkese"), (382, "linkedin.com/in/yunuscngluu"),
                 (434, "github.com/canogluy06-byte"), (486, "06 · Ankara · Türkiye")):
        adres += (f'<path d="M650 {y} H1102" stroke="{BASKI}" stroke-width="1" opacity="0.55"/>'
                  f'<text x="658" y="{y - 11}" font-family="{SERIF}" font-style="italic" font-size="21" fill="{MUREKKEP}">{m}</text>')

    dalga = "".join(
        f'<path d="M56 {y} q11 -7 22 0 t22 0 t22 0 t22 0 t22 0 t22 0 t22 0"/>' for y in (-27, -9, 9, 27))

    # puldaki küçük Atakule
    kule = ('<path d="M-3.5 96 L-2.2 52 H2.2 L3.5 96 Z"/><ellipse cx="0" cy="52" rx="7" ry="2.4"/>'
            '<path d="M-17 43 Q0 36 17 43 Q14 50 0 51 Q-14 50 -17 43 Z"/><path d="M-12 40.5 Q0 27 12 40.5 Z"/>'
            '<path d="M0 30 V14" stroke-width="1.4" stroke="#F8F0DA"/>')
    yildiz = "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in
                     ((-44, 22, 1.2), (-30, 40, 0.9), (-48, 58, 1), (38, 20, 1.1), (46, 46, 0.9),
                      (28, 62, 1), (-20, 16, 0.8), (18, 34, 0.8), (-38, 78, 0.8), (44, 80, 1)))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"
     role="img" aria-label="Kartpostalın arka yüzü. Merhaba, kurumsal iş yazılımı geliştiriyorum. Derdim demo değil; üretimde çalışan, bakımı yapılan, gerçek kullanıcısı olan sistemler. Yazdığım ERP bir mühendislik firmasında her gün on kadar istemciyle çalışıyor. Sunucusunu, ağını, yedeğini de ben kurdum. Yazılım yalnızca kodlanmaz, işletilir. Yunus.">
  <defs>{ortak_defs()}
    <pattern id="ucak" width="44" height="44" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
      <rect x="0" width="11" height="44" fill="#C8402F"/><rect x="22" width="11" height="44" fill="#2F4E9E"/>
    </pattern>
    <clipPath id="kart"><rect x="40" y="40" width="1120" height="560" rx="10"/></clipPath>
    <linearGradient id="pulgok" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#1A1650"/><stop offset="0.7" stop-color="#6B3F86"/><stop offset="1" stop-color="#E88F5C"/>
    </linearGradient>
    {delikli_maske("pulkenar", 0, 0, 144, 172, r=4.6, adim=13)}
    <path id="ustyay" d="M-42 0 A42 42 0 0 1 42 0"/>
    <path id="altyay" d="M-51 0 A51 51 0 0 0 51 0"/>
  </defs>

  <g transform="rotate(0.9 600 320)">
    <rect x="40" y="52" width="1120" height="560" rx="10" fill="#000" opacity="0.36" filter="url(#golge)"/>
    <g clip-path="url(#kart)">
      <rect x="40" y="40" width="1120" height="560" fill="{KAGIT}"/>
      <path fill="url(#ucak)" fill-rule="evenodd" d="M40 40h1120v560h-1120z M53 53h1094v534h-1094z"/>
    </g>

    <text x="600" y="108" font-family="{SERIF}" font-size="25" fill="{BASKI}" letter-spacing="13"
          text-anchor="middle">KARTPOSTAL</text>
    <text x="600" y="130" font-family="{MONO}" font-size="10" fill="{BASKI}" letter-spacing="2.6"
          text-anchor="middle" opacity="0.85">ELLE YAZILMIŞ SVG · DIŞ SERVİS YOK · TEMAYA GÖRE GECE / GÜNDÜZ</text>
    <path d="M612 152 V556" stroke="{BASKI}" stroke-width="1.2" opacity="0.55"/>

    <text x="94" y="190" font-family="{SERIF}" font-style="italic" font-size="27" fill="{MUREKKEP}">Merhaba,</text>
    {mesaj}
    <text x="94" y="474" font-family="{SERIF}" font-style="italic" font-weight="700" font-size="22"
          fill="{MUREKKEP}">Yazılım yalnızca kodlanmaz, işletilir.</text>
    <text x="566" y="532" font-family="{SERIF}" font-style="italic" font-size="31" fill="{MUREKKEP}"
          text-anchor="end">— Yunus</text>
    <path d="M432 546 C470 536 520 538 572 544" stroke="{MUREKKEP}" stroke-width="1.5" fill="none"
          stroke-linecap="round" opacity="0.8"/>

    <g transform="translate(958 80) rotate(2.2 72 86)">
      <rect x="3" y="6" width="144" height="172" fill="#000" opacity="0.22" filter="url(#golge)"/>
      <g mask="url(#pulkenar)">
        <rect width="144" height="172" fill="#FBF6E6"/>
        <rect x="11" y="11" width="122" height="112" fill="url(#pulgok)"/>
        <g fill="#FFF8E7" opacity="0.9" transform="translate(72 14)">{yildiz}</g>
        <g fill="#F8F0DA" transform="translate(72 24)">{kule}</g>
        <path d="M11 110 Q50 98 80 106 T133 102 V123 H11 Z" fill="#17123A"/>
        <rect x="14.5" y="14.5" width="115" height="105" fill="none" stroke="#F8F0DA" stroke-opacity="0.55"/>
        <text x="72" y="143" font-family="{SERIF}" font-weight="700" font-size="15" fill="{DAMGA}"
              letter-spacing="3.4" text-anchor="middle">ANKARA</text>
        <text x="72" y="160" font-family="{MONO}" font-size="10" fill="{BASKI}" letter-spacing="1.6"
              text-anchor="middle">.NET 10 · C#</text>
      </g>
    </g>

    <g transform="translate(902 178) rotate(-11)" fill="none" stroke="{DAMGA}" opacity="0.74">
      <circle r="56" stroke-width="2.2"/><circle r="36" stroke-width="1.2"/>
      <g stroke-width="1.5" stroke-linecap="round">{dalga}</g>
      <g stroke="none" fill="{DAMGA}" font-family="{MONO}" text-anchor="middle">
        <text font-size="10" letter-spacing="1.3"><textPath href="#ustyay" startOffset="50%">ANKARA · TÜRKİYE</textPath></text>
        <text font-size="10.5" letter-spacing="3"><textPath href="#altyay" startOffset="50%">★ 06 ★</textPath></text>
        <text y="-2" font-size="13.5" font-weight="700" letter-spacing="1">22 XII</text>
        <text y="15" font-size="13.5" font-weight="700" letter-spacing="2">2026</text>
      </g>
    </g>

    {adres}
    <text x="1102" y="560" font-family="{MONO}" font-size="9.5" fill="{BASKI}" letter-spacing="1.8"
          text-anchor="end" opacity="0.85">№ 06 — EL YAPIMI, TEK DOSYADAN ÜRETİLDİ</text>

    <rect x="40" y="40" width="1120" height="560" rx="10" fill="#fff" filter="url(#doku)"/>
    <rect x="40.5" y="40.5" width="1119" height="559" rx="10" fill="none" stroke="{KAGIT_KENAR}"/>
  </g>
</svg>
'''


# ═══════════════════════════ PUL KOLEKSİYONU ═══════════════════════════
def _ikon(ad):
    """Pul resmi: krem çizgiyle basit simge. Koordinatlar pul içi (panel 28..212 x 28..172)."""
    if ad == "katman":       # katmanlı mimari
        s = ""
        for k in (2, 1, 0):
            y = 80 + k * 21
            dolgu = ' fill="#F8F0DA" fill-opacity="0.28"' if k == 0 else ""
            s += f'<path d="M120 {y - 17} L172 {y} L120 {y + 17} L68 {y} Z"{dolgu}/>'
        return s
    if ad == "ag":           # beyin haritası: düğümler ve bağlar
        uclar = [(76, 70), (166, 66), (174, 118), (122, 146), (70, 124)]
        s = "".join(f'<path d="M120 100 L{x} {y}"/>' for x, y in uclar)
        s += '<path d="M76 70 L166 66 M174 118 L122 146 M70 124 L76 70" stroke-width="1.4" opacity="0.7"/>'
        s += "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="#F8F0DA"/>' for x, y in uclar)
        return s + '<circle cx="120" cy="100" r="10" fill="#F8F0DA"/>'
    if ad == "takvim":       # vade takvimi
        s = '<rect x="78" y="62" width="84" height="80" rx="7"/><path d="M78 82 H162 M98 54 V68 M142 54 V68"/>'
        for j in range(3):
            for i in range(4):
                x, y = 93 + i * 18, 97 + j * 15
                if (i, j) == (2, 1):
                    s += f'<circle cx="{x}" cy="{y}" r="7" fill="#F8F0DA"/>'
                else:
                    s += f'<circle cx="{x}" cy="{y}" r="2" fill="#F8F0DA" stroke="none"/>'
        return s
    if ad == "nota":         # müzik
        return ('<ellipse cx="98" cy="130" rx="11" ry="8" fill="#F8F0DA" transform="rotate(-18 98 130)"/>'
                '<ellipse cx="146" cy="120" rx="11" ry="8" fill="#F8F0DA" transform="rotate(-18 146 120)"/>'
                '<path d="M108 128 V72 L156 62 V118"/><path d="M108 72 L156 62 V74 L108 84 Z" fill="#F8F0DA"/>')
    if ad == "yazi":         # blog yazısı
        return ('<path d="M88 56 H134 L154 76 V146 H88 Z"/><path d="M134 56 V76 H154"/>'
                '<path d="M100 94 H142 M100 108 H142 M100 122 H142 M100 136 H126" stroke-width="2.2"/>')
    if ad == "koli":         # stok
        s = ""
        for x, y in ((76, 104), (122, 104), (99, 64)):
            s += f'<rect x="{x}" y="{y}" width="42" height="38" rx="2"/><path d="M{x + 21} {y} V{y + 12}" stroke-width="2"/>'
        return s
    if ad == "belge":        # JSON'dan belge
        return (f'<text x="84" y="113" font-family="{SERIF}" font-weight="700" font-size="38" fill="#F8F0DA" '
                f'stroke="none" text-anchor="middle">{{ }}</text>'
                '<path d="M112 100 H134 M127 93 L135 100 L127 107"/>'
                '<path d="M144 70 H166 L178 82 V130 H144 Z"/><path d="M152 96 H170 M152 108 H170 M152 120 H164" stroke-width="2"/>')
    if ad == "web":          # tarayıcı penceresi
        return ('<rect x="68" y="62" width="104" height="80" rx="7"/><path d="M68 80 H172"/>'
                '<circle cx="79" cy="71" r="2.2" fill="#F8F0DA" stroke="none"/>'
                '<circle cx="88" cy="71" r="2.2" fill="#F8F0DA" stroke="none"/>'
                '<circle cx="97" cy="71" r="2.2" fill="#F8F0DA" stroke="none"/>'
                '<rect x="80" y="92" width="34" height="38" rx="2"/>'
                '<path d="M124 96 H160 M124 108 H160 M124 120 H148" stroke-width="2.2"/>')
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


def pul(sira, baslik, teknoloji, kose, renk, simge, egim):
    W, H = 240, 300
    gorunen = baslik.replace("&amp;", "&")
    punto = min(19, 176 / (len(gorunen) * 0.57))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"
     role="img" aria-label="Pul {sira}: {baslik}. {teknoloji}">
  <defs>{ortak_defs()}
    {delikli_maske("kenar", 12, 12, 216, 272, r=5, adim=15.4)}
    <radialGradient id="isik" cx="0.28" cy="0.2" r="0.9">
      <stop offset="0" stop-color="#fff" stop-opacity="0.2"/><stop offset="1" stop-color="#000" stop-opacity="0.16"/>
    </radialGradient>
  </defs>
  <g transform="translate(120 150) rotate({egim}) scale(0.94) translate(-120 -150)">
    <rect x="14" y="17" width="216" height="272" fill="#000" opacity="0.34" filter="url(#golge-kucuk)"/>
    <g mask="url(#kenar)">
      <rect x="12" y="12" width="216" height="272" fill="#FBF6E6"/>
      <rect x="28" y="28" width="184" height="144" fill="{renk}"/>
      <rect x="28" y="28" width="184" height="144" fill="url(#isik)"/>
      <rect x="33.5" y="33.5" width="173" height="133" fill="none" stroke="#F8F0DA" stroke-opacity="0.5"/>
      <text x="41" y="51" font-family="{MONO}" font-size="10.5" fill="#F8F0DA" letter-spacing="1.4" opacity="0.9">№ {sira}</text>
      <text x="199" y="52" font-family="{SERIF}" font-weight="700" font-size="13.5" fill="#F8F0DA"
            text-anchor="end">{kose}</text>
      <g fill="none" stroke="#F8F0DA" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{_ikon(simge)}</g>
      <text x="120" y="202" font-family="{SERIF}" font-weight="700" font-size="{n(punto)}" fill="#2B2A33"
            text-anchor="middle">{baslik}</text>
      <text x="120" y="223" font-family="{MONO}" font-size="10.6" fill="{BASKI}" text-anchor="middle">{teknoloji}</text>
      <path d="M44 240 H196" stroke="{BASKI}" stroke-width="0.8" opacity="0.5"/>
      <text x="120" y="261" font-family="{MONO}" font-size="9.6" fill="{renk}" letter-spacing="2.2"
            text-anchor="middle" font-weight="700">DEPOYU AÇ →</text>
      <rect x="12" y="12" width="216" height="272" fill="#fff" filter="url(#doku)"/>
    </g>
  </g>
</svg>
'''


# ═══════════════════════════ İLETİŞİM ETİKETLERİ ═══════════════════════════
ETIKETLER = [
    ("linkedin", "LinkedIn",    "in/yunuscngluu",        "#2F4E9E"),
    ("eposta",   "E-posta",     "bir satır yaz, dönerim", "#C8402F"),
    ("depolar",  "Tüm depolar", "koleksiyonun tamamı",    "#2C6A50"),
]


def etiket(baslik, alt, renk):
    W, H = 260, 92
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"
     role="img" aria-label="{baslik}: {alt}">
  <defs>{ortak_defs()}
    <mask id="delik"><rect width="{W}" height="{H}" fill="#fff"/><circle cx="34" cy="46" r="6" fill="#000"/></mask>
  </defs>
  <path d="M34 46 C20 30 12 22 2 20" stroke="#B9A77A" stroke-width="2" fill="none" stroke-linecap="round"/>
  <g mask="url(#delik)">
    <path d="M40 17 H238 a6 6 0 0 1 6 6 V69 a6 6 0 0 1 -6 6 H40 L14 46 Z" fill="#000" opacity="0.32"
          filter="url(#golge-kucuk)" transform="translate(1 3)"/>
    <path d="M40 17 H238 a6 6 0 0 1 6 6 V69 a6 6 0 0 1 -6 6 H40 L14 46 Z" fill="{KAGIT}"/>
    <path d="M40 17 H238 a6 6 0 0 1 6 6 V69 a6 6 0 0 1 -6 6 H40 L14 46 Z" fill="#fff" filter="url(#doku)"/>
    <rect x="232" y="17" width="6" height="58" fill="{renk}"/>
    <circle cx="34" cy="46" r="9.5" fill="none" stroke="{KAGIT_KENAR}" stroke-width="2"/>
    <text x="58" y="44" font-family="{SERIF}" font-weight="700" font-size="22" fill="#2B2A33">{baslik}</text>
    <text x="58" y="62" font-family="{MONO}" font-size="10.8" fill="{BASKI}">{alt}</text>
  </g>
</svg>
'''


def yaz(ad, icerik):
    yol = os.path.join(CIKTI, ad)
    with open(yol, "w", encoding="utf-8", newline="\n") as f:
        f.write(icerik)
    print(f"  {ad:<28} {os.path.getsize(yol) / 1024:5.1f} KB")


if __name__ == "__main__":
    yaz("kart-on-gece.svg", on_yuz(GECE))
    yaz("kart-on-gunduz.svg", on_yuz(GUNDUZ))
    yaz("kart-arka.svg", arka_yuz())
    for dosya, sira, baslik, teknoloji, kose, renk, simge, egim in PULLAR:
        yaz(f"pul-{dosya}.svg", pul(sira, baslik, teknoloji, kose, renk, simge, egim))
    for dosya, baslik, alt, renk in ETIKETLER:
        yaz(f"etiket-{dosya}.svg", etiket(baslik, alt, renk))
    print("\nKartpostal hazır: 2 ön yüz, 1 arka yüz, 8 pul, 3 etiket")
