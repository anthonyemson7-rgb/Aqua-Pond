"""Build files/ap3-inner.css: restyles the inner pages (ap2 / appc classes) to the AP3 design.

The inner pages keep their Bricks content. This script reads the CSS those pages already use
(inner-src.css, a snapshot of the inline Bricks CSS of every inner page) and writes an
override layer that repeats only the declarations that need to change:

  * old colours (cream, moss, teal, blue) become the AP3 palette
  * Fraunces headings become AP3 Inter, bold, tight
  * uppercase tracked labels become sentence-case labels
  * 2-4px corners become 8px (cards) or pills (buttons)

Each override uses the same selector with one extra element ("html ") in front, so it wins
over the original whatever order the stylesheets load in.

Refresh the snapshot:  python3 build_inner.py --collect   (fetches the live inner pages)
Build:                 python3 build_inner.py
"""
import re, sys, time, urllib.request, urllib.error
from pathlib import Path
import tinycss2

HERE = Path(__file__).parent
SRC = HERE / 'inner-src.css'
OUT = HERE / 'files' / 'ap3-inner.css'
COOKIE = HERE / 'files' / 'ap3-cookie.css'
SITE = 'https://aquapond.co.uk'
PAGES = ['/pond-cleaning-services/', '/pond-clearance/', '/pond-maintenance-services/', '/pond-filtration-systems/',
         '/pond-repair/', '/koi-pond-maintenance/', '/water-feature-maintenance/', '/pond-health-check/',
         '/pond-design-installation/', '/waterfall-water-feature-installation/', '/fibreglass-pond-lining/',
         '/our-work/', '/about-us-aqua-pond-specialist/', '/areas-we-cover/', '/faqs/', '/contact-us/', '/thank-you/',
         '/terms-and-conditions/', '/privacy-policy/', '/pond-services-terms-and-conditions-on-going-services/',
         '/website-terms-and-conditions/', '/customer-complaints-policy/', '/blog/', '/water-soldier-plants/',
         '/no-such-page-404/']

FONT = '"AP3 Inter",Inter,Arial,sans-serif'

HEX = {
    # ap2 (cream and moss)
    'f8f5ee': 'ffffff', 'efe9dd': 'f1f6f3', 'e9e4d8': 'f1f6f3', 'f1eee6': 'f1f6f3', 'fbf9f4': 'f7faf8',
    '2f4637': '2e7d57', '3d5a47': '236445', '1d2a22': '10271d', '7b8b72': '5b6e64', '56664f': '2e7d57',
    'd9d1c1': 'dce5df', '28322b': '233a2f', '5b655d': '5b6e64', 'b08a4e': 'c7922c', 'cfd8bf': 'dce5df',
    '7a9c59': '2e7d57', 'b9c2a9': 'b5c9bd', 'd9dccf': 'dce5df', 'd9dfcf': 'dce5df', '3e4247': '233a2f',
    # appc (teal)
    '0f2a33': '10271d', '0b6e76': '2e7d57', '08545a': '236445', 'eef6f5': 'f1f6f3', 'd6e6e4': 'dce5df',
    '4b6268': '5b6e64',
    # ap (blue and lime)
    '2f74a5': '2e7d57', '1f3a56': '10271d', '17293d': '10271d', '4a841d': '2e7d57', '8cc63f': '6fd3a0',
    '2b2e31': '233a2f', '55595d': '5b6e64', 'e2e8ec': 'dce5df',
}
RGB = {
    (29, 42, 34): (16, 39, 29), (248, 245, 238): (255, 255, 255), (233, 228, 216): (241, 246, 243),
    (79, 138, 91): (46, 125, 87), (31, 58, 86): (16, 39, 29), (23, 41, 61): (16, 39, 29), (47, 70, 55): (46, 125, 87),
}


