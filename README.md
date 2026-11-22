# Bipul Roy — portfolio

A one-page academic portfolio in the style of HTML5 UP's **Dimension** template: a dark landing screen with
a circular logo, a bordered title block and a connected navigation bar; each section opens as a translucent
panel over the background.

Plain HTML, CSS and JavaScript. No build step, no jQuery.

## Before you publish

1. **Email address.** Replace every `your-email@example.com` in `index.html` with your real address
   (Intro icon, Contact form `data-mailto`, Contact icon).
2. **Contact form (optional).** Without a form service, "Send message" opens the visitor's email app with
   the message filled in. To receive messages directly, create a free form at <https://formspree.io>
   and paste its URL into `data-endpoint` on the `<form id="contact-form">` tag. The "Message sent" dialog
   only appears when the service confirms delivery.

## Files

| Path | What it is |
| :--- | :--- |
| `index.html` | All content. Each section is an `<article id="...">`; the nav links point at those ids. The five research studies are articles too (`#study-...`), opened from the Research panel. |
| `assets/css/main.css` | Styles. Colour, spacing and timing tokens are at the top under `:root`. |
| `assets/js/main.js` | Panel open/close/switch, hash URLs, Escape and click-outside, contact form. |
| `assets/fonts/` | Source Sans Pro 300/600, self-hosted. |
| `images/bg.webp` | Background: a generated flexible-mesh (MIKE 21 FM-style) model domain of a delta. `bg.jpg` is the same image for link previews. Regenerate with `python tools/make_bg_mesh.py images` (needs numpy, scipy, matplotlib, Pillow), then re-save as WebP. |
| `images/overlay.png` | Fine dot texture laid over the background and panel images. |
| `images/experience/` | SPEKTER gallery (full size + `-thumb`), flood video and its poster. |
| `images/research/<study>/` | Figures for each research study. |
| `images/projects/<tool>/` | Project screenshots. |
| `images/software/` | Tool logos for the Software panel. |

## Adding an image to a gallery or study

Wrap the image in a link to the full-size file with `class="zoom"`; links sharing the same `data-gallery` value
page through together in the viewer, and `data-caption` is shown under the image:

```html
<a href="images/research/cht/new-figure.webp" class="zoom" data-gallery="study-cht" data-caption="What it shows.">
  <img src="images/research/cht/new-figure.webp" alt="Short description" loading="lazy">
</a>
```

## Adding or renaming a section

1. Copy an `<article>` block in `index.html` and give it a new `id`, e.g. `id="awards"`.
2. Add `<li><a href="#awards">Awards</a></li>` to the `<nav>` list.
3. Seven items fit the desktop bar; on tablets they form a 4 + 3 grid (the last item spans two cells). With a
   different count, adjust the `nth-child` rules under "Tablet" in `main.css`.

## Run locally

```bash
python -m http.server 8000
```

Open <http://localhost:8000>.

## Publish on GitHub Pages

The included workflow (`.github/workflows/deploy.yml`) publishes the repository root on every push to
`main`. In the repository settings, Pages → Source must be **GitHub Actions**.

## Credits

- Design: [Dimension](https://html5up.net/dimension) by HTML5 UP, licensed under
  [CC BY 3.0](https://html5up.net/license). The footer credit is required by that licence.
- Font: Source Sans Pro by Adobe, SIL Open Font License 1.1.
- Icons: Font Awesome Free 5 (CC BY 4.0).
