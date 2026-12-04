# Design concepts

Work-in-progress designs, kept outside `src/` so `build.py` never publishes them.

## Home page concept (`home/`)

A new home page for Aqua Pond. The logo stays; the colours, type and layout are new. The content
comes from the current home page.

To view it, serve the repository root so the photo paths resolve:

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000/concepts/home/.

- **The main idea:** the hero is a before-and-after of the round brick pond, photographed at 08:31 and
  13:09 on the same morning. Dragging across the photo moves a clock between the two times.
- **Colour:** Pond `#1C2E26`, Lily `#3E6A4C` (logo green), Clearwater `#EDF1EA`, Paving `#D9D6C8`,
  Ochre `#B98A2E` (from the emblem ring, used only for stars and the slider handle).
- **Type:** Young Serif for headings and the clock, Hanken Grotesk for text. Both are SIL Open Font
  Licence fonts, self-hosted in `home/fonts/`.
- **Prices:** shown as a price list with dotted leaders rather than cards.
- **Not wired up yet:** the quote form only shows a preview message, and the page has its own header
  and footer instead of the site's partials.