def collect():
    seen, out = set(), []
    for p in PAGES:
        url = SITE + p + '?nc=%d' % time.time_ns()
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        try:
            html = urllib.request.urlopen(req, timeout=60).read().decode('utf8', 'replace')
        except urllib.error.HTTPError as e:
            html = e.read().decode('utf8', 'replace')
        for m in re.finditer(r'<style([^>]*)>(.*?)</style>', html, re.S):
            attrs, css = m.group(1), m.group(2)
            if any(k in attrs for k in ('ap2-fonts', 'global-styles', 'classic-theme', 'img-auto-sizes')):
                continue
            for ctx, sel, decls in walk(tinycss2.parse_stylesheet(css, skip_comments=True, skip_whitespace=True)):
                key = (ctx, sel, decls)
                if key not in seen:
                    seen.add(key)
                    out.append(key)
        print('collected', p)
    lines = []
    for ctx, sel, decls in out:
        rule = '%s{%s}' % (sel, decls)
        lines.append('%s{%s}' % (ctx, rule) if ctx else rule)
    SRC.write_text('/* Snapshot of the inline Bricks CSS on the live inner pages. Made by build_inner.py --collect. */\n' + '\n'.join(lines) + '\n')
    print('wrote', SRC, len(out), 'rules')


def walk(nodes, ctx=''):
    for n in nodes:
        if n.type == 'qualified-rule':
            sel = ' '.join(tinycss2.serialize(n.prelude).split())
            decls = tinycss2.serialize(n.content).strip()
            yield ctx, sel, decls
        elif n.type == 'at-rule' and n.lower_at_keyword in ('media', 'supports') and n.content:
            inner = '@%s %s' % (n.lower_at_keyword, ' '.join(tinycss2.serialize(n.prelude).split()))
            yield from walk(tinycss2.parse_rule_list(n.content, skip_comments=True, skip_whitespace=True),
                            (ctx + ' ' if ctx else '') + inner)


