"""Build the animated artwork of the README (assets/*.svg).

Hero banner with the photo and a typing line, a row of highlight tiles, a
divider and a contact banner. Everything is plain SVG with SMIL and CSS
animation, so it plays inside a GitHub README.

Run from the repository root:  python3 scripts/build_art.py
"""
import base64
import os

ROOT = os.path.join(os.path.dirname(__file__), '..')
ASSETS = os.path.join(ROOT, 'assets')

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
BG, INK, MUTED, LINE = '#0d1117', '#f0f6fc', '#9aa4af', '#30363d'
TEAL, BLUE, VIOLET = '#2dd4bf', '#38bdf8', '#a78bfa'

TYPED = [
    'custom Odoo modules.',
    'REST APIs for mobile apps.',
    'POS, MRP and HR solutions.',
    'AI-connected ERP workflows.',
    'dashboards teams rely on.',
]
CHIPS = ['Odoo 13 → 19', 'Python', 'PostgreSQL', 'OWL', 'REST APIs', 'AI · MCP']
HIGHLIGHTS = [
    ('5+', 'Years of experience'),
    ('40+', 'Custom Odoo modules'),
    ('13 → 19', 'Odoo versions'),
    ('350+', 'Commits in 2026'),
]

REDUCED = '@media (prefers-reduced-motion: reduce){*{animation:none!important}}'


def accent(name='accent', width=600):
    """A teal to blue to violet gradient that slides sideways."""
    return (
        f'<linearGradient id="{name}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{width}" y2="0" spreadMethod="reflect">'
        f'<stop offset="0" stop-color="{TEAL}"/><stop offset="0.5" stop-color="{BLUE}"/><stop offset="1" stop-color="{VIOLET}"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="{2 * width} 0" dur="9s" repeatCount="indefinite"/>'
        '</linearGradient>')


def fmt(values):
    return ';'.join('%.4g' % v for v in values)


