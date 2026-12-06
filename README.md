# Bipul Roy — portfolio

A one-page academic portfolio in the style of HTML5 UP's **Dimension** template: a dark landing screen with
a circular logo, a bordered title block and a connected navigation bar; each section opens as a translucent
panel over the background.

Plain HTML, CSS and JavaScript. No build step, no jQuery.

## Before you publish

1. **Email address.** Already set to `bipulroyedu@gmail.com` in `index.html` (Intro icon, Contact form `data-mailto`, Contact icon).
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
| `images/bg.gif` + `images/bg-mesh.webp` | Background: an animated river GIF under a transparent flexible-mesh (MIKE 21 FM-style) line layer. `bg.jpg` is the link-preview image. |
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

## Mott Haven 3D planting planner

The portfolio hosts the Mott Haven planner built with MapLibre GL JS 5.12.0. Its reference page identifies the renderer, geospatial software, scientific models, map data providers and original licenses. [Interactive planner](https://bipul-roy-ai.github.io/urban-forestry/) · [Software, data and research references](https://bipul-roy-ai.github.io/urban-forestry/credits.html) · [Research repository](https://github.com/Bipul-roy-AI/Urban-Forestry-GEOAI)

## Credits

- Design: [Dimension](https://html5up.net/dimension) by HTML5 UP, licensed under
  [CC BY 3.0](https://html5up.net/license). The footer credit is required by that licence.
- Source Sans Pro by Adobe. [Original font release](https://github.com/adobe-fonts/source-sans/tree/ce77773581f4d454f0fa985c073bb25c721bfcf5) · [SIL Open Font License 1.1](assets/fonts/LICENSE-source-sans-pro.txt).
- Icons: Font Awesome Free 5 (CC BY 4.0).
