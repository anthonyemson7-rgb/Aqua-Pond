#!/usr/bin/env python3
"""Build the Aqua Pond static site from src/ into dist/.

Pure Python 3 standard library, no dependencies:

    python3 build.py            # build into dist/
    python3 build.py --serve    # build, then serve on http://localhost:8000

Source layout
-------------
src/_data/site.json        site-wide settings (URL, analytics ID, form endpoint)
src/_partials/*.html       header, footer, cookie banner, share buttons
src/pages/<slug>.html      one file per page   -> /<slug>/
src/posts/<slug>.html      one file per post   -> /<slug>/   (same URLs as WordPress)
src/assets/                CSS and JS          -> /assets/
src/wp-content/            images and fonts    -> /wp-content/ (same URLs as WordPress)

Each page/post file starts with a <!--meta {json} --> block; see README.md.
"""
from __future__ import annotations

import html
import json
import re
import shutil
import sys
import urllib.parse
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DIST = ROOT / "dist"

SITE = json.loads((SRC / "_data" / "site.json").read_text())
URL = SITE["url"].rstrip("/")
ASSET_VERSION = datetime.now().strftime("%Y%m%d%H%M")


def esc(s) -> str:
    return html.escape(str(s or ""), quote=True)


def partial(name: str) -> str:
    return (SRC / "_partials" / f"{name}.html").read_text(encoding="utf-8")


def read_source(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"<!--meta\s*(\{.*?\})\s*-->\s*", text, re.S)
    if not m:
        return {}, text
    return json.loads(m.group(1)), text[m.end():]


def absolute(u: str | None) -> str | None:
    if not u:
        return u
    return URL + u if u.startswith("/") else u