def recolour(v):
    def h(m):
        x = m.group(1).lower()
        if len(x) == 3:
            x = ''.join(c * 2 for c in x)
        return '#' + HEX[x] if x in HEX else m.group(0)
    v2 = re.sub(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b', h, v)

    def r(m):
        t = tuple(int(float(x)) for x in m.group(2).split(','))
        return m.group(1) + '(' + ','.join(map(str, RGB[t])) if t in RGB else m.group(0)
    return re.sub(r'(rgba?)\(\s*(\d+\s*,\s*\d+\s*,\s*\d+)(?=\s*[,)])', r, v2)


def boost(sel):
    parts = []
    for p in sel.split(','):
        p = p.strip()
        if p.startswith(':root'):
            parts.append(':root:root' + p[5:])
        elif re.match(r'html\b', p):
            parts.append('html:not(#ap3-x)' + p[4:])
        elif re.match(r'body\b', p):
            parts.append('html ' + p)
        else:
            parts.append('html ' + p)
    return ','.join(parts)


QUIET = re.compile(r'quote|cite|text|lead|intro|small|body|caption|cap\b|desc|sub|note|meta|list|li\b|p\b|span', re.I)


def family(name):
    if name.startswith('--'):
        return name
    if name in ('font', 'letter-spacing', 'text-transform') or name.startswith('font-'):
        return 'font'
    if 'radius' in name:
        return 'radius'
    if name.startswith('border') or name.startswith('outline'):
        return 'border'
    if name.startswith('background'):
        return 'bg'
    if name.startswith('text-decoration'):
        return 'deco'
    return name


def transform(sel, decls, fams=None, touched=None):
    if re.search(r'\.ap3\b|\.ap2h\b|\.ap2f\b|bricks-color-|#wpadminbar', sel):
        return None
    try:
        items = tinycss2.parse_blocks_contents(decls, skip_comments=True, skip_whitespace=True)
    except Exception:
        return None
    out, have = [], {}
    heading = upper = False
    for d in items:
        if d.type != 'declaration':
            continue
        name = d.lower_name
        val = tinycss2.serialize(d.value).strip()
        imp = '!important' if d.important else ''
        have[name] = val
        new = None
        serif = re.search(r'Fraunces|font-head', val) or (re.search(r'Georgia|\bserif', val) and 'sans-serif' not in val)
        if name.startswith('--') and re.search(r'Fraunces', val):
            new = FONT
        elif name == 'font-family' and serif:
            new = FONT
            heading = True
        elif name == 'font' and serif:
            new = re.sub(r'(["\']?Fraunces["\']?|var\(--appc-font-head\)).*$', FONT, val)
            heading = True
        elif name == 'font-style' and val == 'italic':
            new = 'normal'
        elif name == 'text-transform' and val == 'uppercase':
            new = 'none'
            upper = True
        elif name in ('border-radius', 'border-top-left-radius', 'border-top-right-radius',
                      'border-bottom-left-radius', 'border-bottom-right-radius'):
            if re.fullmatch(r'(?:[234]px\s*)+', val):
                new = '999px' if re.search(r'btn|button|chip|tag|pill', sel, re.I) else '8px'
        if new is None:
            rc = recolour(val)
            if rc != val:
                new = rc
        if new is not None:
            out.append('%s:%s%s' % (name, new, imp))
            if touched is not None:
                touched.add(family(name))
        elif fams is not None and family(name) in fams:
            out.append('%s:%s%s' % (name, val, imp))
    if (heading or upper) and touched is not None:
        touched.add('font')
    if heading:
        quiet = bool(QUIET.search(sel)) and not re.search(r'\bh[1-4]\b|title|head|big|-h\b', sel)
        out.append('font-weight:%s' % ('500' if quiet else '750'))
        if not quiet:
            out.append('letter-spacing:-.015em')
    if upper:
        out.append('letter-spacing:0')
        out.append('font-weight:650')
        m = re.match(r'([\d.]+)px', have.get('font-size', ''))
        if (m and float(m.group(1)) < 14) or re.search(r'var\(--ap2-(label|small)\)', have.get('font-size', '')):
            out.append('font-size:14px')
    if not out:
        return None
    return boost(sel), ';'.join(out)


def build():
    css = SRC.read_text()
    rules = list(walk(tinycss2.parse_stylesheet(css, skip_comments=True, skip_whitespace=True)))
    fams = set()
    for ctx, sel, decls in rules:
        transform(sel, decls, touched=fams)
    print('property groups re-declared:', sorted(f for f in fams if not f.startswith('--')))
    groups, order, seen = {}, [], set()
    for ctx, sel, decls in rules:
        t = transform(sel, decls, fams=fams)
        if not t:
            continue
        key = (ctx,) + t
        if key in seen:
            continue
        seen.add(key)
        if ctx not in groups:
            groups[ctx] = []
            order.append(ctx)
        groups[ctx].append('%s{%s}' % t)
    lines = ['/* AP3 inner pages: restyles the ap2/appc page content to the AP3 design. Built by build_inner.py from inner-src.css. Do not edit by hand. */']
    for ctx in order:
        body = '\n'.join(groups[ctx])
        lines.append('%s{\n%s\n}' % (ctx, body) if ctx else body)
    lines.append(EXTRA)
    OUT.write_text('\n'.join(lines) + '\n')
    # The home page does not load ap3-inner.css; give it just the cookie banner rules.
    keep = lambda r: re.search(r'cookie|appc-ck|^:root:root', r) and not r.startswith('html :where')
    ck = []
    for ctx in order:
        rs = [r for r in groups[ctx] if keep(r)]
        if rs:
            ck.append('%s{\n%s\n}' % (ctx, '\n'.join(rs)) if ctx else '\n'.join(rs))
    ck += [r for r in EXTRA.split('\n') if keep(r)]
    COOKIE.write_text('/* AP3: cookie banner for the home page. Built by build_inner.py. */\n' + '\n'.join(ck) + '\n')
    print('wrote', COOKIE, COOKIE.stat().st_size, 'bytes')
    print('wrote', OUT, OUT.stat().st_size, 'bytes', sum(len(g) for g in groups.values()), 'rules')


# Hand-written additions on top of the generated overrides.
EXTRA = r'''
/* ---- hand-written ---- */
:root:root{--ap2-label:14px;--stone:#f1f6f3;--paper:#ffffff;--moss:#2e7d57;--moss-2:#236445;--sage:#5b6e64;--sage-ink:#2e7d57;--gold:#c7922c}
html .brxe-form .form-group.file label.choose-files{background:#2e7d57;color:#fff;border-radius:999px}
html .brxe-form .form-group.file label.choose-files:hover{background:#236445}
/* one mobile bar site-wide: the AP3 tab bar from the footer */
html .ap2-mbar{display:none!important}
/* blog post breadcrumb: posts with several categories must wrap on phones */
html .ap2 .ap2-crumbs{flex-wrap:wrap;row-gap:4px;min-width:0}
/* Bricks heading elements switched to <div> (template labels, not page sections) keep the heading look. */
html .ap2 div.brxe-heading{font-weight:750;letter-spacing:-.015em;color:#10271d;text-wrap:balance}
html .ap2 div.brxe-heading.ap2-h2{line-height:1.12}
html .ap2-cookie .ap2-cookie-title{font-weight:750!important;letter-spacing:-.015em}
/* The cookie notice is a slim strip on the bottom edge, so it never covers the hero's call and quote buttons: stacked on phones and tablets, one row on desktops. Each @media block is one line so the home page's cookie file keeps it. */
@media (max-width:999px){html .brxe-popup-11798.brx-popup{padding:0!important;justify-content:flex-end!important}html .brxe-popup-11798 .brx-popup-content{width:100%!important;max-width:none!important;border-radius:14px 14px 0 0;overflow:hidden}html .ap2-cookie.appc-ck{padding:14px 16px calc(14px + env(safe-area-inset-bottom))!important;gap:8px!important;border-radius:14px 14px 0 0;box-shadow:0 -12px 32px -14px rgba(16,39,29,.5)}html .ap2-cookie .ap2-cookie-title.appc-ck-title{font-size:17px!important;margin:0}html .ap2-cookie .ap2-cookie-text.appc-ck-text{font-size:14px!important;line-height:1.45;margin:0}html .ap2-cookie .ap2-cookie-btns{gap:8px!important;margin-top:4px}html .ap2-cookie .ap2-cookie-btn.appc-ck-btn{flex:1 1 0;min-height:44px;padding:10px 8px!important;white-space:nowrap}}
@media (min-width:1000px){html .brxe-popup-11798.brx-popup{padding:0!important;justify-content:flex-end!important;align-items:stretch!important}html .brxe-popup-11798 .brx-popup-content{width:100%!important;max-width:none!important;border-radius:0}html .ap2-cookie.appc-ck{display:grid!important;grid-template-columns:auto minmax(0,1fr) auto;align-items:center;column-gap:28px!important;row-gap:0!important;padding:14px max(24px,calc((100vw - 1240px)/2))!important;border-radius:0;box-shadow:0 -12px 32px -14px rgba(16,39,29,.45)}html .ap2-cookie .ap2-cookie-title.appc-ck-title{font-size:18px!important;margin:0;white-space:nowrap}html .ap2-cookie .ap2-cookie-text.appc-ck-text{font-size:14px!important;line-height:1.45;margin:0;max-width:62em}html .ap2-cookie .ap2-cookie-btns{gap:10px!important;margin:0;flex-wrap:nowrap}html .ap2-cookie .ap2-cookie-btn.appc-ck-btn{min-height:44px;padding:10px 18px!important;white-space:nowrap}}
html .brxe-section.ap2,html .ap2{font-family:"AP3 Inter",Inter,Arial,sans-serif}
html .ap2 em,html .ap2 i{font-style:normal}
html .ap2 h1 em,html .ap2 h2 em,html .ap2 h3 em{color:#2e7d57}
html .ap2 .ap2-btn{font-weight:700;letter-spacing:0;font-size:16px}
html #brx-content h1,html #brx-content h2,html #brx-content h3,html #brx-content h4{font-family:"AP3 Inter",Inter,Arial,sans-serif;font-style:normal}


/* ap-reviews blog block 2026-12-06 */
.appc-bl-reviews{margin:40px 0;padding:28px 24px;background:var(--ap-navy);border-radius:14px;color:#fff}
.appc-bl-reviews .appc-bl-reviews-kicker{margin:0 0 6px;color:var(--ap-lime);font-weight:700;font-size:14px;letter-spacing:.02em}
.appc-bl-reviews .appc-bl-reviews-title{margin:0 0 18px;color:#fff;font-weight:700;font-size:22px;line-height:1.3}
.appc-bl-reviews-grid{display:grid;gap:14px;grid-template-columns:1fr}
@media(min-width:720px){.appc-bl-reviews-grid{grid-template-columns:1fr 1fr}}
.appc-bl-reviews blockquote.appc-bl-review{margin:0;padding:18px;background:rgba(255,255,255,.08);border-left:4px solid var(--ap-green);border-radius:10px}
.appc-bl-reviews .appc-bl-review p{margin:0 0 10px;color:#fff;font-size:16px;line-height:1.55}
.appc-bl-reviews .appc-bl-review footer{color:rgba(255,255,255,.75);font-size:14px}
.appc-bl-reviews .appc-bl-reviews-link{display:inline-block;margin-top:16px;color:var(--ap-lime);font-weight:700}

/* Inner-page quote forms, 2026-12-07: visible labels and WCAG contrast, matching the home page forms */
html body .brxe-form input:not([type=checkbox]):not([type=radio]):not([type=submit]):not([type=file]):not(:focus),html body .brxe-form select:not(:focus),html body .brxe-form textarea:not(:focus){border-color:#7C8C83!important}
html body .brxe-form input::placeholder,html body .brxe-form textarea::placeholder{color:#5B6E64;opacity:1}
html body .ap2 .brxe-form label:not(.choose-files){text-transform:none;letter-spacing:0;font-size:15px;font-weight:650;color:#10271d}
html body .ap2 .brxe-form .form-group.file > label:not(.choose-files){position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
/* Cleaning price cards, 2026-12-07: pond size band as its own bold line */
html .ap2 .ap2-plan-unit .ap2-plan-size{display:block;margin-bottom:2px;font-size:17px;font-weight:700;line-height:1.3;color:#10271d}
html .ap2 .ap2-plan--feat .ap2-plan-unit .ap2-plan-size{color:#fff}
/* 2026-12-07: space between the lead and the next paragraph in page heroes (Contact page) */
html .ap2 .ap2-lead + .ap2-text{margin-top:14px}
/* 2026-12-07: inner page heroes in the home page's dark green, so every page opens the same way */
html body .ap2.ap2-hero{background:#12291F!important;color:#D3E0D8}
html body .ap2.ap2-hero :is(h1,.ap2-h1,.ap2-legal-title){color:#fff}
html body .ap2.ap2-hero :is(h1,.ap2-h1) em{color:#6FD3A0}
html body .ap2.ap2-hero :is(.ap2-lead,.ap2-text,.ap2-hero-meta,.ap2-caption,.ap2-work-intro,label,p){color:#D3E0D8}
html body .ap2.ap2-hero .ap2-kicker{color:#6FD3A0}
html body .ap2.ap2-hero a:not(.ap2-btn,.ap2-chip,.ap2-season-pill,.ap2-contact-card a){color:#fff}
html body .ap2.ap2-hero .ap2-btn--ghost{color:#fff;border-color:rgba(255,255,255,.7);background:transparent}
html body .ap2.ap2-hero .ap2-btn--ghost:hover{color:#fff;background:rgba(255,255,255,.08);border-color:#fff}
html body .ap2.ap2-hero .ap2-chip:not(.ap2-chip--solid){color:#fff;border-color:rgba(255,255,255,.35);background:rgba(255,255,255,.06)}
html body .ap2.ap2-hero .ap2-season-pill{color:#fff;border-color:rgba(255,255,255,.35);background:rgba(255,255,255,.08)}
html body .ap2.ap2-hero .ap2-season-dot{background:#6FD3A0}
html body .ap2.ap2-hero .ap2-contact-card,html body .ap2.ap2-hero .ap2-contact-card p{color:#233A2F}
html body .ap2.ap2-hero input[type=search]{background:#fff;color:#233A2F;border-color:#7C8C83}
html body .ap2.ap2-hero button[type=submit]:not(.ap2-btn){color:#fff}
html body .ap2.ap2-hero :is(a,button,input,summary):focus-visible{outline-color:#6FD3A0}
/* one label above the headline: while the seasonal badge shows, the small kicker label is hidden */
html body .ap2.ap2-hero:has(.ap2-season-pill) .ap2-kicker{display:none}
/* FAQs as fold-out answers (details/summary, no script); the question stays an h3 inside the summary */
html .ap2 details.ap2-faq-item > summary.ap2-faq-sum{display:flex;align-items:center;justify-content:space-between;gap:16px;cursor:pointer;list-style:none}
html .ap2 details.ap2-faq-item > summary.ap2-faq-sum::-webkit-details-marker{display:none}
html .ap2 details.ap2-faq-item > summary.ap2-faq-sum::after{content:"+";flex:none;font-size:26px;font-weight:400;line-height:1;color:#2e7d57}
html .ap2 details.ap2-faq-item[open] > summary.ap2-faq-sum::after{content:"\2212"}
html .ap2 details.ap2-faq-item > summary.ap2-faq-sum .ap2-faq-q{margin:0}
html .ap2 details.ap2-faq-item > summary.ap2-faq-sum ~ *{margin-top:10px}
html .ap2 details.ap2-faq-item > summary.ap2-faq-sum:focus-visible{outline:3px solid #A97A20;outline-offset:4px;border-radius:4px}'''

if __name__ == '__main__':
    if '--collect' in sys.argv:
        collect()
    build()
