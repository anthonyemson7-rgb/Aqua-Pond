#!/usr/bin/env python3
"""Import the live aquapond.co.uk WordPress site into this repo as static source files.

What it does
------------
* Pages (built with the Bricks page builder) are fetched as rendered HTML, the
  <main> content is cleaned up and saved to src/pages/<slug>.html.
* Blog posts come from the WordPress REST API (clean post body) plus the
  rendered page (SEO title, description, schema), saved to src/posts/<slug>.html.
* The site's own design CSS (Bricks global classes) is merged from every page
  into src/assets/css/aquapond.css. Bricks' base stylesheet is kept as
  src/assets/css/bricks-base.css so the layout matches the live site exactly.
* Every image/font under /wp-content/ that the pages use is downloaded to
  src/wp-content/... so all existing URLs keep working.

Each source file starts with a JSON front-matter block:

    <!--meta
    { "title": "...", "description": "...", ... }
    -->
    ...HTML body...

Run it again at any time to refresh content from the live site:

    pip install beautifulsoup4
    python3 tools/import_wordpress.py

Downloads are cached in .cache/ (git-ignored). Use --refresh to re-fetch.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup, Comment, NavigableString

BASE = "https://aquapond.co.uk"
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
CACHE = ROOT / ".cache"
UA = "Mozilla/5.0 (compatible; static-site-importer)"

REFRESH = False


# --------------------------------------------------------------------------- fetch
def fetch(url: str, binary: bool = False):
    CACHE.mkdir(exist_ok=True)
    key = hashlib.sha1(url.encode()).hexdigest()
    path = CACHE / key
    if path.exists() and not REFRESH:
        data = path.read_bytes()
    else:
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = r.read()
                break
            except Exception as e:  # noqa: BLE001
                if getattr(e, "code", None) == 404:
                    raise
                if attempt == 3:
                    raise
                time.sleep(2 ** attempt)
        path.write_bytes(data)
    return data if binary else data.decode("utf-8", "replace")


def sitemap_urls(name: str) -> list[str]:
    xml = fetch(f"{BASE}/{name}")
    return [u for u in re.findall(r"<loc>([^<]+)</loc>", xml)
            if not re.search(r"\.(jpe?g|png|webp|avif|gif)$", u, re.I)]


def slug_of(url: str) -> str:
    path = urllib.parse.urlparse(url).path.strip("/")
    return path or "index"


# --------------------------------------------------------------------------- assets
ASSETS: set[str] = set()
CSS_IDS: set[str] = set()  # element ids targeted by any stylesheet; these stay in the markup
ASSET_RE = re.compile(r"(?:https?:)?//aquapond\.co\.uk(/wp-content/[^\s\"'()<>,]+)")


def localise(text: str) -> str:
    """Rewrite absolute aquapond.co.uk URLs to root-relative ones and record assets."""
    def asset(m):
        p = urllib.parse.unquote(m.group(1).split("?")[0])
        ASSETS.add(p)
        return urllib.parse.quote(p)
    text = ASSET_RE.sub(asset, text)
    text = re.sub(r"https?://(?:www\.)?aquapond\.co\.uk(?=/|\"|')", "", text)
    text = text.replace("?nowprocket=1", "")
    # root-relative references (e.g. url(/wp-content/...) in CSS) are assets too
    for m in re.finditer(r"(?<=[(\"'\s,=])(/wp-content/[^\s\"'()<>,]+)", text):
        ASSETS.add(urllib.parse.unquote(m.group(1).split("?")[0]))
    return text


def download_assets():
    total = 0
    for p in sorted(ASSETS):
        dest = SRC / p.lstrip("/")
        if dest.exists() and dest.stat().st_size:
            total += dest.stat().st_size
            continue
        try:
            data = fetch(BASE + urllib.parse.quote(p), binary=True)
        except Exception as e:  # noqa: BLE001
            print(f"  ! missing asset {p}: {e}", file=sys.stderr)
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        total += len(data)
    print(f"assets: {len(ASSETS)} files, {total/1e6:.1f} MB")


# --------------------------------------------------------------------------- css
def split_css(css: str) -> list[str]:
    """Split a stylesheet into top-level blocks (rules and @-blocks)."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out, depth, start = [], 0, 0
    i = 0
    while i < len(css):
        c = css[i]
        if c in "\"'":
            j = css.find(c, i + 1)
            i = j if j > 0 else i
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                block = css[start:i + 1].strip()
                if block:
                    out.append(block)
                start = i + 1
        elif c == ";" and depth == 0:  # @import / @charset
            block = css[start:i + 1].strip()
            if block:
                out.append(block)
            start = i + 1
        i += 1
    return out


