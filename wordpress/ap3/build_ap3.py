#!/usr/bin/env python3
"""Build the AP3 (new design) package for the live WordPress site from concepts/home/index.html.

Output (in wordpress/ap3/files/):
  ap3.css       concept CSS scoped under .ap3, rem values scaled for the site's 10px root
  ap3.js        menu, dropdowns, before/after scrubber, area checker
  header.html   site-wide header (icon sprite, logo, nav with dropdowns, quote button)
  home.html     home page body; {{FORM_HERO}} and {{FORM_QUOTE}} are replaced by Bricks forms
  footer.html   site-wide footer and mobile tab bar
  fonts/        Inter (variable, latin)

The WordPress side (Code Snippet "AP3: new design") serves these files through the
[ap3 part="header|home|footer"] shortcode.
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "concepts" / "home" / "index.html"
OUT = Path(__file__).resolve().parent / "files"
REM_SCALE = 1.6  # live site: html { font-size: 10px }

html = SRC.read_text(encoding="utf-8")


def between(s: str, start: str, end: str, include=True) -> str:
    i = s.index(start)
    j = s.index(end, i) + (len(end) if include else 0)
    return s[i:j]


# ---------------------------------------------------------------- CSS
css = between(html, "<style>", "</style>", include=False)[len("<style>"):]
css = re.sub(r"@font-face\{[^}]*\}", "", css)
css = css.replace('--font:"Inter",Arial,sans-serif', '--font:"AP3 Inter",Inter,Arial,sans-serif')

EXTRA = r"""
/* ---------- WordPress integration ---------- */
.ap3{font-family:var(--font);font-size:1.0625rem;line-height:1.6;color:var(--text);-webkit-font-smoothing:antialiased}
.ap3 a{text-decoration-thickness:1px}
.ap3 button{font-family:var(--font)}
#brx-header:has(.ap3){position:sticky;top:var(--wp-admin--admin-bar--height,0px);z-index:100;background:#fff}
@media screen and (max-width:600px){
  #brx-header:has(.ap3){top:0}
}
#brx-header .ap3 .site-head{position:relative}

