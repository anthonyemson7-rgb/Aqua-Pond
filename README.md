# Aqua Pond website (static)

A static, hand-editable version of [aquapond.co.uk](https://aquapond.co.uk), imported from the
WordPress site. It keeps the same design, content and URLs: every page, all 199 blog posts,
the blog and category archives, and the same image paths under `/wp-content/uploads/`.

No WordPress, no database, no plugins. It builds with plain Python 3 (no packages needed).

## Quick start

```bash
python3 build.py --serve
```

Open http://localhost:8000. The finished site is written to `dist/`.

## Where things live

| Path | What it is |
| --- | --- |
| `src/pages/<slug>.html` | Main pages (home is `index.html`). Each is served at `/<slug>/`. |
| `src/posts/<slug>.html` | Blog posts, also served at `/<slug>/` (same URLs as WordPress). |
| `src/_partials/` | Header, footer, cookie banner and share buttons, shared by every page. |
| `src/_data/site.json` | Site settings: domain, Google Analytics ID, quote-form endpoint, posts per page. |
| `src/_data/categories.json` | Blog categories (`/category/pond-blog/<slug>/`). |
| `src/assets/css/aquapond.css` | The Aqua Pond design system (imported from the site). |
| `src/assets/css/bricks-base.css` | Base layout styles from the Bricks theme the design was built on. |
| `src/assets/css/static.css` | Small additions for the static version. |
| `src/assets/js/site.js` | Menu, cookie consent and Google Analytics, quote forms. |
| `src/wp-content/` | Images and fonts, at the same paths as on WordPress. |
| `src/_redirects`, `src/_headers` | Redirects for old WordPress URLs and caching headers (Cloudflare Pages / Netlify). |
| `build.py` | Builds `dist/`, plus `sitemap.xml`, `robots.txt`, `feed.xml` and `404.html`. |
| `tools/import_wordpress.py` | Re-imports content from the live WordPress site (needs `beautifulsoup4`). |

### Editing a page or post

Each file starts with a settings block, then the HTML:

```html
<!--meta
{
  "title": "Pond Cleaning Services | Aqua Pond",
  "description": "Shown in Google results.",
  "canonical": "/pond-cleaning-services/"
}
-->
<section class="brxe-section ap2 ap2-hero">...</section>
```

To add a blog post, copy any file in `src/posts/`, change the slug (file name), `post_title`,
`date`, `categories`, `image` and the body. The blog index, category pages, related posts,
sitemap and feed update on the next build.

## Quote form

The forms post to whatever URL is in `form_endpoint` in `src/_data/site.json`. Use any form
service that accepts `multipart/form-data` with file uploads, for example Formspree, Basin or
a Cloudflare Pages Function. Submissions redirect to `/thank-you/`. Until an endpoint is set,
the form shows a message asking people to call, WhatsApp or email instead.

## Deploying

Any static host works. For **Cloudflare Pages**:

- Build command: `python3 build.py`
- Build output directory: `dist`

`_redirects` and `_headers` are picked up automatically. Netlify works with the same settings.
Point the domain at the new host only when you're happy with it: the WordPress site keeps
running until then.

## Refreshing from WordPress

While WordPress is still live, you can pull its latest content again:

```bash
pip install beautifulsoup4
python3 tools/import_wordpress.py
python3 build.py
```

This overwrites `src/pages`, `src/posts`, `src/_partials` and the imported CSS, so don't
re-import once you've started editing those files here.