class CssCollector:
    def __init__(self):
        self.blocks: list[str] = []
        self.seen: set[str] = set()

    def add(self, css: str):
        for b in split_css(css):
            if b not in self.seen:
                self.seen.add(b)
                self.blocks.append(b)

    def text(self) -> str:
        return "\n".join(self.blocks) + "\n"


# --------------------------------------------------------------------------- html cleaning
DROP_ATTRS = {
    "data-script-id", "data-interaction-element-id", "data-loop-object-id",
    "data-loop-type", "data-loop-signature", "data-element-id", "data-eio",
    "data-type", "data-brx-loop-start", "data-brx-anchor", "data-rocket-src",
    "data-wpr-lazyrender",
}
DROP_CLASSES = {"bricks-lazy-hidden", "bricks-lazy-load-isotope"}


def clean_tree(root, keep_ids: set[str]):
    # comments and scripts (JSON-LD is collected separately)
    for c in root.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()
    for s in root.find_all("script"):
        s.decompose()
    for el in root.select("article.brx-query-trail"):
        el.decompose()
    # un-rendered shortcodes ([ap2_season] shows as literal text on the live site)
    for el in root.select(".brxe-shortcode"):
        if re.fullmatch(r"\s*\[[^\]]+\]\s*", el.get_text()):
            el.decompose()
    for t in root.find_all(string=re.compile(r"^\s*\[ap2_[a-z_]+[^\]]*\]\s*$")):
        t.extract()

    for el in root.find_all(True):
        attrs = el.attrs
        # ids: keep only those used as anchors / referenced by CSS
        i = attrs.get("id")
        if i and i.startswith(("brxe-", "menu-item-", "brx-")) and i not in keep_ids:
            del attrs["id"]
        for a in list(attrs):
            if a in DROP_ATTRS or a.startswith("data-query") or (a.startswith("data-popup") and a != "data-popup-id"):
                del attrs[a]
        if attrs.get("aria-describedby") == "brx-new-tab-link-description":
            del attrs["aria-describedby"]
        cls = attrs.get("class")
        if cls:
            cls = [c for c in cls if c not in DROP_CLASSES]
            if cls:
                attrs["class"] = cls
            else:
                del attrs["class"]
        # lazy images -> native lazy loading
        if el.name in ("img", "source", "iframe"):
            for a in ("src", "srcset", "sizes"):
                lazy = attrs.pop("data-" + a, None)
                if lazy:
                    attrs[a] = lazy
            if el.name == "img":
                if attrs.get("src", "").startswith("data:image/svg"):
                    attrs.pop("src")
                if attrs.get("loading") != "eager":
                    attrs["loading"] = "lazy"
                attrs.setdefault("decoding", "async")


def anchor_ids(html: str) -> set[str]:
    return set(re.findall(r'href="#([\w-]+)"', html)) | CSS_IDS


def scan_css_ids(html: str):
    for m in re.finditer(r"<style[^>]*>(.*?)</style>", html, re.S):
        CSS_IDS.update(re.findall(r"#((?:brxe|brx)-[\w-]+)", m.group(1)))


def replace_forms(root, soup):
    """Keep each Bricks form's own fields and wording, but strip the WordPress
    plumbing. Submission is handled by assets/js/site.js."""
    for form in root.find_all("form"):
        kind = form.get("data-ap-form") or "contact"
        form.attrs = {"class": ["brxe-form", "ap-form"], "data-ap-form": kind, "method": "post",
                      "enctype": "multipart/form-data", "novalidate": ""}
        for el in form.find_all(["input", "textarea", "select"]):
            name = el.get("name", "")
            if name.startswith("form-field-"):
                el["name"] = name[len("form-field-"):]
            if el.get("tabindex") == "-1" and el.get("autocomplete") == "off":
                el["name"] = "website"  # spam trap, hidden by the form's inline style
                el.parent["class"] = el.parent.get("class", []) + ["ap-hp"]
                el.parent["aria-hidden"] = "true"
            if el.name == "input" and el.get("value") == "":
                del el["value"]
        for el in form.select(".file-result button, .file-result svg, button[type=submit] .loading"):
            el.decompose()
        for el in form.select(".file-result"):
            el.attrs = {"class": ["file-result"]}
        status = soup.new_tag("div", attrs={"class": "ap-form-status", "role": "status", "aria-live": "polite"})
        form.append(status)


