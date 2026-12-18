"""Builds ../profile: Sailor's logo, wave and colour files. Run with the venv that has fonttools + brotli."""
import json, os, subprocess, sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OUT = sys.argv[1]
FONT = sys.argv[2]  # Schibsted Grotesk variable woff2

# Palette (from the admin, src/lib/sailor/styles/sailor.css)
INK, PAPER = '#13283d', '#f4f8fb'
NAVY, LIGHT = '#0b1620', '#e2edf5'
FJORD, TEAL = '#0b6e7f', '#4ec4d3'
WAVE_LIGHT, WAVE_DARK = '#9cc3d3', '#2c5068'

MAIN = 'M15.5 4.5 C22.5 8.5 25.5 14.5 26 20.5 L15.5 20.5 Z'
JIB = 'M13.5 8 C10.8 11.8 8.6 16.2 8 20.5 L13.5 20.5 Z'
WATER = 'M3.5 25.5 C6.5 23 10.5 28 13.5 25.5 C16.5 23 20.5 28 23.5 25.5 C25.5 23.8 27.3 24.3 28.5 25.2'
EMBLEM_BOX = (2, 3, 28, 26)  # x, y, w, h

_fonts = {}
def font(weight):
    if weight not in _fonts:
        f = TTFont(FONT)
        _fonts[weight] = instancer.instantiateVariableFont(f, {'wght': weight})
    return _fonts[weight]

def text_path(text, weight, size, x0, baseline, tracking_em=0.0):
    """Outlines of `text` as one SVG path, at `size` px with its baseline at y=`baseline`."""
    f = font(weight)
    upm = f['head'].unitsPerEm
    gs = f.getGlyphSet()
    cmap = f.getBestCmap()
    hmtx = f['hmtx']
    s = size / upm
    pen = SVGPathPen(gs)
    x = 0.0
    for ch in text:
        name = cmap[ord(ch)]
        tp = TransformPen(pen, (s, 0, 0, -s, x0 + x * s, baseline))
        gs[name].draw(tp)
        x += hmtx[name][0] + tracking_em * upm
    width = (x - tracking_em * upm) * s
    return pen.getCommands(), width

def cap_height(weight):
    f = font(weight)
    return getattr(f['OS/2'], 'sCapHeight', 0) or f['head'].unitsPerEm * 0.7, f['head'].unitsPerEm

def emblem_group(sail, jib, water, x, y, h):
    """The emblem drawn h px tall with its top-left at (x, y)."""
    bx, by, bw, bh = EMBLEM_BOX
    k = h / bh
    t = f'translate({x - bx * k:.3f} {y - by * k:.3f}) scale({k:.4f})'
    return (f'<g transform="{t}">'
            f'<path d="{MAIN}" fill="{sail}"/>'
            f'<path d="{JIB}" fill="{jib}"/>'
            f'<path d="{WATER}" fill="none" stroke="{water}" stroke-width="2.4" stroke-linecap="round"/>'
            f'</g>'), bw * k

def write(rel, content):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as fh:
        fh.write(content.strip() + '\n')
    return path

