"""Generate Public/css/dark-base.css: dark-mode overrides for FreeScout's own
stylesheets.

For every rule that sets a colour, emit the same selector (same specificity,
via :where) scoped to html.ct-dark, with the colour remapped for a dark UI.

Usage (needs: pip install tinycss2):
    python3 tools/gen_dark.py /path/to/freescout/public Public/css/dark-base.css

Re-run it against a new FreeScout release if FreeScout changes its colours.
"""
import sys, re, math
import tinycss2
FS = sys.argv[1].rstrip('/')
OUT = sys.argv[2]

# (file, late) -- "late" files are <link>ed after our CSS, so need +1 specificity
FILES = [
    ('css/bootstrap.css', False), ('css/select2/select2.min.css', False),
    ('js/featherlight/featherlight.min.css', False), ('js/featherlight/featherlight.gallery.min.css', False),
    ('css/magic-check.css', False), ('css/style.css', False),
    ('js/summernote/summernote.css', True), ('js/flatpickr/flatpickr.min.css', True),
]

NAMED = {'white': '#ffffff', 'black': '#000000', 'red': '#ff0000', 'gray': '#808080', 'grey': '#808080',
         'silver': '#c0c0c0', 'yellow': '#ffff00', 'green': '#008000', 'blue': '#0000ff', 'orange': '#ffa500',
         'whitesmoke': '#f5f5f5', 'lightgray': '#d3d3d3', 'lightgrey': '#d3d3d3', 'darkgray': '#a9a9a9', 'gainsboro': '#dcdcdc'}