def page_meta(soup) -> dict:
    def meta(name=None, prop=None):
        el = soup.find("meta", attrs={"name": name} if name else {"property": prop})
        return el.get("content") if el else None
    title = soup.title.get_text() if soup.title else ""
    canonical = soup.find("link", rel="canonical")
    ld = [s.string for s in soup.find_all("script", type="application/ld+json") if s.string]
    return {
        "title": title.strip(),
        "description": meta("description") or "",
        "robots": meta("robots") or "",
        "canonical": localise(canonical["href"]) if canonical else None,
        "og_image": localise(meta(prop="og:image") or "") or None,
        "og_type": meta(prop="og:type") or "website",
        "body_class": "",
        "schema": [localise(x) for x in ld],
    }


def write_source(path: Path, meta: dict, body: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    meta = {k: v for k, v in meta.items() if v not in (None, "", [])}
    path.write_text("<!--meta\n" + json.dumps(meta, indent=2, ensure_ascii=False)
                    + "\n-->\n" + body.strip() + "\n", encoding="utf-8")


def extract_page_css(html: str, css: CssCollector):
    for m in re.finditer(r'<style id="bricks-frontend-inline-inline-css">(.*?)</style>', html, re.S):
        css.add(localise(m.group(1)))


def main_html(html: str, soup_main, soup) -> str:
    clean_tree(soup_main, anchor_ids(html))
    replace_forms(soup_main, soup)
    inner = "".join(str(c) for c in soup_main.contents)
    return localise(inner)


# --------------------------------------------------------------------------- importers
def import_chrome(home_html: str):
    """Header, footer and cookie popup as partials."""
    soup = BeautifulSoup(home_html, "html.parser")
    keep = anchor_ids(home_html)
    parts = {}
    for name, sel in (("header", "header#brx-header"), ("footer", "footer#brx-footer")):
        el = soup.select_one(sel)
        clean_tree(el, keep)
        # aria-current is set per page by the build
        for a in el.select("[aria-current]"):
            del a["aria-current"]
        parts[name] = localise(str(el))
    popup = soup.select_one(".brx-popup")
    if popup:
        clean_tree(popup, keep)
        popup["class"] = [c for c in popup.get("class", []) if c != "hide"] + ["hide"]
        parts["cookie"] = localise(str(popup))
    for name, html in parts.items():
        p = SRC / "_partials" / f"{name}.html"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(html + "\n", encoding="utf-8")
    print("partials:", ", ".join(parts))


def import_pages(urls: list[str], css: CssCollector):
    for url in urls:
        slug = slug_of(url)
        if slug == "blog":  # generated from posts
            continue
        html = fetch(url.rstrip("/") + "/?nowprocket=1")
        extract_page_css(html, css)
        soup = BeautifulSoup(html, "html.parser")
        meta = page_meta(soup)
        main = soup.find("main")
        # inline <style> blocks inside the content are page-specific CSS
        body = main_html(html, main, soup)
        write_source(SRC / "pages" / f"{slug}.html", meta, body)
        print("page", slug)


def wp_posts() -> list[dict]:
    posts, page = [], 1
    while True:
        try:
            data = json.loads(fetch(f"{BASE}/wp-json/wp/v2/posts?per_page=100&page={page}&_embed=1"))
        except Exception:  # noqa: BLE001
            break
        if not data:
            break
        posts += data
        if len(data) < 100:
            break
        page += 1
    return posts


def import_posts(css: CssCollector):
    cats = {c["id"]: c for c in json.loads(fetch(f"{BASE}/wp-json/wp/v2/categories?per_page=100"))}
    (SRC / "_data").mkdir(parents=True, exist_ok=True)
    (SRC / "_data" / "categories.json").write_text(json.dumps([
        {"id": c["id"], "slug": c["slug"], "name": BeautifulSoup(c["name"], "html.parser").get_text(),
         "parent": c["parent"], "description": c["description"],
         "path": localise(c["link"])} for c in cats.values()], indent=2, ensure_ascii=False) + "\n")

    for p in wp_posts():
        slug = p["slug"]
        html = fetch(p["link"].rstrip("/") + "/?nowprocket=1")
        extract_page_css(html, css)
        soup = BeautifulSoup(html, "html.parser")
        meta = page_meta(soup)
        title = BeautifulSoup(p["title"]["rendered"], "html.parser").get_text()
        fm = (p.get("_embedded", {}).get("wp:featuredmedia") or [{}])[0]
        img = None
        fig = soup.select_one(".ap2-post-figure img")
        if fig:
            img = {"src": localise(fig.get("src", "")), "alt": fig.get("alt", ""),
                   "width": fig.get("width"), "height": fig.get("height"),
                   "srcset": localise(fig.get("srcset", "")) or None,
                   "sizes": fig.get("sizes")}
        elif fm.get("source_url"):
            img = {"src": localise(fm["source_url"]), "alt": fm.get("alt_text", "")}
        thumb = None
        sizes = (fm.get("media_details") or {}).get("sizes") or {}
        for k in ("large", "medium_large", "full"):
            if k in sizes:
                thumb = {"src": localise(sizes[k]["source_url"]), "width": sizes[k]["width"],
                         "height": sizes[k]["height"]}
                break
        meta.update({
            "post_title": title,
            "date": p["date"],
            "modified": p["modified"],
            "categories": [cats[c]["slug"] for c in p["categories"] if c in cats],
            "excerpt": BeautifulSoup(p["excerpt"]["rendered"], "html.parser").get_text().strip(),
            "image": img,
            "thumb": thumb or ({"src": img["src"]} if img else None),
        })
        body_soup = BeautifulSoup(p["content"]["rendered"], "html.parser")
        clean_tree(body_soup, set())
        body = localise(str(body_soup))
        write_source(SRC / "posts" / f"{slug}.html", meta, body)
    print("posts:", len(list((SRC / "posts").glob("*.html"))))


def import_category_meta():
    """Grab SEO titles/descriptions for category archive pages."""
    out = {}
    for url in sitemap_urls("category-sitemap.xml"):
        try:
            soup = BeautifulSoup(fetch(url), "html.parser")
        except Exception:  # noqa: BLE001
            continue
        m = page_meta(soup)
        h1 = soup.select_one("main h1")
        lead = soup.select_one("main .ap2-lead")
        out[localise(url)] = {"title": m["title"], "description": m["description"],
                              "robots": m["robots"],
                              "h1": h1.decode_contents() if h1 else None,
                              "lead": lead.get_text(" ", strip=True) if lead else None}
    (SRC / "_data" / "category_meta.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")


def import_templates(css: CssCollector):
    """Blog index + post layout come from the live rendered pages."""
    html = fetch(f"{BASE}/blog/?nowprocket=1")
    extract_page_css(html, css)
    soup = BeautifulSoup(html, "html.parser")
    meta = page_meta(soup)
    main = soup.find("main")
    hero = main.select_one("section.ap2-blog-hero")
    clean_tree(hero, set())
    (SRC / "_data").mkdir(parents=True, exist_ok=True)
    (SRC / "_data" / "blog.json").write_text(json.dumps(
        {"meta": meta, "hero": localise(str(hero))}, indent=2, ensure_ascii=False) + "\n")


def import_bricks_css():
    css = fetch(f"{BASE}/wp-content/themes/bricks/assets/css/frontend-layer.min.css")
    css = re.sub(r'^@charset "UTF-8";', "", css)
    out = SRC / "assets" / "css" / "bricks-base.css"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("/* Base layout styles from the Bricks theme (GPL), kept so the design matches the "
                   "original WordPress site. */\n" + css, encoding="utf-8")


def import_fonts() -> str:
    """WP Rocket inlines @font-face rules only in its optimised output."""
    html = fetch(BASE + "/")
    faces = sorted(set(re.findall(r"@font-face\{[^}]*\}", html)))
    return localise("\n".join(faces))


def main():
    global REFRESH
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--refresh", action="store_true", help="ignore the download cache")
    REFRESH = ap.parse_args().refresh

    css = CssCollector()
    fonts = import_fonts()
    home = fetch(BASE + "/?nowprocket=1")
    pages = sitemap_urls("page-sitemap.xml") + [BASE + "/thank-you/"]
    for url in pages:  # first pass: which element ids does CSS target?
        scan_css_ids(fetch(url.rstrip("/") + "/?nowprocket=1"))
    import_chrome(home)
    import_pages(pages, css)
    import_templates(css)
    import_posts(css)
    import_category_meta()
    import_bricks_css()

    out = SRC / "assets" / "css" / "aquapond.css"
    out.write_text("/* Aqua Pond design system, imported from the WordPress site. */\n"
                   + fonts + "\n" + css.text(), encoding="utf-8")
    download_assets()


if __name__ == "__main__":
    main()