def fix_schema(raw: str, fallback_image: str | None) -> str:
    """Schema was stored with root-relative URLs; make them absolute again and
    swap images that no longer exist (some were already 404 on WordPress)."""
    data = json.loads(raw)

    def walk(v, key=None):
        if isinstance(v, dict):
            return {k: walk(x, k) for k, x in v.items()}
        if isinstance(v, list):
            return [walk(x, key) for x in v]
        if isinstance(v, str) and v.startswith("/") and not v.startswith("//"):
            if v.startswith("/wp-content/"):
                local = SRC / urllib.parse.unquote(v.lstrip("/"))
                if not local.exists() and fallback_image:
                    v = fallback_image
            return URL + v
        return v

    return json.dumps(walk(data), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


# --------------------------------------------------------------------------- layout
def mark_current(chrome: str, path: str) -> str:
    """Add aria-current and current-menu-item to links that match this page."""
    def link(m):
        tag = m.group(0)
        if f'href="{path}"' in tag and "aria-current" not in tag:
            tag = tag.replace("<a ", '<a aria-current="page" ', 1)
        return tag
    chrome = re.sub(r"<a [^>]*>", link, chrome)
    # highlight the top-level menu item
    def li(m):
        block = m.group(0)
        if f'href="{path}"' in block.split("<ul", 1)[0]:
            block = block.replace('class="menu-item', 'class="current-menu-item menu-item', 1)
        return block
    return re.sub(r'<li class="menu-item[^"]*"[^>]*>.*?</li>', li, chrome, flags=re.S)


def layout(meta: dict, main: str, path: str, body_class: str = "") -> str:
    title = meta.get("title") or SITE["name"]
    desc = meta.get("description", "")
    canonical = absolute(meta.get("canonical") or path)
    og_image = absolute(meta.get("og_image") or SITE["default_og_image"])
    robots = meta.get("robots") or "index, follow"
    fallback_img = (meta.get("image") or {}).get("src") or SITE["default_og_image"]
    schema = "".join(
        f'<script type="application/ld+json">{fix_schema(s, fallback_img)}</script>\n'
        for s in meta.get("schema", []))
    preload = ""
    m = re.search(r'<img[^>]*fetchpriority="high"[^>]*src="([^"]+)"|<img[^>]*src="([^"]+)"[^>]*fetchpriority="high"', main)
    if m:
        preload = f'<link rel="preload" as="image" href="{esc(m.group(1) or m.group(2))}" fetchpriority="high">\n'
    cfg = {"ga": SITE.get("google_analytics_id") or "",
           "formEndpoint": SITE.get("form_endpoint") or "",
           "formSuccess": SITE.get("form_success_page") or ""}
    v = ASSET_VERSION
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{esc(robots)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:locale" content="{SITE['locale']}">
<meta property="og:type" content="{esc(meta.get('og_type', 'website'))}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:site_name" content="{esc(SITE['name'])}">
<meta property="og:image" content="{esc(og_image)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{esc(og_image)}">
<link rel="icon" href="/wp-content/uploads/2026/12/aquapond-lilypad-icon-150x150.png" sizes="32x32">
<link rel="icon" href="/wp-content/uploads/2026/12/aquapond-lilypad-icon.png" sizes="192x192">
<link rel="apple-touch-icon" href="/wp-content/uploads/2026/12/aquapond-lilypad-icon.png">
<link rel="alternate" type="application/rss+xml" title="{esc(SITE['name'])} Pond Blog" href="/feed.xml">
<link rel="preload" as="font" type="font/woff2" href="/wp-content/uploads/ap2-fonts/inter-normal-latin.woff2" crossorigin>
<link rel="preload" as="font" type="font/woff2" href="/wp-content/uploads/ap2-fonts/fraunces-normal-latin.woff2" crossorigin>
{preload}<link rel="stylesheet" href="/assets/css/bricks-base.css?v={v}">
<link rel="stylesheet" href="/assets/css/aquapond.css?v={v}">
<link rel="stylesheet" href="/assets/css/static.css?v={v}">
{schema}<script>window.AP_CONFIG={json.dumps(cfg)};</script>
<script src="/assets/js/site.js?v={v}" defer></script>
</head>
<body class="brx-body bricks-is-frontend {esc(body_class)}">
<a class="skip-link" href="#brx-content">Skip to main content</a>
<a class="skip-link" href="#brx-footer">Skip to footer</a>
{mark_current(partial('header'), path)}
<main id="brx-content">{main}</main>
{mark_current(partial('footer'), path)}
{partial('cookie')}
</body>
</html>
"""


def write(path: str, doc: str):
    out = DIST / path.strip("/") / "index.html" if path != "/404.html" else DIST / "404.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")


# --------------------------------------------------------------------------- blog pieces
def card(post: dict, eager: bool = False) -> str:
    t = post.get("thumb") or {}
    size = f' width="{t["width"]}" height="{t["height"]}"' if t.get("width") else ""
    img = (f'<img{size} src="{esc(t["src"])}" class="brxe-image ap2-blog-img css-filter size-large" '
           f'alt="{esc((post.get("image") or {}).get("alt", ""))}" decoding="async"'
           f'{"" if eager else " loading=\"lazy\""}>') if t.get("src") else ""
    url = post["path"]
    return (f'<article class="brxe-div ap2-blog-card"><a href="{url}" class="brxe-div ap2-blog-thumb">{img}</a>'
            f'<h3 class="brxe-heading ap2-blog-title"><a href="{url}">{esc(post["post_title"])}</a></h3>'
            f'<a class="brxe-text-link ap2-arrow" href="{url}">Read guide →</a></article>')


def pagination(base: str, page: int, pages: int) -> str:
    if pages <= 1:
        return ""
    def href(n):
        return base if n == 1 else f"{base}page/{n}/"
    items = []
    if page > 1:
        items.append(f'<li><a class="prev page-numbers" aria-label="Previous page" href="{href(page-1)}">&larr;</a></li>')
    shown = sorted({1, pages, page - 1, page, page + 1} & set(range(1, pages + 1)))
    last = 0
    for n in shown:
        if n - last > 1:
            items.append('<li><span class="page-numbers dots">&hellip;</span></li>')
        if n == page:
            items.append(f'<li><span aria-current="page" class="page-numbers current">{n}</span></li>')
        else:
            items.append(f'<li><a class="page-numbers" href="{href(n)}">{n}</a></li>')
        last = n
    if page < pages:
        items.append(f'<li><a class="next page-numbers" aria-label="Next page" href="{href(page+1)}">&rarr;</a></li>')
    return ('<div class="brxe-pagination ap2-pagination"><div class="bricks-pagination" role="navigation" '
            f'aria-label="Pagination"><ul class="page-numbers">{"".join(items)}</ul></div></div>')


def listing(posts, base: str, hero: str, meta: dict):
    per = SITE["posts_per_page"]
    pages = max(1, -(-len(posts) // per))
    for n in range(1, pages + 1):
        chunk = posts[(n - 1) * per:n * per]
        grid = "".join(card(p, eager=(i < 2 and n == 1)) for i, p in enumerate(chunk))
        main = (hero + '<section class="brxe-section ap2 ap2-blog-list ap2-tint"><div class="brxe-div ap2-wrap">'
                f'<div class="brxe-div ap2-blog-grid">{grid}</div>{pagination(base, n, pages)}</div></section>')
        path = base if n == 1 else f"{base}page/{n}/"
        m = dict(meta)
        m["canonical"] = path
        if n > 1:
            m["title"] = f"{meta['title']} - Page {n}"
        write(path, layout(m, main, path, "blog archive"))
    return pages


def post_main(meta: dict, body: str, related: list[dict], cats: dict) -> str:
    crumbs = ", ".join(f'<a href="{cats[c]["path"]}">{esc(cats[c]["name"])}</a>'
                       for c in meta.get("categories", []) if c in cats and c != "pond-blog")
    crumbs = '<a href="/blog/">Pond Blog</a>' + (f' <span aria-hidden="true">/</span> {crumbs}' if crumbs else "")
    img = meta.get("image") or {}
    figure = ""
    if img.get("src"):
        attrs = "".join(f' {k}="{esc(img[k])}"' for k in ("width", "height") if img.get(k))
        if img.get("srcset"):
            attrs += f' srcset="{esc(img["srcset"])}" sizes="{esc(img.get("sizes") or "100vw")}"'
        figure = (f'<div class="brxe-div ap2-post-figure"><img{attrs} src="{esc(img["src"])}" '
                  f'class="brxe-image ap2-post-img css-filter size-full" alt="{esc(img.get("alt"))}" '
                  'loading="eager" fetchpriority="high" decoding="async"></div>')
    q = urllib.parse.quote
    share = partial("share").format(url=q(URL + meta["path"], safe=""), title=q(meta["post_title"], safe=""),
                                    image=q(absolute(img.get("src") or SITE["default_og_image"]), safe=""))
    rel = "".join(card(p) for p in related)
    return f"""<section class="brxe-section ap2 ap2-post-hero"><div class="brxe-div ap2-wrap"><div class="brxe-div ap2-post-head"><p class="brxe-text-basic ap2-kicker ap2-crumbs">{crumbs}</p><h1 class="brxe-heading ap2-post-title">{esc(meta['post_title'])}</h1><p class="brxe-text-basic ap2-post-meta">Practical pond advice from Anthony and the Aqua Pond team · Beds, Herts &amp; Bucks</p></div>{figure}</div></section><section class="brxe-section ap2 ap2-post-body"><div class="brxe-div ap2-wrap"><div class="brxe-div ap2-post-grid"><article class="brxe-div ap2-post-main"><div class="brxe-post-content ap2-prose">{body}</div><div class="brxe-div ap2-post-foot"><a class="brxe-text-link ap2-arrow" href="/blog/">← Back to the Pond Blog</a>{share}</div></article><aside class="brxe-div ap2-post-aside"><div class="brxe-div ap2-aside-card"><p class="brxe-text-basic ap2-card-label">Free quote · Beds, Herts &amp; Bucks</p><h3 class="brxe-heading ap2-aside-title">Rather we sorted your pond for you?</h3><p class="brxe-text-basic ap2-aside-text">We clean, maintain and repair garden and koi ponds. Full cleans from £250, rated 4.9 on Google.</p><a class="brxe-text-link ap2-btn" href="/contact-us/">Get a free quote</a><a class="brxe-text-link ap2-btn ap2-btn--ghost" href="tel:01525552150">Call 01525 552150</a></div></aside></div></div></section><section class="brxe-section ap2 ap2-related ap2-tint"><div class="brxe-div ap2-wrap"><div class="brxe-div ap2-head ap2-head--split"><div class="brxe-div ap2-head-l"><p class="brxe-text-basic ap2-kicker">Keep reading</p><h2 class="brxe-heading ap2-h2">More pond guides.</h2></div><a class="brxe-text-link ap2-arrow" href="/blog/">All guides →</a></div><div class="brxe-div ap2-blog-grid">{rel}</div></div></section>"""


# --------------------------------------------------------------------------- feeds
def sitemap(entries: list[tuple[str, str | None]]):
    rows = "".join(f"<url><loc>{esc(URL + p)}</loc>{f'<lastmod>{m}</lastmod>' if m else ''}</url>\n"
                   for p, m in entries)
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{rows}</urlset>\n", encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {URL}/sitemap.xml\n")


def rss(posts: list[dict]):
    items = []
    for p in posts[:30]:
        d = datetime.fromisoformat(p["date"]).strftime("%a, %d %b %Y %H:%M:%S +0000")
        items.append(f"<item><title>{esc(p['post_title'])}</title><link>{URL}{p['path']}</link>"
                     f"<guid>{URL}{p['path']}</guid><pubDate>{d}</pubDate>"
                     f"<description>{esc(p.get('excerpt', ''))}</description></item>")
    (DIST / "feed.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
        f"<title>{esc(SITE['name'])} Pond Blog</title><link>{URL}/blog/</link>"
        f"<description>Pond care guides from Aqua Pond</description>{''.join(items)}</channel></rss>\n",
        encoding="utf-8")


# --------------------------------------------------------------------------- main
def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    shutil.copytree(SRC / "assets", DIST / "assets")
    shutil.copytree(SRC / "wp-content", DIST / "wp-content")
    for extra in ("_redirects", "_headers"):
        if (SRC / extra).exists():
            shutil.copy(SRC / extra, DIST / extra)

    entries: list[tuple[str, str | None]] = []
    noindex = lambda m: "noindex" in (m.get("robots") or "")

    # pages
    for f in sorted((SRC / "pages").glob("*.html")):
        meta, body = read_source(f)
        slug = f.stem
        path = "/" if slug == "index" else f"/{slug}/"
        write(path, layout(meta, body, path, "home" if slug == "index" else f"page {slug}"))
        if not noindex(meta) and slug != "thank-you":
            entries.append((path, None))

    # posts
    cats = {c["slug"]: c for c in json.loads((SRC / "_data" / "categories.json").read_text())}
    posts = []
    for f in (SRC / "posts").glob("*.html"):
        meta, body = read_source(f)
        meta["path"] = f"/{f.stem}/"
        meta["_body"] = body
        posts.append(meta)
    posts.sort(key=lambda p: p["date"], reverse=True)
    for i, p in enumerate(posts):
        related = [q for q in posts if q is not p][:3]
        body = p.pop("_body")
        write(p["path"], layout(p, post_main(p, body, related, cats), p["path"], "single single-post"))
        entries.append((p["path"], p["modified"][:10]))

    # blog index + categories
    blog = json.loads((SRC / "_data" / "blog.json").read_text())
    listing(posts, "/blog/", blog["hero"], blog["meta"])
    entries.append(("/blog/", posts[0]["modified"][:10] if posts else None))
    cmeta = json.loads((SRC / "_data" / "category_meta.json").read_text())
    for slug, c in cats.items():
        path = c["path"]
        in_cat = [p for p in posts if slug in p.get("categories", [])] if slug != "pond-blog" else posts
        if not in_cat:
            continue
        cm = cmeta.get(path, {})
        hero = blog["hero"]
        h1 = cm.get("h1") or esc(c["name"])
        hero = re.sub(r'(<h1[^>]*>).*?(</h1>)', lambda m: m.group(1) + h1 + m.group(2), hero, count=1, flags=re.S)
        hero = hero.replace(f'href="{path}" class="', f'href="{path}" aria-current="page" class="')
        meta = {"title": cm.get("title") or f"{c['name']}: Guides from Aqua Pond",
                "description": cm.get("description") or "", "robots": cm.get("robots") or ""}
        listing(in_cat, path, hero, meta)
        if not noindex(meta):
            entries.append((path, None))

    # 404
    main = ('<section class="brxe-section ap2 ap2-hero"><div class="brxe-div ap2-wrap"><div class="brxe-div ap2-work-intro">'
            '<p class="brxe-text-basic ap2-kicker">Page not found</p><h1 class="brxe-heading ap2-h1">'
            'This page has <em>sunk without trace.</em></h1><p class="brxe-text-basic ap2-lead">The page you were looking for '
            'has moved or no longer exists. Try the home page, our pond blog, or get in touch.</p>'
            '<div class="brxe-div ap2-btns"><a class="brxe-text-link ap2-btn" href="/">Back to the home page</a>'
            '<a class="brxe-text-link ap2-btn ap2-btn--ghost" href="/blog/">Browse the Pond Blog</a></div></div></div></section>')
    write("/404.html", layout({"title": "Page not found | Aqua Pond", "robots": "noindex, follow"}, main, "/404.html"))

    sitemap(entries)
    rss(posts)
    n = sum(1 for _ in DIST.rglob("index.html"))
    print(f"built {n} pages ({len(posts)} posts) into {DIST.relative_to(ROOT)}/")


def serve(port: int = 8000):
    import functools
    import http.server

    class Handler(http.server.SimpleHTTPRequestHandler):
        def send_error(self, code, message=None, explain=None):
            if code == 404 and (DIST / "404.html").exists():
                self.send_response(404)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write((DIST / "404.html").read_bytes())
                return
            super().send_error(code, message, explain)

    handler = functools.partial(Handler, directory=str(DIST))
    print(f"serving http://localhost:{port}/")
    http.server.ThreadingHTTPServer(("", port), handler).serve_forever()


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        serve()