def s2l(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def l2s(c):
    c = min(max(c, 0), 1)
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
def to_oklch(r, g, b):
    r, g, b = s2l(r), s2l(g), s2l(b)
    l = 0.4122214708*r + 0.5363325363*g + 0.0514459929*b
    m = 0.2119034982*r + 0.6806995451*g + 0.1073969566*b
    s = 0.0883024619*r + 0.2817188376*g + 0.6299787005*b
    l, m, s = l ** (1/3), m ** (1/3), s ** (1/3)
    L = 0.2104542553*l + 0.7936177850*m - 0.0040720468*s
    A = 1.9779984951*l - 2.4285922050*m + 0.4505937099*s
    B = 0.0259040371*l + 0.7827717662*m - 0.8086757660*s
    return L, math.hypot(A, B), math.atan2(B, A)
def from_oklch(L, C, H):
    A, B = C * math.cos(H), C * math.sin(H)
    for _ in range(20):  # reduce chroma until in gamut
        l = (L + 0.3963377774*A + 0.2158037573*B) ** 3
        m = (L - 0.1055613458*A - 0.0638541728*B) ** 3
        s = (L - 0.0894841775*A - 1.2914855480*B) ** 3
        r = 4.0767416621*l - 3.3077115913*m + 0.2309699292*s
        g = -1.2684380046*l + 2.6097574011*m - 0.3413193965*s
        b = -0.0041960863*l - 0.7034186147*m + 1.7076147010*s
        if all(-0.001 <= x <= 1.001 for x in (r, g, b)):
            break
        A *= 0.9; B *= 0.9
    return tuple(round(l2s(x) * 255) for x in (r, g, b))

def lerp(x, a, b, c, d):
    t = (x - a) / (b - a)
    t = min(max(t, 0), 1)
    return c + t * (d - c)

def remap(rgb, kind):
    L, C, H = to_oklch(*(v / 255 for v in rgb))
    if C < 0.02 and kind in ('bg', 'border'):
        C, H = 0.008, math.radians(265)   # greys -> the theme's cool greys
    if kind == 'bg':
        if L >= 0.80:            # light surfaces and tints -> dark surfaces
            L2 = lerp(L, 0.80, 1.0, 0.36, 0.205); C2 = min(C, 0.045) * 0.9
        elif L < 0.30:           # near-black (tooltips, overlays) -> raised dark
            L2 = lerp(L, 0, 0.30, 0.30, 0.36); C2 = C
        else:                    # mid tones (buttons, badges): keep the hue, dark
            L2 = min(L, 0.56); C2 = C  # enough for white text on top
    elif kind == 'border':
        if L >= 0.70:
            L2 = lerp(L, 0.70, 1.0, 0.45, 0.30); C2 = min(C, 0.03)
        else:
            L2 = L; C2 = C
    else:  # text
        if L > 0.985:            # white text sits on coloured buttons: keep
            return rgb
        if L >= 0.80:            # very faint text stays faint
            L2 = lerp(L, 0.80, 0.985, 0.62, 0.50); C2 = C
        elif L < 0.72:           # dark text -> light text
            L2 = lerp(L, 0.0, 0.72, 0.94, 0.72); C2 = min(C, 0.16)
        else:
            L2 = L; C2 = C
    return from_oklch(L2, C2, H)

def parse_colour(tok):
    """Return (rgb, alpha) for a colour token or None."""
    if tok.type == 'hash':
        h = tok.value
        if len(h) in (3, 4):
            h = ''.join(c * 2 for c in h)
        if len(h) not in (6, 8) or not re.fullmatch('[0-9a-fA-F]+', h):
            return None
        rgb = tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
        a = int(h[6:8], 16) / 255 if len(h) == 8 else 1
        return rgb, a
    if tok.type == 'ident' and tok.lower_value in NAMED:
        return parse_colour(tinycss2.ast.HashToken(0, 0, NAMED[tok.lower_value][1:], False))
    if tok.type == 'function' and tok.lower_name in ('rgb', 'rgba'):
        nums = [t for t in tok.arguments if t.type in ('number', 'percentage')]
        if len(nums) < 3:
            return None
        vals = [n.value * 2.55 if n.type == 'percentage' else n.value for n in nums[:3]]
        a = nums[3].value if len(nums) > 3 else 1
        if len(nums) > 3 and nums[3].type == 'percentage':
            a = nums[3].value / 100
        return tuple(int(round(v)) for v in vals), a
    return None

def fmt(rgb, a):
    if a >= 1:
        return '#%02x%02x%02x' % rgb
    return 'rgba(%d, %d, %d, %s)' % (*rgb, ('%.3f' % a).rstrip('0').rstrip('.'))

def kind_of(prop):
    if prop.startswith('background'):
        return 'bg'
    if prop.startswith('border') or prop.startswith('outline') or prop == 'column-rule-color':
        return 'border'
    if prop in ('color', 'fill', 'stroke', 'caret-color', 'text-decoration-color', '-webkit-text-fill-color'):
        return 'text'
    if prop in ('box-shadow', 'text-shadow'):
        return 'shadow'
    return None

def convert_value(prop, tokens):
    kind = kind_of(prop)
    changed = False
    out = []
    for tok in tokens:
        if tok.type == 'function' and tok.lower_name in ('url',) :
            out.append(tinycss2.serialize([tok])); continue
        if tok.type == 'url':
            out.append(tinycss2.serialize([tok])); continue
        if tok.type == 'function' and tok.lower_name.endswith('gradient'):
            inner, ch = convert_value(prop, tok.arguments)
            out.append(tok.name + '(' + inner + ')'); changed |= ch; continue
        c = parse_colour(tok)
        if c is None:
            out.append(tinycss2.serialize([tok])); continue
        rgb, a = c
        if kind == 'shadow':
            # light glows -> keep; dark shadows -> deeper for dark surfaces
            L = to_oklch(*(v / 255 for v in rgb))[0]
            if L < 0.5 and a < 1:
                out.append(fmt((0, 0, 0), min(1, a * 2.2))); changed = True
            elif L >= 0.5 and a >= 0.5:   # solid light shadows are drawn lines
                out.append(fmt(remap(rgb, 'border'), a)); changed = True
            else:
                out.append(tinycss2.serialize([tok]))
            continue
        new = remap(rgb, kind)
        if a < 1 and kind == 'bg':
            # translucent white -> translucent white is fine on dark; translucent black stays
            L = to_oklch(*(v / 255 for v in rgb))[0]
            if L > 0.8 or L < 0.2:
                out.append(tinycss2.serialize([tok])); continue
        out.append(fmt(new, a)); changed = True
    return ''.join(out), changed

SKIP_SEL = re.compile(r'@|::?-webkit-scrollbar|\.ct-|\bprint\b')

def prefix_selector(sel, late):
    parts = []
    for part in split_commas(sel):
        part = part.strip()
        if not part:
            continue
        m = re.match(r'^html\b', part)
        if m:
            parts.append('html:where(.ct-dark)' + part[4:])
        elif re.match(r'^body\b', part):
            parts.append(':where(html.ct-dark) ' + part)
        elif re.match(r'^:root\b', part):
            parts.append(':root:where(.ct-dark)' + part[5:])
        else:
            parts.append(':where(html.ct-dark) ' + ('body ' if late else '') + part)
    return ',\n'.join(parts)

def split_commas(sel):
    depth, cur, out = 0, '', []
    for ch in sel:
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        if ch == ',' and depth == 0:
            out.append(cur); cur = ''
        else:
            cur += ch
    out.append(cur)
    return out

def process(rules, late):
    out = []
    for r in rules:
        if r.type == 'qualified-rule':
            sel = tinycss2.serialize(r.prelude).strip()
            decls = tinycss2.parse_declaration_list(r.content, skip_whitespace=True, skip_comments=True)
            lines = []
            for d in decls:
                if d.type != 'declaration' or kind_of(d.lower_name) is None:
                    continue
                val, changed = convert_value(d.lower_name, d.value)
                if changed:
                    lines.append('    %s: %s%s;' % (d.lower_name, val.strip(), ' !important' if d.important else ''))
            if lines:
                out.append(prefix_selector(sel, late) + ' {\n' + '\n'.join(lines) + '\n}')
        elif r.type == 'at-rule' and r.lower_at_keyword in ('media', 'supports') and r.content is not None:
            inner = process(tinycss2.parse_rule_list(r.content, skip_whitespace=True, skip_comments=True), late)
            if inner:
                cond = tinycss2.serialize(r.prelude).strip()
                if 'print' in cond and 'screen' not in cond:
                    continue
                out.append('@%s %s {\n%s\n}' % (r.at_keyword, cond, '\n'.join(inner)))
    return out

blocks = []
for f, late in FILES:
    src = open(FS + '/' + f, encoding='utf-8').read()
    rules = tinycss2.parse_stylesheet(src, skip_whitespace=True, skip_comments=True)
    res = process(rules, late)
    blocks.append('/* ---- %s (%d rules) ---- */\n' % (f, len(res)) + '\n'.join(res))

hdr = """/*
 * Clearview Theme: dark versions of FreeScout's own colours.
 * GENERATED from FreeScout 1.8.253's stylesheets by tools/gen_dark.py; edit
 * dark.css for hand-made changes instead. Each rule keeps the original
 * selector's specificity (via :where), so theme.css still takes precedence,
 * and only applies while <html> has the ct-dark class.
 */
"""
open(OUT, 'w').write(hdr + '\n\n'.join(blocks) + '\n')
