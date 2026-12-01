"""Generate Public/css/icons.css (Lucide outline icons replacing FreeScout's
glyphicons) and Public/css/fonts.css (Geist fonts, embedded).

Usage:
    mkdir dl && cd dl
    for p in lucide-static@0.460.0 @fontsource-variable/geist@5.1.0 @fontsource-variable/geist-mono@5.1.0; do npm pack "$p"; done
    for t in *.tgz; do d="x-${t%.tgz}"; mkdir "$d" && tar -xzf "$t" -C "$d"; done
    cd .. && python3 tools/build_assets.py dl Public/css
"""
import base64, re, sys, urllib.parse
dl, css_dir = sys.argv[1], sys.argv[2]
icons_dir = f"{dl}/x-lucide-static-0.460.0/package/icons"

# FreeScout glyphicon -> Lucide icon (outline). '*' suffix = filled variant.
MAP = {
  'folder-open':'inbox', 'hand-right':'user-round', 'star-empty':'star', 'star':'star*',
  'duplicate':'mail', 'user':'user-round', 'lock':'lock', 'ban-circle':'circle-alert',
  'trash':'trash-2', 'phone':'message-square', 'search':'search', 'bell':'bell',
  'cog':'settings', 'envelope':'mail', 'paperclip':'paperclip', 'earphone':'phone',
  'comment':'message-circle', 'flag':'flag', 'pencil':'pencil', 'remove':'x', 'ok':'check',
  'info-sign':'info', 'exclamation-sign':'circle-alert', 'chevron-right':'chevron-right',
  'chevron-left':'chevron-left', 'chevron-down':'chevron-down', 'arrow-left':'arrow-left',
  'arrow-right':'arrow-right', 'arrow-down':'arrow-down', 'filter':'list-filter',
  'share-alt':'reply', 'edit':'notebook-pen', 'option-horizontal':'ellipsis',
  'option-vertical':'ellipsis-vertical', 'flash':'zap', 'hourglass':'hourglass',
  'volume-off':'bell-off', 'volume-up':'bell-ring', 'refresh':'refresh-cw', 'list-alt':'list',
  'th-list':'list', 'th-large':'layout-grid', 'eye-open':'eye', 'download-alt':'download',
  'print':'printer', 'log-out':'log-out', 'indent-left':'merge', 'globe':'globe',
  'bookmark':'bookmark', 'briefcase':'briefcase', 'wrench':'wrench', 'share':'forward',
  'transfer':'arrow-left-right', 'tag':'tag', 'tags':'tags', 'plus':'plus', 'minus':'minus',
  'calendar':'calendar', 'time':'clock', 'question-sign':'circle-help', 'link':'link',
  'picture':'image', 'menu-hamburger':'menu', 'send':'send', 'inbox':'inbox',
  'shopping-cart':'shopping-cart', 'gift':'gift', 'bullhorn':'megaphone', 'saved':'check-check',
  'repeat':'repeat', 'menu-left':'chevron-left', 'menu-right':'chevron-right',
  'triangle-left':'chevron-left', 'triangle-right':'chevron-right', 'menu-down':'chevron-down', 'menu-up':'chevron-up', 'forward':'forward', 'backward':'rewind',
}
# Context-specific overrides (selector -> Lucide icon)
EXTRA = {
  '.sidebar-menu li.user .glyphicon-user': 'contact-round',
  '.sidebar-buttons a.btn .glyphicon-envelope': 'square-pen',
  '.ct-new-conv .glyphicon-envelope': 'square-pen',
  '.sidebar-menu .glyphicon-star': 'star',
}

def svg_uri(name):
    filled = name.endswith('*'); name = name.rstrip('*')
    s = open(f"{icons_dir}/{name}.svg").read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'\sclass="[^"]*"', '', s)
    s = s.replace('stroke-width="2"', 'stroke-width="1.75"').replace('stroke="currentColor"', 'stroke="black"')
    if filled: s = s.replace('fill="none"', 'fill="black"')
    s = re.sub(r'\s+', ' ', s).replace('> <', '><').strip()
    return 'url("data:image/svg+xml,' + urllib.parse.quote(s, safe=" =:/;,'-.") + '")'

out = ["/* Outline icons replacing FreeScout's glyphicons.",
       "   Icons: Lucide (ISC licence, see ../fonts/Lucide-LICENSE.txt). Generated file; do not edit. */",
       ".ct-theme .glyphicon[class*='glyphicon-']::before { box-sizing: border-box; }"]
sels = []
for g, l in MAP.items():
    sel = f".ct-theme .glyphicon-{g}::before"
    sels.append(sel)
    out.append(f"{sel} {{ -webkit-mask-image: {svg_uri(l)}; mask-image: {svg_uri(l)}; }}")
for sel, l in EXTRA.items():
    s = f".ct-theme {sel}::before"; sels.append(s)
    out.append(f"{s} {{ -webkit-mask-image: {svg_uri(l)}; mask-image: {svg_uri(l)}; }}")
out.insert(3, ",\n".join(sels) + """ {
    content: "" !important;
    display: inline-block;
    width: 1em;
    height: 1em;
    background-color: currentColor;
    -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat;
    -webkit-mask-position: center; mask-position: center;
    -webkit-mask-size: contain; mask-size: contain;
    vertical-align: top;
}""")
open(f"{css_dir}/icons.css", "w").write("\n".join(out) + "\n")

# Fonts
R = {'latin':'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD',
     'latin-ext':'U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF'}
f = ["/* Geist and Geist Mono variable fonts (SIL Open Font License 1.1, see ../fonts/Geist-OFL.txt).",
     "   Embedded so they work wherever FreeScout serves this CSS from. Generated file; do not edit. */"]
for fam, pkg, stem in [('Geist Variable','fontsource-variable-geist-5.1.0','geist'),('Geist Mono Variable','fontsource-variable-geist-mono-5.1.0','geist-mono')]:
    for sub, rng in R.items():
        b = base64.b64encode(open(f"{dl}/x-{pkg}/package/files/{stem}-{sub}-wght-normal.woff2",'rb').read()).decode()
        f.append(f"@font-face{{font-family:'{fam}';font-style:normal;font-display:swap;font-weight:100 900;src:url(data:font/woff2;base64,{b}) format('woff2-variations');unicode-range:{rng}}}")
open(f"{css_dir}/fonts.css", "w").write("\n".join(f) + "\n")
print("ok", len(MAP)+len(EXTRA), "icons")