def hero(photo_b64):
    W, H = 1200, 330
    cx, cy, r = 172, 165, 90
    x0, base, size = 322, 214, 37
    char = size * 0.6
    n = len(TYPED)
    seg = 1.0 / n
    typed, cursor_x, cursor_t = [], [], []
    for i, phrase in enumerate(TYPED):
        width = len(phrase) * char
        start, a, b, end = i * seg, i * seg + 0.30 * seg, i * seg + 0.80 * seg, i * seg + 0.96 * seg
        values, times = [0.0], [0.0]
        if start > 0:
            values.append(0.0); times.append(start)
        values += [width, width, 0.0]; times += [a, b, end]
        if end < 1:
            values.append(0.0); times.append(1.0)
        typed.append(
            f'<clipPath id="t{i}"><rect x="{x0}" y="{base - size}" width="0" height="{size + 16}">'
            f'<animate attributeName="width" dur="20s" repeatCount="indefinite" values="{fmt(values)}" keyTimes="{fmt(times)}"/>'
            f'</rect></clipPath>'
            f'<text x="{x0}" y="{base}" clip-path="url(#t{i})" font-family="{MONO}" font-size="{size}" font-weight="700" '
            f'fill="url(#accent)" textLength="{width:.1f}" lengthAdjust="spacingAndGlyphs">{phrase}</text>')
        cursor_x += [x0 + 4, x0 + width + 4, x0 + width + 4, x0 + 4]
        cursor_t += [start, a, b, end]
    cursor_x.append(x0 + 4); cursor_t.append(1.0)

    chips, x = [], x0
    for i, label in enumerate(CHIPS):
        width = len(label) * 9.4 + 30
        chips.append(
            f'<g class="chip" style="animation-delay:{0.5 + i * 0.12:.2f}s,{i * 0.4:.1f}s">'
            f'<rect x="{x:.1f}" y="250" width="{width:.1f}" height="34" rx="17" fill="#0d1117" fill-opacity="0.72" stroke="{TEAL}" stroke-opacity="0.45"/>'
            f'<text x="{x + width / 2:.1f}" y="272" text-anchor="middle" font-family="{SANS}" font-size="15" font-weight="600" fill="#d6dee7">{label}</text></g>')
        x += width + 12

    stars = ''.join(
        f'<circle cx="{px}" cy="{py}" r="{pr}" fill="{color}" class="star" style="animation-delay:{delay}s"/>'
        for px, py, pr, color, delay in [
            (1010, 60, 2.2, TEAL, 0), (1100, 120, 1.6, BLUE, 1.2), (940, 150, 1.8, VIOLET, 2.1), (1150, 240, 2.0, TEAL, 0.6),
            (1060, 280, 1.5, BLUE, 1.7), (880, 40, 1.5, VIOLET, 2.6), (60, 50, 1.6, BLUE, 0.9), (300, 300, 1.4, TEAL, 1.9)])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Mazharul Islam Bhuiyan, Senior Odoo Developer at Betopia Group, Dhaka. I build custom Odoo modules, REST APIs, POS, MRP and HR solutions.">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1a2b"/><stop offset="0.55" stop-color="{BG}"/><stop offset="1" stop-color="#17132b"/></linearGradient>
    {accent()}
    <filter id="blur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="46"/></filter>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="20"/></clipPath>
    <clipPath id="face"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>
    <pattern id="grid" width="34" height="34" patternUnits="userSpaceOnUse"><path d="M34 0H0V34" fill="none" stroke="#ffffff" stroke-opacity="0.045"/></pattern>
    <style>
      @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(10px) }} to {{ opacity: 1; transform: none }} }}
      @keyframes float {{ 0%,100% {{ transform: translateY(0) }} 50% {{ transform: translateY(-4px) }} }}
      @keyframes blink {{ 0%,49% {{ opacity: 1 }} 50%,100% {{ opacity: 0 }} }}
      @keyframes twinkle {{ 0%,100% {{ opacity: .15 }} 50% {{ opacity: .9 }} }}
      .in {{ animation: fadeUp .7s ease-out both }}
      .chip {{ animation: fadeUp .6s ease-out both, float 4.5s ease-in-out infinite }}
      .cursor {{ animation: blink 1s steps(1) infinite }}
      .star {{ animation: twinkle 3.4s ease-in-out infinite }}
      {REDUCED}
    </style>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <circle cx="980" cy="40" r="170" fill="{TEAL}" opacity="0.20" filter="url(#blur)"><animateTransform attributeName="transform" type="translate" values="0 0;-70 40;0 0" dur="13s" repeatCount="indefinite"/></circle>
    <circle cx="420" cy="330" r="170" fill="{VIOLET}" opacity="0.20" filter="url(#blur)"><animateTransform attributeName="transform" type="translate" values="0 0;80 -40;0 0" dur="16s" repeatCount="indefinite"/></circle>
    <circle cx="80" cy="60" r="120" fill="{BLUE}" opacity="0.14" filter="url(#blur)"><animateTransform attributeName="transform" type="translate" values="0 0;40 50;0 0" dur="18s" repeatCount="indefinite"/></circle>
    <rect width="{W}" height="{H}" fill="url(#grid)"/>
    {stars}
  </g>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="url(#accent)" stroke-opacity="0.45"/>

  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{TEAL}" stroke-width="2"><animate attributeName="r" values="{r};{r + 34}" dur="3s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.55;0" dur="3s" repeatCount="indefinite"/></circle>
  <circle cx="{cx}" cy="{cy}" r="{r + 16}" fill="none" stroke="{BLUE}" stroke-opacity="0.45" stroke-width="2" stroke-dasharray="3 11" stroke-linecap="round"><animateTransform attributeName="transform" type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="26s" repeatCount="indefinite"/></circle>
  <circle cx="{cx}" cy="{cy}" r="{r + 7}" fill="none" stroke="url(#accent)" stroke-width="5" stroke-dasharray="180 60 60 60" stroke-linecap="round"><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="9s" repeatCount="indefinite"/></circle>
  <image href="data:image/jpeg;base64,{photo_b64}" x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" clip-path="url(#face)" preserveAspectRatio="xMidYMin slice"/>

  <text class="in" x="{x0}" y="84" font-family="{SANS}" font-size="15" font-weight="700" letter-spacing="3.2" fill="{TEAL}">SENIOR ODOO DEVELOPER  ·  BETOPIA GROUP  ·  DHAKA</text>
  <text class="in" style="animation-delay:.15s" x="{x0}" y="150" font-family="{SANS}" font-size="56" font-weight="800" fill="{INK}">I build</text>
  {''.join(typed)}
  <rect class="cursor" x="{x0 + 4}" y="{base - size + 4}" width="4" height="{size + 2}" rx="2" fill="{TEAL}"><animate attributeName="x" dur="20s" repeatCount="indefinite" values="{fmt(cursor_x)}" keyTimes="{fmt(cursor_t)}"/></rect>
  {''.join(chips)}
</svg>
'''


def highlights():
    W, H, gap = 1200, 150, 24
    tile = (W - gap * 3) / 4
    parts = []
    for i, (number, label) in enumerate(HIGHLIGHTS):
        x = i * (tile + gap)
        perimeter = 2 * (tile - 2 + H - 22)
        parts.append(
            f'<g class="tile" style="animation-delay:{i * 0.15:.2f}s">'
            f'<rect x="{x + 1:.1f}" y="11" width="{tile - 2:.1f}" height="{H - 22}" rx="16" fill="{BG}" stroke="{LINE}"/>'
            f'<rect x="{x + 1:.1f}" y="11" width="{tile - 2:.1f}" height="{H - 22}" rx="16" fill="none" stroke="url(#accent)" stroke-width="2.5" '
            f'stroke-linecap="round" stroke-dasharray="{perimeter * 0.22:.0f} {perimeter * 0.78:.0f}">'
            f'<animate attributeName="stroke-dashoffset" from="{perimeter:.0f}" to="0" dur="6s" begin="{i * 0.8:.1f}s" repeatCount="indefinite"/></rect>'
            f'<text x="{x + tile / 2:.1f}" y="78" text-anchor="middle" font-family="{SANS}" font-size="44" font-weight="800" fill="url(#accent)">{number}</text>'
            f'<text x="{x + tile / 2:.1f}" y="110" text-anchor="middle" font-family="{SANS}" font-size="16" fill="{MUTED}">{label}</text></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="5+ years of experience, 40+ custom Odoo modules, Odoo versions 13 to 19, 350+ commits in 2026">
  <defs>{accent(width=400)}
    <style>
      @keyframes rise {{ from {{ opacity: 0; transform: translateY(14px) }} to {{ opacity: 1; transform: none }} }}
      .tile {{ animation: rise .7s ease-out both }}
      {REDUCED}
    </style>
  </defs>
  {''.join(parts)}
</svg>
'''


def divider():
    W = 1200
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="10" viewBox="0 0 {W} 10" role="presentation">
  <defs><linearGradient id="glow" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{TEAL}" stop-opacity="0"/><stop offset="0.5" stop-color="{BLUE}"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></linearGradient>
  <clipPath id="track"><rect x="0" y="4" width="{W}" height="2" rx="1"/></clipPath></defs>
  <rect x="0" y="4" width="{W}" height="2" rx="1" fill="{LINE}"/>
  <g clip-path="url(#track)"><rect x="-360" y="0" width="360" height="10" fill="url(#glow)"><animate attributeName="x" from="-360" to="{W}" dur="4.5s" repeatCount="indefinite"/></rect></g>
</svg>
'''


def contact():
    W, H = 1200, 190
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Have an Odoo project in mind? Email mazharul77.cse@gmail.com">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b2a2b"/><stop offset="0.5" stop-color="{BG}"/><stop offset="1" stop-color="#1b1638"/></linearGradient>
    {accent()}
    <filter id="blur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="40"/></filter>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="20"/></clipPath>
    <style>
      @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(10px) }} to {{ opacity: 1; transform: none }} }}
      .in {{ animation: fadeUp .7s ease-out both }}
      {REDUCED}
    </style>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <circle cx="140" cy="20" r="130" fill="{TEAL}" opacity="0.22" filter="url(#blur)"><animateTransform attributeName="transform" type="translate" values="0 0;90 40;0 0" dur="12s" repeatCount="indefinite"/></circle>
    <circle cx="1060" cy="180" r="140" fill="{VIOLET}" opacity="0.22" filter="url(#blur)"><animateTransform attributeName="transform" type="translate" values="0 0;-90 -40;0 0" dur="15s" repeatCount="indefinite"/></circle>
  </g>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="url(#accent)" stroke-opacity="0.5"/>
  <text class="in" x="{W / 2}" y="72" text-anchor="middle" font-family="{SANS}" font-size="36" font-weight="800" fill="{INK}">Have an Odoo project in mind?</text>
  <text class="in" style="animation-delay:.15s" x="{W / 2}" y="104" text-anchor="middle" font-family="{SANS}" font-size="17" fill="{MUTED}">Custom modules  ·  Implementation  ·  REST APIs  ·  Migration  ·  Consulting</text>
  <rect x="{W / 2 - 170}" y="124" width="340" height="44" rx="22" fill="none" stroke="{TEAL}" stroke-width="2"><animate attributeName="stroke-opacity" values="0.7;0;0.7" dur="2.4s" repeatCount="indefinite"/><animate attributeName="width" values="340;372;340" dur="2.4s" repeatCount="indefinite"/><animate attributeName="x" values="{W / 2 - 170};{W / 2 - 186};{W / 2 - 170}" dur="2.4s" repeatCount="indefinite"/></rect>
  <rect x="{W / 2 - 170}" y="124" width="340" height="44" rx="22" fill="url(#accent)"/>
  <text x="{W / 2}" y="152" text-anchor="middle" font-family="{SANS}" font-size="18" font-weight="700" fill="#06131a">mazharul77.cse@gmail.com  →</text>
</svg>
'''


def main():
    with open(os.path.join(ASSETS, 'mazharul-islam-bhuiyan.jpg'), 'rb') as handle:
        photo = base64.b64encode(handle.read()).decode()
    files = {
        'mazharul-islam-bhuiyan-senior-odoo-developer.svg': hero(photo),
        'highlights.svg': highlights(),
        'divider.svg': divider(),
        'contact.svg': contact(),
    }
    for name, content in files.items():
        with open(os.path.join(ASSETS, name), 'w', encoding='utf-8') as handle:
            handle.write(content)
    print('artwork:', ', '.join(files))


if __name__ == '__main__':
    main()