def png(svg_rel, png_rel, width, height=None):
    src = os.path.join(OUT, svg_rel)
    dst = os.path.join(OUT, png_rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    cmd = ['rsvg-convert', '-w', str(width)] + (['-h', str(height)] if height else []) + ['-o', dst, src]
    subprocess.run(cmd, check=True)

SVG = 'xmlns="http://www.w3.org/2000/svg"'

# --- Emblem -----------------------------------------------------------------
write('logo/emblem.svg', f'''
<svg {SVG} viewBox="2 3 28 26" fill="currentColor" role="img" aria-label="Sailor">
  <path d="{MAIN}"/>
  <path class="jib" d="{JIB}" opacity="0.6"/>
  <path fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" d="{WATER}"/>
</svg>''')
for theme, sail, jib in (('light', INK, FJORD), ('dark', LIGHT, TEAL)):
    write(f'logo/emblem-{theme}.svg', f'''
<svg {SVG} viewBox="2 3 28 26" role="img" aria-label="Sailor">
  <path d="{MAIN}" fill="{sail}"/>
  <path d="{JIB}" fill="{jib}"/>
  <path fill="none" stroke="{sail}" stroke-width="2.4" stroke-linecap="round" d="{WATER}"/>
</svg>''')
# The tile, rounded; square for places that round it themselves (GitHub, Slack avatars)
def tile(rx):
    return f'''
<svg {SVG} viewBox="0 0 32 32" role="img" aria-label="Sailor">
  <defs><clipPath id="sailor-emblem-tile"><rect width="32" height="32" rx="{rx}"/></clipPath></defs>
  <rect width="32" height="32" rx="{rx}" fill="{INK}"/>
  <path d="M15 5.5 C21.5 9.5 24.5 15 25 20.5 L15 20.5 Z" fill="{PAPER}"/>
  <path d="M13 9 C10.5 12.5 8.6 16.5 8 20.5 L13 20.5 Z" fill="{TEAL}"/>
  <path clip-path="url(#sailor-emblem-tile)" fill="none" stroke="{PAPER}" stroke-width="2.4" stroke-linecap="round" d="M-6.5 25 C-3.5 22.5 0.5 27.5 3.5 25 C6.5 22.5 10.5 27.5 13.5 25 C16.5 22.5 20.5 27.5 23.5 25 C26.5 22.5 30.5 27.5 33.5 25 C36.5 22.5 40.5 27.5 43.5 25"/>
</svg>'''
TILE = tile(8)
write('logo/emblem-tile.svg', TILE)
write('logo/emblem-square.svg', tile(0))
for size in (512, 1024):
    png('logo/emblem-square.svg', f'logo/png/emblem-square-{size}.png', size)
for size in (16, 32, 48, 180, 192, 512):
    png('logo/emblem-tile.svg', f'logo/png/emblem-tile-{size}.png', size)
for theme in ('light', 'dark'):
    png(f'logo/emblem-{theme}.svg', f'logo/png/emblem-{theme}-512.png', 512)

# --- Wordmark and lockup ----------------------------------------------------
WORD_WEIGHT, TRACK = 800, -0.025
cap, upm = cap_height(WORD_WEIGHT)

def wordmark_svg(fill):
    from fontTools.pens.boundsPen import BoundsPen
    size = 48
    f = font(WORD_WEIGHT)
    gs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f['hmtx']
    k = size / upm
    bp = BoundsPen(gs)
    x = 0.0
    for ch in 'Sailor':
        name = cmap[ord(ch)]
        gs[name].draw(TransformPen(bp, (k, 0, 0, -k, x * k, 0)))
        x += hmtx[name][0] + TRACK * upm
    x0, y0, x1, y1 = bp.bounds
    # Outlines with the baseline at 0, then a box tight around them
    d, _ = text_path('Sailor', WORD_WEIGHT, size, 0, 0, TRACK)
    return (f'<svg {SVG} viewBox="{x0:.2f} {y0:.2f} {x1 - x0:.2f} {y1 - y0:.2f}" role="img" aria-label="Sailor">'
            f'<path d="{d}" fill="{fill}"/></svg>'), x1 - x0, y1 - y0

svg, _, _ = wordmark_svg('currentColor')
write('logo/wordmark.svg', svg)
for theme, col in (('light', INK), ('dark', LIGHT)):
    write(f'logo/wordmark-{theme}.svg', wordmark_svg(col)[0])
    png(f'logo/wordmark-{theme}.svg', f'logo/png/wordmark-{theme}.png', 720)

def lockup(sail, jib, word, bg=None):
    mark_h = 36
    size = 24
    gap = 10
    capx = cap / upm * size
    g, mark_w = emblem_group(sail, jib, sail, 0, 0, mark_h)
    # The caps are centred on the whole mark, sail and waterline; on the sail alone the
    # name sits high, as the water weighs the mark down
    baseline = mark_h / 2 + capx / 2
    d, w = text_path('Sailor', WORD_WEIGHT, size, mark_w + gap, baseline, TRACK)
    width = mark_w + gap + w
    back = f'<rect width="100%" height="100%" fill="{bg}"/>' if bg else ''
    return f'<svg {SVG} viewBox="0 0 {width:.2f} {mark_h}" role="img" aria-label="Sailor">{back}{g}<path d="{d}" fill="{word}"/></svg>'

write('logo/lockup-light.svg', lockup(INK, FJORD, INK))
write('logo/lockup-dark.svg', lockup(LIGHT, TEAL, LIGHT))
png('logo/lockup-light.svg', 'logo/png/lockup-light.png', 960)
png('logo/lockup-dark.svg', 'logo/png/lockup-dark.png', 960)

# --- Wave -------------------------------------------------------------------
WAVE_MARK = 'M1 4 C3.5 1 6 1 8.5 4 S13.5 7 16 4 S18.5 1.5 19 2'
write('wave/wave-mark.svg', f'''
<svg {SVG} viewBox="0 0 20 8" aria-hidden="true">
  <path d="{WAVE_MARK}" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
</svg>''')
for theme, col in (('light', FJORD), ('dark', TEAL)):
    write(f'wave/wave-mark-{theme}.svg', f'''
<svg {SVG} viewBox="0 0 20 8" aria-hidden="true">
  <path d="{WAVE_MARK}" fill="none" stroke="{col}" stroke-width="1.5" stroke-linecap="round"/>
</svg>''')

SEA = [
    'M0 34 C75 18 225 50 300 34 C375 18 525 50 600 34 C675 18 825 50 900 34 C975 18 1125 50 1200 34',
    'M0 56 C90 42 210 68 300 56 C390 42 510 68 600 56 C690 42 810 68 900 56 C990 42 1110 68 1200 56',
    'M0 76 C100 66 200 84 300 76 C400 66 500 84 600 76 C700 66 800 84 900 76 C1000 66 1100 84 1200 76',
]
BOAT_MAIN = 'M15.5 4.5 C22.5 8.5 25.5 14.5 26 20.5 L15.5 20.5 Z'
BOAT_JIB = 'M13.5 8 C10.8 11.8 8.6 16.2 8 20.5 L13.5 20.5 Z'

def horizon(wave, sail, jib, bg=None, w=1200, h=130):
    # Sea in the bottom 90 units; the boat rides the first wave about two thirds across
    top = h - 90
    paths = ''.join(f'<path d="{p}" transform="translate(0 {top})"/>' for p in SEA)
    bx, bw = 0.66 * w, 46
    k = bw / 20
    by = top + 34 - 20.5 * k + 3 * k
    boat = (f'<g transform="translate({bx - 7 * k:.2f} {by:.2f}) scale({k:.3f})">'
            f'<path d="{BOAT_MAIN}" fill="{sail}"/><path d="{BOAT_JIB}" fill="{jib}"/></g>')
    back = f'<rect width="100%" height="100%" fill="{bg}"/>' if bg else ''
    return (f'<svg {SVG} viewBox="0 0 {w} {h}" aria-hidden="true">{back}'
            f'<g fill="none" stroke="{wave}" stroke-width="1.5">{paths}</g>{boat}</svg>')

write('wave/horizon-light.svg', horizon(WAVE_LIGHT, INK, FJORD))
write('wave/horizon-dark.svg', horizon(WAVE_DARK, LIGHT, TEAL))

# --- Social image (1200 x 630) ----------------------------------------------
def og(theme, lines=('The template-driven CMS', 'for SvelteKit.')):
    bg, ink, jib, muted, wave = ((NAVY, LIGHT, TEAL, '#92aabd', WAVE_DARK) if theme == 'dark'
                                 else (PAPER, INK, FJORD, '#4d6479', WAVE_LIGHT))
    W, H = 1200, 630
    mark_h, size = 96, 64
    capx = cap / upm * size
    g, mark_w = emblem_group(ink, jib, ink, 96, 150, mark_h)
    word, _ = text_path('Sailor', WORD_WEIGHT, size, 96 + mark_w + 24, 150 + mark_h / 2 + capx / 2, TRACK)
    tag1, _ = text_path(lines[0], 500, 46, 96, 340, -0.01)
    tag2, _ = text_path(lines[1], 500, 46, 96, 400, -0.01)
    sea = ''.join(f'<path d="{p}" transform="translate(0 {H - 100})"/>' for p in SEA)
    return (f'<svg {SVG} viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<rect width="{W}" height="{H}" fill="{bg}"/>{g}'
            f'<path d="{word}" fill="{ink}"/>'
            f'<path d="{tag1}" fill="{ink}"/><path d="{tag2}" fill="{muted}"/>'
            f'<g fill="none" stroke="{wave}" stroke-width="2">{sea}</g></svg>')

for theme in ('dark', 'light'):
    write(f'social/og-{theme}.svg', og(theme))
    png(f'social/og-{theme}.svg', f'social/og-{theme}.png', 1200, 630)
    # Norwegian, for /no
    write(f'social/og-{theme}-nb.svg', og(theme, ('Et maldrevet CMS', 'for SvelteKit.')))
    png(f'social/og-{theme}-nb.svg', f'social/og-{theme}-nb.png', 1200, 630)

# --- Motion -----------------------------------------------------------------
# The admin's three moving pieces, as standalone animated SVGs (from cms/src/lib/components/
# sailor/harbour/). Each wave drifts by exactly one period, so the loop has no seam, and
# prefers-reduced-motion stops it.
REDUCED = '@media (prefers-reduced-motion: reduce) { .wave { animation: none } }'

def periodic(y, period, start, end, c1, c2):
    """A wave along y from x=start to x=end, repeating every `period`. `c1` and `c2` are the
    curve's control points as (dx, dy) from the start of each period, as in the product."""
    d = f'M{start} {y}'
    x = start
    while x < end:
        d += (f' C{x + c1[0]:g} {y + c1[1]:g} {x + c2[0]:g} {y + c2[1]:g} {x + period:g} {y}')
        x += period
    return d

# The wake: two small waves, in buttons and other small busy states (WakeLoader)
def wake(col):
    return f'''
<svg {SVG} viewBox="0 0 16 16" role="img" aria-label="Working">
  <style>
    .wave {{ animation: drift 0.9s linear infinite }}
    .back {{ animation-duration: 1.4s }}
    @keyframes drift {{ to {{ transform: translateX(-8px) }} }}
    {REDUCED}
  </style>
  <g fill="none" stroke="{col}" stroke-width="1.6" stroke-linecap="round">
    <path class="wave" d="{periodic(5.5, 8, 0, 32, (2.4, -2), (5.6, 2))}"/>
    <path class="wave back" opacity="0.6" d="{periodic(10.5, 8, 0, 32, (2.4, -2), (5.6, 2))}"/>
  </g>
</svg>'''

write('motion/wake.svg', wake('currentColor'))
write('motion/wake-light.svg', wake(INK))
write('motion/wake-dark.svg', wake(LIGHT))
write('motion/wake-tile.svg', f'''
<svg {SVG} viewBox="0 0 32 32" role="img" aria-label="Working">
  <style>
    .wave {{ animation: drift 1.2s linear infinite }}
    .back {{ animation-duration: 1.8s }}
    @keyframes drift {{ to {{ transform: translateX(-16px) }} }}
    {REDUCED}
  </style>
  <defs><clipPath id="tile"><rect width="32" height="32" rx="8"/></clipPath></defs>
  <rect width="32" height="32" rx="8" fill="{INK}"/>
  <g clip-path="url(#tile)" fill="none" stroke-width="2.6" stroke-linecap="round">
    <path class="wave" stroke="{PAPER}" d="{periodic(12.5, 16, -16, 48, (4.8, -4), (11.2, 4))}"/>
    <path class="wave back" stroke="{TEAL}" d="{periodic(20.5, 16, -16, 48, (4.8, -4), (11.2, 4))}"/>
  </g>
</svg>''')

# The sail at anchor: the emblem with its waterline rolling, for waiting on a page (SailLoader)
def sail_loader(sail, jib):
    return f'''
<svg {SVG} viewBox="2 3 28 27" role="img" aria-label="Loading">
  <style>
    .wave {{ animation: roll 2.4s linear infinite }}
    @keyframes roll {{ to {{ transform: translateX(-10px) }} }}
    {REDUCED}
  </style>
  <defs>
    <linearGradient id="fade" x1="2" x2="30" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/>
      <stop offset="0.2" stop-color="#fff"/>
      <stop offset="0.8" stop-color="#fff"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <mask id="water" maskUnits="userSpaceOnUse" x="2" y="3" width="28" height="27">
      <rect x="2" y="3" width="28" height="27" fill="url(#fade)"/>
    </mask>
  </defs>
  <path fill="{sail}" d="{MAIN}"/>
  <path fill="{jib}" opacity="0.8" d="{JIB}"/>
  <g mask="url(#water)" fill="none" stroke="{jib}" stroke-width="1.6" stroke-linecap="round">
    <path class="wave" d="{periodic(25.5, 10, -6.5, 43.5, (3, -2.5), (7, 2.5))}"/>
  </g>
</svg>'''

write('motion/sail-loader-light.svg', sail_loader(INK, FJORD))
write('motion/sail-loader-dark.svg', sail_loader(LIGHT, TEAL))

# Header waves while saving: the contour lines under a page header drift in the primary
# colour (WaveHeader). At rest they are still and in the wave colour; see wave/horizon-*.
def header_waves(col):
    return f'''
<svg {SVG} viewBox="0 0 1200 60" preserveAspectRatio="none" aria-hidden="true">
  <style>
    .wave {{ animation: drift 1.1s linear infinite }}
    @keyframes drift {{ to {{ transform: translateX(-300px) }} }}
    {REDUCED}
  </style>
  <g fill="none" stroke="{col}" stroke-width="1.25">
    <path class="wave" vector-effect="non-scaling-stroke" d="{periodic(22, 300, 0, 1500, (75, -16), (225, 16))}"/>
    <path class="wave" vector-effect="non-scaling-stroke" d="{periodic(40, 300, 0, 1500, (90, -14), (210, 12))}"/>
  </g>
</svg>'''

write('motion/header-waves-light.svg', header_waves(FJORD))
write('motion/header-waves-dark.svg', header_waves('#087f8f'))

# --- Colours ----------------------------------------------------------------
tokens = {
    'light': {'background': PAPER, 'surface': '#ffffff', 'ink': INK, 'muted': '#4d6479', 'line': '#b9cfdd',
              'primary': FJORD, 'primary-ink': '#ffffff', 'focus': FJORD, 'wave': WAVE_LIGHT, 'jib': FJORD,
              'sidebar': INK, 'success': '#067748', 'warning': '#a74d09', 'danger': '#b91f2a'},
    'dark': {'background': NAVY, 'surface': '#132638', 'ink': LIGHT, 'muted': '#92aabd', 'line': '#22394c',
             'primary': '#087f8f', 'primary-ink': '#ffffff', 'focus': TEAL, 'wave': WAVE_DARK, 'jib': TEAL,
             'sidebar': NAVY, 'success': '#7bd389', 'warning': '#e3ae55', 'danger': '#f97066'},
}
write('colors/tokens.json', json.dumps(tokens, indent=2))
css = ['/* Sailor colours. Light by default, dark with prefers-color-scheme. */', ':root {']
css += [f'  --sailor-{k}: {v};' for k, v in tokens['light'].items()]
css += ['}', '', '@media (prefers-color-scheme: dark) {', '  :root {']
css += [f'    --sailor-{k}: {v};' for k, v in tokens['dark'].items()]
css += ['  }', '}']
write('colors/tokens.css', '\n'.join(css))

# --- Specimen page ----------------------------------------------------------
# index.html shows everything above, from the same constants, so it can't drift. It opens
# from disk; the type specimen uses the font copied next to it.
import shutil
from urllib.parse import quote
os.makedirs(os.path.join(OUT, 'type'), exist_ok=True)
shutil.copyfile(FONT, os.path.join(OUT, 'type', 'schibsted-grotesk.woff2'))

def inline(rel):
    """An SVG's markup, for the currentColor files that should take the panel's colour."""
    with open(os.path.join(OUT, rel)) as fh:
        return fh.read().strip()

def themed(base, note='', wide=False):
    """A light and a dark panel, each with that theme's file."""
    cls = ' wide' if wide else ''
    return (f'<div class="pair{cls}">'
            f'<figure class="panel light"><img src="{base}-light.svg" alt=""><figcaption>{base}-light.svg</figcaption></figure>'
            f'<figure class="panel dark"><img src="{base}-dark.svg" alt=""><figcaption>{base}-dark.svg</figcaption></figure>'
            f'</div>{f"<p class=note>{note}</p>" if note else ""}')

def both(rel, note=''):
    """One currentColor file, inlined on both panels so it takes each one's text colour."""
    svg = inline(rel)
    return (f'<div class="pair"><figure class="panel light">{svg}<figcaption>{rel}</figcaption></figure>'
            f'<figure class="panel dark">{svg}<figcaption>{rel}</figcaption></figure></div>'
            f'{f"<p class=note>{note}</p>" if note else ""}')

def single(rel, theme, note=''):
    return (f'<figure class="panel {theme}"><img src="{rel}" alt=""><figcaption>{rel}</figcaption></figure>'
            f'{f"<p class=note>{note}</p>" if note else ""}')

colour_rows = ''.join(
    f'<tr><th scope="row"><code>--sailor-{k}</code></th>'
    f'<td><span class="chip" style="background:{tokens["light"][k]}"></span><code>{tokens["light"][k]}</code></td>'
    f'<td><span class="chip" style="background:{tokens["dark"][k]}"></span><code>{tokens["dark"][k]}</code></td></tr>'
    for k in tokens['light'])

SPACING = [4, 8, 12, 16, 24, 32, 48]
spacing_rows = ''.join(f'<li><span class="bar" style="width:{n}px"></span><code>{n}px</code></li>' for n in SPACING)

wake_svg = inline('motion/wake.svg')
button = (f'<div class="pair"><figure class="panel light"><span class="button">{wake_svg}Saving</span>'
          f'<figcaption>wake.svg in a button</figcaption></figure>'
          f'<figure class="panel dark"><span class="button">{wake_svg}Saving</span>'
          f'<figcaption>wake.svg in a button</figcaption></figure></div>')

PAGE_CSS = """
@font-face { font-family: 'Schibsted Grotesk'; src: url('type/schibsted-grotesk.woff2') format('woff2'); font-weight: 400 900; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--sailor-background); color: var(--sailor-ink);
  font: 16px/1.5 'Schibsted Grotesk', system-ui, sans-serif; }
main { max-width: 1100px; margin: 0 auto; padding: 48px 24px; display: flex; flex-direction: column; gap: 48px; }
header { display: flex; flex-direction: column; gap: 12px; }
header img { height: 48px; width: auto; align-self: flex-start; }
h1 { margin: 0; font-size: 2rem; font-weight: 800; letter-spacing: -0.025em; }
h2 { margin: 0; font-size: 1.25rem; font-weight: 800; letter-spacing: -0.02em; display: flex; align-items: center; gap: 12px; }
h2::before { content: ''; width: 1.25rem; height: 0.5rem; background: var(--sailor-jib); mask: url("MASK_") center / contain no-repeat; }
h3 { margin: 0; font-size: 1rem; font-weight: 700; }
section { display: flex; flex-direction: column; gap: 16px; }
.item { display: flex; flex-direction: column; gap: 8px; }
p { margin: 0; color: var(--sailor-muted); max-width: 70ch; }
.note { font-size: 0.875rem; }
code { font: 0.8125rem/1.4 ui-monospace, monospace; }
.pair { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.pair.wide { grid-template-columns: 1fr; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 24px; }
figure { margin: 0; }
.panel { border-radius: 12px; border: 1px solid var(--sailor-line); padding: 24px; min-height: 140px;
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 12px; }
.panel.light { background: PAPER_; color: INK_; }
.panel.dark { background: NAVY_; color: LIGHT_; }
.panel img, .panel > svg { height: 56px; width: auto; max-width: 100%; }
.pair.wide .panel img { width: 100%; height: 48px; }
.panel.og img { height: auto; width: 100%; border-radius: 8px; }
.panel figcaption { font: 0.75rem ui-monospace, monospace; opacity: 0.7; }
.small img, .small > svg { height: 16px !important; }
.button { display: inline-flex; align-items: center; gap: 8px; padding: 8px 16px; border-radius: 8px;
  background: FJORD_; color: #fff; font-weight: 600; }
.button svg { width: 16px; height: 16px; }
table { border-collapse: collapse; width: 100%; }
th, td { text-align: left; padding: 8px 12px 8px 0; border-bottom: 1px solid var(--sailor-line); }
thead th { font-size: 0.875rem; color: var(--sailor-muted); font-weight: 600; }
td { white-space: nowrap; }
td code, th code { vertical-align: middle; }
.chip { display: inline-block; width: 24px; height: 24px; border-radius: 6px; vertical-align: middle;
  margin-right: 8px; border: 1px solid rgb(127 127 127 / 0.3); }
.weights { display: flex; flex-direction: column; gap: 8px; font-size: 1.75rem; letter-spacing: -0.02em; }
.weights span { display: flex; align-items: center; gap: 16px; }
.weights code { color: var(--sailor-muted); font-size: 0.8125rem; letter-spacing: 0; }
.spacing { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 8px; }
.spacing li { display: flex; align-items: center; gap: 12px; }
.bar { height: 12px; border-radius: 3px; background: var(--sailor-jib); }
""".replace('PAPER_', PAPER).replace('INK_', INK).replace('NAVY_', NAVY).replace('LIGHT_', LIGHT).replace('FJORD_', FJORD)
# Inline, so the mask also works when the page is opened from disk
PAGE_CSS = PAGE_CSS.replace('MASK_', 'data:image/svg+xml,' + quote(inline('wave/wave-mark.svg').replace('currentColor', '#000')))

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sailor brand profile</title>
<link rel="icon" href="logo/emblem-tile.svg">
<link rel="stylesheet" href="colors/tokens.css">
<style>{PAGE_CSS}</style>
</head>
<body>
<main>
<header>
  <picture>
    <source srcset="logo/lockup-dark.svg" media="(prefers-color-scheme: dark)">
    <img src="logo/lockup-light.svg" alt="Sailor">
  </picture>
  <h1>Brand profile</h1>
  <p>Logo, colours, type, wave and motion, built from <code>source/build.py</code>. The page follows
  your system's light or dark setting; every asset is shown on both. See <code>README.md</code> for
  how and where to use each one.</p>
</header>

<section>
  <h2>Logo</h2>
  <div class="grid">
    <div class="item"><h3>Emblem</h3>{themed('logo/emblem')}</div>
    <div class="item"><h3>Emblem, one colour</h3>{both('logo/emblem.svg', 'Takes the text colour.')}</div>
    <div class="item"><h3>Lockup</h3>{themed('logo/lockup')}</div>
    <div class="item"><h3>Wordmark</h3>{themed('logo/wordmark')}</div>
    <div class="item"><h3>App tile</h3>{single('logo/emblem-tile.svg', 'light', 'Below 24 px, use the tile, not the bare emblem.')}</div>
  </div>
</section>

<section>
  <h2>Colours</h2>
  <p>As <code>--sailor-*</code> custom properties in <code>colors/tokens.css</code>, and as JSON in
  <code>colors/tokens.json</code>. Teal is for dark backgrounds only.</p>
  <table>
    <thead><tr><th>Token</th><th>Light</th><th>Dark</th></tr></thead>
    <tbody>{colour_rows}</tbody>
  </table>
</section>

<section>
  <h2>Type</h2>
  <p>Schibsted Grotesk in the admin and the wordmark (ExtraBold, tracking −0.025em). sailorcms.io
  sets text in Geist and code in Geist Mono.</p>
  <div class="weights">
    <span style="font-weight:400">Template-driven CMS <code>400</code></span>
    <span style="font-weight:600">Template-driven CMS <code>600</code></span>
    <span style="font-weight:800;letter-spacing:-0.025em">Template-driven CMS <code>800</code></span>
  </div>
</section>

<section>
  <h2>Spacing</h2>
  <p>The admin spaces things in these steps only, as gaps on the container rather than margins on
  the items. Badges use 2px inside.</p>
  <ul class="spacing">{spacing_rows}</ul>
</section>

<section>
  <h2>Wave</h2>
  <div class="grid">
    <div class="item"><h3>Wave mark</h3>{themed('wave/wave-mark', 'Before section labels, in place of a dash, as on the headings here.')}</div>
  </div>
  <div class="item"><h3>Horizon</h3>{themed('wave/horizon', 'Full width under a hero, stretched.', wide=True)}</div>
</section>

<section>
  <h2>Motion</h2>
  <p>Water moves only while something is working, and stops when it's done. With reduced motion
  turned on in your system, everything here stands still.</p>
  <div class="grid">
    <div class="item"><h3>The wake</h3>{themed('motion/wake', 'Inside a button or next to a label while an action runs.')}</div>
    <div class="item"><h3>The wake, in a button</h3>{button}</div>
    <div class="item"><h3>The wake on the tile</h3>{single('motion/wake-tile.svg', 'light', 'Where the app icon itself is busy.')}</div>
    <div class="item"><h3>The sail at anchor</h3>{themed('motion/sail-loader', 'Waiting on a whole page or panel.')}</div>
  </div>
  <div class="item"><h3>Header waves while saving</h3>{themed('motion/header-waves', 'Under a page header while it saves; still and in the wave colour at rest.', wide=True)}</div>
</section>

<section>
  <h2>Social images</h2>
  <div class="grid">
    <figure class="panel og light"><img src="social/og-light.png" alt=""><figcaption>social/og-light.png</figcaption></figure>
    <figure class="panel og dark"><img src="social/og-dark.png" alt=""><figcaption>social/og-dark.png</figcaption></figure>
    <figure class="panel og light"><img src="social/og-light-nb.png" alt=""><figcaption>social/og-light-nb.png</figcaption></figure>
    <figure class="panel og dark"><img src="social/og-dark-nb.png" alt=""><figcaption>social/og-dark-nb.png</figcaption></figure>
  </div>
</section>
</main>
</body>
</html>"""
write('index.html', page)
print('done')