.ap3 h1,.ap3 h2,.ap3 h3,.ap3 h4{font-family:var(--font);text-transform:none}
.ap3 .lw,.ap3 .menu a,.ap3 .site-head .btn{white-space:nowrap}
.ap3 .menu > li.nav-extra{display:none}
.ap3 .qcard .brxe-form input:not([type=file]):not([type=checkbox]):not([type=radio]),.ap3 .qcard .brxe-form select{padding-left:2.9rem}
/* Nav with dropdowns */
.ap3 .nav{gap:0}
.ap3 .menu{display:flex;align-items:center;gap:1.35rem;list-style:none;margin:0;padding:0}
.ap3 .menu > li{position:relative;display:flex;align-items:center;gap:.15rem}
.ap3 .sub-toggle{display:grid;place-items:center;width:1.6rem;height:1.6rem;padding:0;border:0;border-radius:6px;background:none;color:var(--deep);cursor:pointer}
.ap3 .sub-toggle svg{width:.95rem;height:.95rem;transition:transform .15s}
.ap3 .sub-toggle[aria-expanded="true"] svg{transform:rotate(180deg)}
.ap3 .sub-toggle:hover{background:var(--ice)}
.ap3 ul.sub{display:none;position:absolute;top:calc(100% + .6rem);left:-1rem;min-width:15.5rem;list-style:none;margin:0;padding:.5rem;background:#fff;border:1px solid var(--line);border-radius:10px;box-shadow:0 18px 40px -18px rgba(16,39,29,.45);z-index:60}
.ap3 ul.sub::before{content:"";position:absolute;left:0;right:0;top:-.7rem;height:.7rem}
.ap3 ul.sub a{display:block;padding:.55rem .75rem;border:0;border-radius:6px;font-weight:600;font-size:.9375rem;white-space:nowrap}
.ap3 ul.sub a:hover,.ap3 ul.sub a[aria-current]{background:var(--ice);color:var(--green)}
.ap3 .menu > li:hover > ul.sub,.ap3 .menu > li:focus-within > ul.sub,.ap3 .menu > li.open > ul.sub{display:block}
.ap3 .nav .menu > li > a[aria-current]{color:var(--green);border-bottom-color:var(--green)}

/* Bricks forms inside the design */
.ap3 .brxe-form{display:grid;gap:.75rem;margin:0;width:100%}
.ap3 .brxe-form .form-group{margin:0;padding:0;width:100%;position:relative}
.ap3 .brxe-form .form-group:has(input[name="form-field-hpweb"]){position:absolute!important;left:-9999px;width:1px;height:1px;overflow:hidden}
.ap3 .brxe-form input:not([type=file]):not([type=checkbox]):not([type=radio]),.ap3 .brxe-form select,.ap3 .brxe-form textarea{width:100%;font:inherit;font-size:1rem;color:var(--text);background-color:#fff;border:1px solid #7C8C83;border-radius:6px;min-height:3.2rem;padding:.7rem 1rem;appearance:none;box-shadow:none;margin:0}
.ap3 .brxe-form input::placeholder,.ap3 .brxe-form textarea::placeholder{color:#5B6E64;opacity:1}
.ap3 .brxe-form select{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%235B6E64' stroke-width='2'%3E%3Cpath d='m6 9 6 6 6-6'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:right 1rem center;background-size:1.1rem;padding-right:2.75rem}
.ap3 .brxe-form select:invalid,.ap3 .brxe-form select:has(option[value=""]:checked){color:#5B6E64}
.ap3 .brxe-form textarea{min-height:7rem;resize:vertical}
.ap3 .brxe-form input:focus-visible,.ap3 .brxe-form select:focus-visible,.ap3 .brxe-form textarea:focus-visible{outline:3px solid rgba(46,125,87,.35);outline-offset:0;border-color:var(--green)}
.ap3 .brxe-form label:not(.choose-files){display:block;font-weight:650;font-size:.9375rem;margin:0 0 .35rem;color:var(--deep);padding:0;text-transform:none;letter-spacing:0}
.ap3 .brxe-form .form-group.file > label:not(.choose-files){display:none}
.ap3 .brxe-form .form-group.file label.choose-files{background:var(--green);color:#fff;border-radius:999px;justify-self:start;padding:0 1.25rem}
.ap3 .brxe-form .form-group.file label.choose-files:hover{background:var(--green-dark)}
.ap3 .brxe-form .form-group.file:focus-within label.choose-files{outline:3px solid var(--ochre-dark);outline-offset:2px}
.ap3 .brxe-form .submit-button-wrapper{margin-top:.35rem}
.ap3 .brxe-form .bricks-button[type=submit]{display:inline-flex;align-items:center;justify-content:center;gap:.6rem;width:100%;min-height:3.25rem;padding:.8rem 1.75rem;border:0;border-radius:999px;background:var(--green);color:#fff;font:700 1.0625rem/1.2 var(--font);cursor:pointer;box-shadow:0 8px 20px -10px rgba(46,125,87,.8);transition:background-color .15s,transform .15s}
.ap3 .brxe-form .bricks-button[type=submit]:hover{background:var(--green-dark);transform:translateY(-1px)}
.ap3 .brxe-form .bricks-button[type=submit] .text::after{content:"";display:inline-block;width:1.1em;height:1.1em;margin-left:.6rem;vertical-align:-.2em;background:currentColor;-webkit-mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M5 12h14M13 6l6 6-6 6'/%3E%3C/svg%3E") center/contain no-repeat;mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M5 12h14M13 6l6 6-6 6'/%3E%3C/svg%3E") center/contain no-repeat}
.ap3 .brxe-form .message{grid-column:1 / -1;margin:0;padding:.75rem 1rem;border-radius:6px;font-weight:650;font-size:.9375rem}
.ap3 .brxe-form .message.success{background:#E6F4EC;color:var(--green-dark)}
.ap3 .brxe-form .message.error{background:#FBEAE7;color:#9B2C1E}
/* Hero card: icons inside the fields */
.ap3 .qcard .brxe-form{margin-top:1.4rem}
.ap3 .qcard .brxe-form input:not([type=file]),.ap3 .qcard .brxe-form select{padding-left:2.9rem;background-repeat:no-repeat;background-size:1.15rem;background-position:1rem center}
.ap3 .qcard .brxe-form select{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%235B6E64' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 2.7s-6 6.6-6 11.3a6 6 0 0 0 12 0c0-4.7-6-11.3-6-11.3Z'/%3E%3C/svg%3E"),url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%235B6E64' stroke-width='2'%3E%3Cpath d='m6 9 6 6 6-6'/%3E%3C/svg%3E");background-position:1rem center,right 1rem center;background-size:1.15rem,1.1rem}
.ap3 .qcard input[name="form-field-name"]{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%235B6E64' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='8' r='4'/%3E%3Cpath d='M4 21a8 8 0 0 1 16 0'/%3E%3C/svg%3E")}
.ap3 .qcard input[name="form-field-phone"]{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%235B6E64' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2Z'/%3E%3C/svg%3E")}
.ap3 .qcard input[name="form-field-town"]{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%235B6E64' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z'/%3E%3Ccircle cx='12' cy='10' r='3'/%3E%3C/svg%3E")}
@media (min-width:1200px){
  .ap3 .qcard{padding-top:1.5rem}
  .ap3 .qcard .brxe-form{grid-template-columns:minmax(0,1fr) minmax(0,1fr);column-gap:.75rem;margin-top:1rem}
  .ap3 .qcard .brxe-form .submit-button-wrapper,.ap3 .qcard .brxe-form .message{grid-column:1 / -1}
  .ap3 .qcard .brxe-form select{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%235B6E64' stroke-width='2'%3E%3Cpath d='m6 9 6 6 6-6'/%3E%3C/svg%3E");background-position:right 1rem center;background-size:1.1rem;padding-left:1rem}
}

/* Full form: two columns, long fields full width */
.ap3 .big-form{display:block;min-width:0}
.ap3 .brxe-form,.ap3 .brxe-form .form-group{min-width:0}
.ap3 .big-form .brxe-form{grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:1rem}
.ap3 .big-form .brxe-form .form-group:has(select),.ap3 .big-form .brxe-form .form-group:has(textarea),.ap3 .big-form .brxe-form .form-group.file,.ap3 .big-form .brxe-form .submit-button-wrapper{grid-column:1 / -1}
.ap3 .big-form .qnote{margin-top:.75rem}
.ap3 .foot a.btn-white,.ap3 .foot a.btn-white:hover{color:var(--deep);text-decoration:none}
.ap3 .brxe-form .form-group.file{display:grid;grid-template-columns:minmax(0,1fr);gap:.5rem}
.ap3 .brxe-form .form-group label{max-width:100%;white-space:normal}
.ap3 .brxe-form .form-group.file input[type=file]{position:absolute;opacity:0;width:1px;height:1px}
.ap3 .brxe-form .file-result{display:none;align-items:center;gap:.5rem;font-size:.875rem;color:var(--text)}
.ap3 .brxe-form .file-result.show{display:flex}
.ap3 .brxe-form .file-result svg{display:none}
.ap3 .brxe-form .file-result .remove{border:0;background:none;color:var(--green);text-decoration:underline;cursor:pointer;padding:0;font:inherit}
@media (max-width:1150px){
  .ap3 .menu{flex-direction:column;align-items:stretch;gap:0}
  .ap3 .menu > li.nav-extra{display:flex}
  .ap3 .menu > li{flex-wrap:wrap;border-bottom:1px solid var(--line)}
  .ap3 .menu > li > a{flex:1;border-bottom:0;padding:.9rem 0;font-size:1.0625rem}
  .ap3 .sub-toggle{width:2.75rem;height:2.75rem}
  .ap3 ul.sub{position:static;display:none;flex-basis:100%;min-width:0;padding:0 0 .75rem .75rem;border:0;box-shadow:none;background:none}
  .ap3 ul.sub::before{display:none}
  .ap3 .menu > li:hover > ul.sub,.ap3 .menu > li:focus-within > ul.sub{display:none}
  .ap3 .menu > li.open > ul.sub{display:block}
  .ap3 ul.sub a{white-space:normal;padding:.55rem .5rem}
  .ap3 .nav{max-height:calc(100vh - 4.5rem);overflow-y:auto}
}
@media (max-width:640px){
  html body{padding-bottom:4.5rem}
  .ap3 .big-form .brxe-form{grid-template-columns:minmax(0,1fr)}
}
/* Spring campaign prompt above the home hero heading ([ap2_season only="spring"], empty outside the campaign) */
.ap3 .hero .ap2-season-pill{display:inline-flex;align-items:center;gap:.625rem;margin-bottom:1.25rem;padding:.5rem 1rem;border:1px solid rgba(255,255,255,.35);border-radius:999px;background:rgba(255,255,255,.08);color:#fff;font-size:.9rem;font-weight:600;line-height:1.3;text-decoration:none}
.ap3 .hero .ap2-season-pill:hover{border-color:var(--mint);color:#fff}
.ap3 .hero .ap2-season-dot{flex:0 0 8px;width:8px;height:8px;border-radius:50%;background:var(--mint);box-shadow:0 0 0 4px rgba(111,211,160,.18)}
"""
css += EXTRA
css = css.replace("max-width:1150px", "max-width:1200px")


def scope_selector(sel: str) -> str:
    sel = sel.strip()
    if not sel:
        return sel
    if sel == ":root":
        return ".ap3"
    if sel == "body":
        return ".ap3"
    if sel.startswith("html") or sel.startswith(".ap3") or sel.startswith("#brx-header"):
        return sel
    if sel in ("*", "*::before", "*::after"):
        return ".ap3 " + sel if sel != "*" else ".ap3,.ap3 *"
    if sel.startswith(":"):
        return ".ap3 " + sel
    return ".ap3 " + sel


def split_selectors(s: str) -> list[str]:
    parts, depth, cur = [], 0, ""
    for ch in s:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    return parts


def scope_block(block: str) -> str:
    out, i = [], 0
    while i < len(block):
        j = block.find("{", i)
        if j == -1:
            out.append(block[i:])
            break
        head = block[i:j]
        # find matching brace
        depth, k = 0, j
        while k < len(block):
            if block[k] == "{":
                depth += 1
            elif block[k] == "}":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        body = block[j + 1:k]
        h = head.strip()
        lead = head[: len(head) - len(head.lstrip())]
        if h.startswith("@media") or h.startswith("@supports"):
            out.append(f"{lead}{h}{{{scope_block(body)}}}")
        elif h.startswith("@keyframes"):
            out.append(f"{lead}{h.replace('@keyframes tick', '@keyframes ap3tick')}{{{body}}}")
        else:
            comment = ""
            m = re.match(r"(\s*/\*.*?\*/\s*)(.*)", h, re.S)
            if m:
                comment, h = m.group(1), m.group(2)
            sels = ",".join(scope_selector(x) for x in split_selectors(h))
            out.append(f"{lead}{comment}{sels}{{{body}}}")
        i = k + 1
    return "".join(out)


css = css.replace("body{font-size:1rem;padding-bottom:4.5rem}", "body{font-size:1rem}")
css = scope_block(css)
css = css.replace("animation:tick ", "animation:ap3tick ")
# html selector rules: keep only harmless ones
css = re.sub(r"(?m)^html\{[^}]*\}\n?", "", css)
assert not re.search(r"(^|[},])\s*body\s*\{", css), "unscoped body rule"


def scale_rem(m):
    v = float(m.group(1)) * REM_SCALE
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return f"{s}rem"


css = re.sub(r"(?<![\w.])(\d*\.?\d+)rem\b", scale_rem, css)
# The wordmark is visual, not emphasis: a <b> there is flagged as repeated bold text on every page by SEO audits.
css = css.replace(".lw b", ".lw .lw-n")
# Footer column titles are labels, not headings: Seobility counts every h2 towards "too many headings".
css = css.replace(".foot h2{color:#fff;font-size:1.6rem;font-weight:750}", ".foot .foot-h{margin:0;color:#fff;font-size:1.6rem;font-weight:750;line-height:1.15;letter-spacing:-.015em}")
# White on ochre is 2.8:1 (fails WCAG AA). Dark green on ochre is 5.7:1; the hover goes lighter (6.7:1) so it still passes.
css = css.replace("btn-ochre{background:var(--ochre);color:#fff}", "btn-ochre{background:var(--ochre);color:var(--deep)}")
css = css.replace("btn-ochre:hover{background:var(--ochre-dark);color:#fff}", "btn-ochre:hover{background:#D6A040;color:var(--deep)}")
FONT = "@font-face{font-family:\"AP3 Inter\";font-style:normal;font-weight:100 900;font-display:swap;src:url(/wp-content/uploads/ap3/fonts/inter-latin-wght-normal.woff2) format(\"woff2\")}\n"
css = FONT + "/* AP3 new design. Built from concepts/home/index.html by wordpress/ap3/build_ap3.py. Do not edit by hand. */\n" + css

# ---------------------------------------------------------------- HTML parts
sprite = between(html, '<svg width="0" height="0"', "</svg>")
sprite = sprite.replace("<defs>", '<defs>\n    <symbol id="i-chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></symbol>', 1)
logo_svg = re.search(r'<svg class="lp".*?</svg>', html, re.S).group(0)
lockup = logo_svg + '<span class="lw"><span class="lw-n">Aqua Pond</span><small>Pond cleaning and care</small></span>'

MENU = [
    ("Pond cleaning", "/pond-cleaning-services/", [("Pond cleaning", "/pond-cleaning-services/"), ("Pond clearance", "/pond-clearance/")]),
    ("Maintenance", "/pond-maintenance-services/", [
        ("Maintenance plans", "/pond-maintenance-services/"),
        ("Pumps, filters and UV", "/pond-filtration-systems/"),
        ("Pond repairs", "/pond-repair/"),
        ("Koi pond maintenance", "/koi-pond-maintenance/"),
        ("Water feature maintenance", "/water-feature-maintenance/"),
        ("Pond health check", "/pond-health-check/"),
    ]),
    ("Installation", "/pond-design-installation/", [
        ("Pond design and installation", "/pond-design-installation/"),
        ("Waterfalls and water features", "/waterfall-water-feature-installation/"),
        ("Fibreglass pond lining", "/fibreglass-pond-lining/"),
    ]),
    ("Our work", "/our-work/", []),
    ("About", "/about-us-aqua-pond-specialist/", [
        ("About Anthony and the team", "/about-us-aqua-pond-specialist/"),
        ("Areas we cover", "/areas-we-cover/"),
        ("Case studies", "/pond-cleaning-case-studies/"),
        ("FAQs", "/faqs/"),
        ("Pond blog", "/blog/"),
    ]),
    ("Contact", "/contact-us/", []),
]
items = []
for n, (label, href, sub) in enumerate(MENU):
    if sub:
        subs = "".join(f'<li><a href="{h}">{t}</a></li>' for t, h in sub)
        items.append(
            f'<li class="has-sub"><a href="{href}">{label}</a>'
            f'<button class="sub-toggle" type="button" aria-expanded="false" aria-controls="ap3-sub-{n}" aria-label="More {label.lower()} pages">'
            f'<svg aria-hidden="true"><use href="#i-chev"/></svg></button>'
            f'<ul class="sub" id="ap3-sub-{n}">{subs}</ul></li>'
        )
    else:
        items.append(f'<li><a href="{href}">{label}</a></li>')
items.append('<li class="nav-extra"><a href="tel:01525552150">Call 01525 552150</a></li>')

header = f"""<div class="ap3">
{sprite}
<div class="site-head">
  <div class="wrap">
    <a class="logo" href="/" aria-label="Aqua Pond home">{lockup}</a>
    <nav class="nav" id="ap3-nav" aria-label="Main"><ul class="menu">{''.join(items)}</ul></nav>
    <a class="btn btn-green ap3-quote" href="/contact-us/"><svg class="icon" aria-hidden="true"><use href="#i-doc"/></svg>Get a free quote</a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="ap3-nav" aria-label="Menu"><span></span></button>
  </div>
</div>
</div>
"""

ticker = between(html, '<div class="ticker"', "</div>")
main = between(html, '<section class="hero"', "</main>", include=False)
# hero form -> Bricks form
main = re.sub(r'<form class="qform" id="hero-form".*?</form>',
              '{{FORM_HERO}}\n        <p class="qnote">We only use your details to reply to your enquiry. <a href="/privacy-policy/">Privacy policy</a>.</p>',
              main, flags=re.S)
main = re.sub(r'<form class="big-form" id="quote-form".*?</form>',
              '<div class="big-form">{{FORM_QUOTE}}\n      <p class="qnote">We only use your details to reply to your enquiry. <a href="/privacy-policy/">Privacy policy</a>.</p></div>',
              main, flags=re.S)
main = main.replace("../../src/wp-content/", "/wp-content/")
assert "{{FORM_HERO}}" in main and "{{FORM_QUOTE}}" in main
# seasonal campaign prompt above the hero heading (filled by [ap2_season style="pill" only="spring"])
main = main.replace('<h1 id="hero-title">', '{{SEASON}}\n      <h1 id="hero-title">', 1)
assert "{{SEASON}}" in main
home = f'<div class="ap3 ap3-home">\n{ticker}\n{main.rstrip()}\n</div>\n'

footer_html = f"""<div class="ap3">
<div class="foot">
  <div class="wrap">
    <div>
      <a class="foot-logo" href="/" aria-label="Aqua Pond home">{lockup}</a>
      <p>Pond cleaning, maintenance and repairs from Leighton Buzzard, covering Bedfordshire, Hertfordshire and Buckinghamshire.</p>
      <p class="foot-social"><a href="https://www.facebook.com/aquapondltd" rel="noopener" target="_blank">Facebook<span class="vh"> (opens in a new tab)</span></a><span aria-hidden="true"> &nbsp;·&nbsp; </span><a href="https://www.instagram.com/aquapondltd/" rel="noopener" target="_blank">Instagram<span class="vh"> (opens in a new tab)</span></a><span aria-hidden="true"> &nbsp;·&nbsp; </span><a href="https://uk.pinterest.com/aquariumandpondmaintenance/" rel="noopener" target="_blank">Pinterest<span class="vh"> (opens in a new tab)</span></a></p>
    </div>
    <div>
      <div class="foot-h" id="foot-h-services">Services</div>
      <ul aria-labelledby="foot-h-services">
        <li><a href="/pond-cleaning-services/">Pond cleaning</a></li>
        <li><a href="/pond-clearance/">Pond clearance</a></li>
        <li><a href="/pond-maintenance-services/">Maintenance plans</a></li>
        <li><a href="/pond-filtration-systems/">Pumps, filters and UV</a></li>
        <li><a href="/pond-repair/">Pond repairs</a></li>
        <li><a href="/pond-design-installation/">Pond installation</a></li>
      </ul>
    </div>
    <div>
      <div class="foot-h" id="foot-h-links">Useful links</div>
      <ul aria-labelledby="foot-h-links">
        <li><a href="/about-us-aqua-pond-specialist/">About us</a></li>
        <li><a href="/our-work/">Our work</a></li>
        <li><a href="/pond-cleaning-case-studies/">Case studies</a></li>
        <li><a href="/areas-we-cover/">Areas we cover</a></li>
        <li><a href="/faqs/">FAQs</a></li>
        <li><a href="/blog/">Pond blog</a></li>
      </ul>
    </div>
    <div>
      <div class="foot-h" id="foot-h-contact">Get in touch</div>
      <ul class="contact" aria-labelledby="foot-h-contact">
        <li><svg class="icon" aria-hidden="true"><use href="#i-phone"/></svg><a href="tel:01525552150">01525 552150</a></li>
        <li><svg class="icon" aria-hidden="true"><use href="#i-wa"/></svg><a href="https://api.whatsapp.com/send?phone=443300432546" rel="noopener" target="_blank">WhatsApp 03300 432546<span class="vh"> (opens in a new tab)</span></a></li>
        <li><svg class="icon" aria-hidden="true"><use href="#i-mail"/></svg><a href="mailto:info@aquapond.co.uk">info@aquapond.co.uk</a></li>
        <li><svg class="icon" aria-hidden="true"><use href="#i-pin"/></svg>Leighton Buzzard, Bedfordshire</li>
      </ul>
      <a class="btn btn-white ap3-quote" href="/contact-us/">Get a free quote</a>
    </div>
  </div>
  <div class="foot-bottom">
    <div class="wrap">
      <span>© 2026 Aqua Pond. Froglife corporate sponsor. Public liability insured.</span>
      <span><a href="/privacy-policy/">Privacy policy</a><span aria-hidden="true"> &nbsp;|&nbsp; </span><a href="/terms-and-conditions/">Terms</a><span aria-hidden="true"> &nbsp;|&nbsp; </span><a href="/customer-complaints-policy/">Complaints policy</a><span aria-hidden="true"> &nbsp;|&nbsp; </span><a href="#cookie-settings">Cookie settings</a></span>
    </div>
  </div>
</div>
<nav class="tabbar" aria-label="Quick contact">
  <a href="/"><svg aria-hidden="true"><use href="#i-home"/></svg>Home</a>
  <a class="wa" href="https://api.whatsapp.com/send?phone=443300432546" rel="noopener" target="_blank"><svg aria-hidden="true"><use href="#i-wa"/></svg>WhatsApp<span class="vh"> (opens in a new tab)</span></a>
  <a href="tel:01525552150"><svg aria-hidden="true"><use href="#i-phone"/></svg>Call</a>
  <a class="ap3-quote" href="/contact-us/"><svg aria-hidden="true"><use href="#i-doc"/></svg>Quote</a>
</nav>
</div>
"""
css += "\n.ap3 .foot-social{font-size:.875rem}\n".replace(".875rem", f"{.875*REM_SCALE:.2f}rem")

# ---------------------------------------------------------------- JS
js_src = between(html, "<script>", "</script>", include=False)[len("<script>"):]
scrub_part = js_src[js_src.index("/* Before/after scrubber"):js_src.index("/* Menu */")]
area_part = js_src[js_src.index("/* Area checker */"):js_src.index("/* Forms (preview only) */")]
js = """/* AP3 new design. Built by wordpress/ap3/build_ap3.py. */
(function(){
  /* Menu */
  var menu=document.querySelector('.ap3 .menu-btn'),nav=document.getElementById('ap3-nav');
  if(menu&&nav){
    var closeMenu=function(){menu.setAttribute('aria-expanded','false');nav.classList.remove('open')};
    menu.addEventListener('click',function(){var open=menu.getAttribute('aria-expanded')!=='true';menu.setAttribute('aria-expanded',open);nav.classList.toggle('open',open)});
    document.addEventListener('keydown',function(e){
      if(e.key!=='Escape')return;
      var o=nav.querySelector('li.open');
      if(o){o.classList.remove('open');o.querySelector('.sub-toggle').setAttribute('aria-expanded','false');o.querySelector('.sub-toggle').focus();return}
      if(nav.classList.contains('open')){closeMenu();menu.focus()}
    });
    nav.addEventListener('click',function(e){if(e.target.closest('a'))closeMenu()});
    [].forEach.call(nav.querySelectorAll('.sub-toggle'),function(b){
      b.addEventListener('click',function(){
        var li=b.parentNode,open=!li.classList.contains('open');
        [].forEach.call(nav.querySelectorAll('li.open'),function(x){if(x!==li){x.classList.remove('open');x.querySelector('.sub-toggle').setAttribute('aria-expanded','false')}});
        li.classList.toggle('open',open);b.setAttribute('aria-expanded',open);
      });
    });
    document.addEventListener('click',function(e){if(!e.target.closest('#ap3-nav li.has-sub')){[].forEach.call(nav.querySelectorAll('li.open'),function(x){x.classList.remove('open');x.querySelector('.sub-toggle').setAttribute('aria-expanded','false')})}});
    /* Current page */
    var here=location.pathname.replace(/\\/?$/,'/');
    [].forEach.call(nav.querySelectorAll('a[href^="/"]'),function(a){
      if(a.getAttribute('href')===here){a.setAttribute('aria-current','page');var top=a.closest('.has-sub');if(top&&top.firstElementChild!==a)top.firstElementChild.setAttribute('aria-current','true')}
    });
  }
  /* Quote links go to the form on the home page */
  if(document.getElementById('quote')){[].forEach.call(document.querySelectorAll('a.ap3-quote'),function(a){a.setAttribute('href','#quote')})}

  /* Swipe rows on phones: focusable only while they scroll sideways (keyboard users can then scroll them) */
  var rows=document.querySelectorAll('.ap3 .cards,.ap3 .steps,.ap3 .towns,.ap3 .reviews');
  var syncRows=function(){[].forEach.call(rows,function(r){if(r.scrollWidth>r.clientWidth+4){r.setAttribute('tabindex','0')}else{r.removeAttribute('tabindex')}})};
  syncRows();window.addEventListener('resize',syncRows);

  /* Ticker pause */
  var tk=document.querySelector('.ap3 .ticker'),tb=tk&&tk.querySelector('.ticker-btn');
  if(tb){tb.addEventListener('click',function(){var p=!tk.classList.contains('is-paused');tk.classList.toggle('is-paused',p);tb.setAttribute('aria-pressed',p);tb.setAttribute('aria-label',p?'Play scrolling reviews':'Pause scrolling reviews')})}

  if(document.getElementById('scrub')){
  """ + scrub_part + """  }

  if(document.getElementById('area-check')){
  """ + area_part + """  }
})();
"""

# ---------------------------------------------------------------- write
if OUT.exists():
    shutil.rmtree(OUT)
(OUT / "fonts").mkdir(parents=True)
(OUT / "ap3.css").write_text(css, encoding="utf-8")
(OUT / "ap3.js").write_text(js, encoding="utf-8")
(OUT / "header.html").write_text(header, encoding="utf-8")
(OUT / "home.html").write_text(home, encoding="utf-8")
(OUT / "footer.html").write_text(footer_html, encoding="utf-8")
for f in ("inter-latin-wght-normal.woff2", "OFL-inter.txt"):
    shutil.copy(ROOT / "concepts" / "home" / "fonts" / f, OUT / "fonts" / f)
for p in sorted(OUT.rglob("*")):
    if p.is_file():
        print(f"{p.relative_to(OUT)}  {p.stat().st_size:,} bytes")
