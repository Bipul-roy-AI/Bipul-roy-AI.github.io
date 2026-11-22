# Build prompt: Bipul Roy academic portfolio in the HTML5 UP "Dimension" style

Use this prompt with any coding assistant to rebuild or extend the site. Every value below was read from the
source of the reference site (https://iamkhaled-khan.github.io/, repo `iamkhaled-khan/iamkhaled-khan.github.io`),
which is the HTML5 UP **Dimension** template plus a few custom rules. Where the earlier draft prompt differed
from the source, the source wins; those corrections are listed in section 14.

---

## 1. Goal

Build a one-page academic portfolio for **Bipul Roy** that reproduces Dimension's look and interaction exactly,
with Bipul's own content and imagery. Do **not** reuse the reference site's photos or personal content.

- Landing screen: circular logo → bordered title block → connected nav bar, joined by thin vertical lines.
- Each nav item opens a translucent **panel** ("article") over a blurred background; only one is visible.
- Panels open, switch and close with 325 ms transitions; URL hash tracks the open panel.
- Monochrome: charcoal, white and transparency. No accent colour.

**Stack:** plain HTML + CSS + vanilla JavaScript (no jQuery, no build step), deployable as-is to GitHub Pages.
If you must use React/Vite instead, keep the same DOM structure, class names and timings.

**Licence:** Dimension is CC BY 3.0. Keep the footer credit "Design: HTML5 UP" linking to https://html5up.net.

---

## 2. Design tokens

| Token | Value | Used for |
|---|---|---|
| `--bg` | `#1b1f22` | page background, primary-button text |
| `--bg-alt` | `#000000` | background overlay colour during preload |
| `--bg-overlay` | `rgba(19,21,25,0.5)` | darkening layer over the background photo and panel images |
| `--panel` | `rgba(27,31,34,0.85)` (= `--bg` at 85 %) | panel background |
| `--fg` | `#ffffff` | all text, headings, `strong` |
| `--fg-light` | `rgba(255,255,255,0.5)` | dotted link underline |
| `--border` | `#ffffff` | every 1 px line |
| `--border-bg` | `rgba(255,255,255,0.075)` | hover fill |
| `--border-bg-alt` | `rgba(255,255,255,0.175)` | active/pressed fill |
| radius | `4px` | nav, panels, inputs, buttons, images |
| border width | `1px` | everything |
| element height | `2.75rem` | buttons, inputs, nav cells |
| element margin | `2rem` | paragraph / list / form bottom margin |
| letter-spacing | `0.2rem` | labels, nav, buttons, h3, subtitle |
| heading letter-spacing | `0.5rem` | h1, h2 |
| durations | hover `0.2s`; article `0.325s`; intro `0.75s`; bg `2.5s` | |

Dialog (custom, not in template): backdrop `rgba(0,0,0,0.65)` + `backdrop-filter: blur(4px)`;
card `rgba(27,31,34,0.95)`, border `1px rgba(255,255,255,0.18)`, radius `12px`.

---

## 3. Typography

- Family: **Source Sans Pro**, weights **300** (body) and **600** (bold), normal + italic. Self-host the
  woff2 files (`@fontsource/source-sans-pro`, OFL) rather than calling Google Fonts.
- **Root size drives everything (rem):** `html { font-size: 16pt }`; ≤1680px `12pt`; ≤736px `11pt`; ≤360px `10pt`.
- Body / inputs: 1rem, weight 300, line-height 1.65, white.
- `p`: margin `0 0 2rem`. `strong`: 600, white. `em`: italic.
- Links: `color: inherit; text-decoration: none; border-bottom: 1px dotted rgba(255,255,255,.5)`;
  hover → border transparent; transitions on color, background-color, border-bottom-color 0.2s.
- Headings: weight 600, uppercase, letter-spacing 0.2rem, line-height 1.5, margin `0 0 1rem`.
  - h1 2.25rem, line-height 1.3, letter-spacing 0.5rem (≤736px: 1.75rem, lh 1.4)
  - h2 1.5rem, line-height 1.4, letter-spacing 0.5rem (≤736px: 1.25em, lh 1.5)
  - h3 1rem; h4 0.8rem; h5 0.7rem; h6 0.6rem
  - `h2.major`: `width: max-content; border-bottom: 1px solid #fff; padding-bottom: 0.5rem; margin-bottom: 2rem`
    (the underline is only as wide as the word).
- Header subtitle `p`: 0.8rem, uppercase, letter-spacing 0.2rem, line-height 2 (≤736px: 1.875). `<br>` hidden ≤980px.
- Lists: `ul { list-style: disc; padding-left: 1em; margin: 0 0 2rem }`, `li { padding-left: 0.5em }`.
  (This build adds `li + li { margin-top: 0.75rem }` for readability.)

---

## 4. Page structure

```html
<body class="is-preload">
  <div id="wrapper">
    <header id="header">
      <div class="logo">…icon…</div>
      <div class="content"><div class="inner"><h1>…</h1><p>…<br>…</p></div></div>
      <nav><ul><li><a href="#intro">Intro</a></li> … six items … </ul></nav>
    </header>
    <main id="main">
      <article id="intro"><h2 class="major">Intro</h2> … </article>
      … one <article> per nav item …
    </main>
    <footer id="footer"><p class="copyright">© Bipul Roy. Design: <a href="https://html5up.net">HTML5 UP</a>.</p></footer>
  </div>
  <div id="successPopup" class="popup-overlay">…</div>   <!-- outside #main: a transformed ancestor would trap position:fixed -->
  <div id="bg"></div>
</body>
```

`#wrapper`: flex column, `align-items: center; justify-content: space-between; min-height: 100vh; z-index: 3`,
an empty `::before` spacer so the header centres vertically; padding `4rem 2rem` (≤1680 `3rem 2rem`,
≤736 `2rem 1rem`, ≤480 `1rem`).

---

## 5. Background (`#bg`)

- `position: fixed; inset: 0 (100vw × 100vh); z-index: 1; transform: scale(1); backface-visibility: hidden`.
- `::after` (z 1) = the photo: `background: url(images/bg.jpg) center / cover no-repeat; transform: scale(1.125)`,
  transition transform + filter 0.325s ease-in-out.
- `::before` (z 2) = overlay: `linear-gradient(to top, rgba(19,21,25,.5), rgba(19,21,25,.5)), url(images/overlay.png)`,
  sizes `auto, 256px 256px`, repeat `no-repeat, repeat`; `transition: background-color 2.5s ease-in-out 0.75s`.
- `body.is-preload #bg::before { background-color: #000 }` → page fades up from black after load.
- `body.is-article-visible #bg::after { transform: scale(1.0825); filter: blur(0.2rem) }` → subtle zoom-out + blur
  when a panel opens.
- **Image for this build:** an original generated **flexible-mesh model domain of a delta**, drawn from the owner's
  work in MIKE 21 FM flood modelling in Bangladesh: two trunk rivers join and split into distributaries that widen
  into estuaries at a coastline; tidal creek networks on the western coast; stepped flood-depth bands (5 classes,
  like a flood-map legend) around the main rivers; offshore bathymetry darkening; and an unstructured triangular
  mesh (~20,000 nodes, ~39,000 elements) refined to ~6 px along every channel bank and coarsening to ~80–100 px
  inland and offshore. Near-monochrome: charcoal land, grey-blue water, white mesh lines at 30–40 % alpha.
  2560 × 1600 WebP (~680 KB; JPEG copy for social previews). Generator: `tools/make_bg_mesh.py`.
  `overlay.png`: 256 × 256 transparent tile with a black dot every 3 px at ~10 % alpha.

---

## 6. Header (landing screen)

- `#header`: flex column, centred, `text-align: center`, `max-width: 100%`,
  `background-image: radial-gradient(rgba(0,0,0,.25) 25%, rgba(0,0,0,0) 55%)` (dark halo behind the text),
  transition transform / filter / opacity 0.325s ease-in-out.
- **Connector lines:** every direct child except the first has `margin-top: 3.5rem` and a `::before`
  1 px × `calc(3.5rem + 1px)` white line at `top: calc(-3.5rem - 1px); left: calc(50% - 1px)`.
  ≤736px: 2rem instead of 3.5rem.
- **Logo:** 5.5rem circle (≤736px 4.75rem), 1 px white border, transparent; icon centred.
  This build uses an outline SVG (two contour lines over a braided channel), stroke 1.4, ~2.4rem.
- **Title block `.content`:** border-top + border-bottom 1 px white, no side borders, `max-width: 100%`.
  `.inner`: padding `3rem 2rem` (≤736 `2.5rem 1rem`, ≤480 `2.5rem 0`), `max-height: 40rem; overflow: hidden`,
  transition `max-height 0.75s ease, padding 0.75s ease, opacity 0.325s ease-in-out`, **delay 0.25s**.
- **Nav (desktop, >980px):** one row; `ul` has 1 px white border, radius 4px, no gaps; each `li` after the first has
  `border-left: 1px solid #fff`. Each `a`: `display: block; min-width: 7.5rem; height: 2.75rem; line-height: 2.75rem;
  padding: 0 1.25rem 0 1.45rem` (extra left padding offsets the trailing letter-spacing), 0.8rem, uppercase,
  letter-spacing 0.2rem, no underline. Hover `rgba(255,255,255,.075)`, active `rgba(255,255,255,.175)`, 0.2s.
- **Nav ≤1080px (tablet):** the reference uses a 3 × 2 grid for six items at ≤980px. With **seven items** this build
  uses `grid-template-columns: repeat(4, 1fr)` at ≤1080px: no left border on `nth-child(4n+1)`, `border-top` on
  `nth-child(n+5)`, and the last item spans two columns (`li:last-child:nth-child(4n+3) { grid-column: span 2 }`) so
  both rows are full. Links become flex-centred, `min-height: 2.75rem`, `padding: 0.6rem 0.75rem`, letter-spacing
  0.1rem, wrapping allowed. Above 1080px all seven sit in one row (≈ 897px wide at a 16px root).
- **Nav ≤480px (phone):** single column, `min-width: 10rem`; `border-top` between items, no left borders;
  links `height: 3rem; line-height: 3rem; padding: 0 1rem`.
- `#header` gets `padding: 1.5rem 0` at ≤480px.

---

## 7. Footer

`margin-top: 2rem; width: 100%; text-align: center`. `.copyright`: 0.6rem, uppercase, letter-spacing 0.2rem,
opacity 0.75, margin 0. Same transitions and hide state as the header.

---

## 8. Panels (`#main article`)

- `#main`: flex column centred, `flex-grow: 1`, `z-index: 3`; hidden until a panel opens.
- `article`: `width: 40rem; max-width: 100%; background: rgba(27,31,34,.85); border-radius: 4px;
  opacity: 0; transform: translateY(0.25rem)`; transition opacity + transform 0.325s ease-in-out.
  `.active` → `opacity: 1; transform: translateY(0)`.
- Padding: desktop `4.5rem 2.5rem 1.5rem`; ≤736px `3.5rem 2rem 0.5rem`; ≤480px `3rem 1.5rem 0.5rem`.
- Panel content scrolls with the page (not an inner scroll box); the background stays fixed.
- **Close button** (injected by JS into each article): absolute top-right, 4rem × 4rem hit area, transparent.
  `::before` is a 2.5rem circle at `top/left: 0.75rem` holding an inline SVG X (two 1 px white lines, 20 px).
  Hover fill `.075`, active `.175`. ≤736px: circle 2.25rem at 0.875rem, X 14 px.
- **Images:** `.image.main` full width, margin `2.5rem 0` (≤736 `2rem 0`, ≤480 `1.5rem 0`), radius 4px; a `::before`
  overlay of `overlay.png` + `rgba(19,21,25,.5)` at opacity 0.5 dims them slightly.
  `.image-pair`: 2-column grid, gap 1rem, images `aspect-ratio: 4/3; object-fit: cover`; one column ≤480px.
  Always set `img { height: auto }` when width/height attributes are present.
- **Icons row (`ul.icons`):** inline list, 0.75em gap; each link a 2.25rem circle drawn with
  `box-shadow: inset 0 0 0 1px #fff`, centred white glyph (Font Awesome Free SVG paths inline), hover/active fills.

---

## 9. Forms and buttons

- Fields wrap with a 1.5rem gutter (`.fields` has negative margins); `.field.half` = 50 % (100 % at ≤480px).
- Labels: block, 0.8rem, weight 300, uppercase, letter-spacing 0.2rem, margin-bottom 1rem.
- Inputs: transparent, 1 px white border, radius 4px, height 2.75rem, padding `0 1rem`; textarea `0.75rem 1rem`, 4 rows.
  Focus: background `.075`, border white, `box-shadow: 0 0 0 1px #fff`. Transitions 0.2s.
- Buttons: transparent, `box-shadow: inset 0 0 0 1px #fff`, radius 4px, height 2.75rem, 0.8rem, weight 300,
  uppercase, letter-spacing 0.2rem, padding `0 1.25rem 0 1.35rem`. `.primary`: white fill, `#1b1f22` text, weight 600.
  Actions row: Send message (primary) + Reset; stacked full-width at ≤480px.

---

## 10. Interaction model (exact timeline)

`delay = 325 ms`. A `locked` flag blocks overlapping transitions.

**Page load:** `body.is-preload` disables every transition and animation. In this state the header is blurred
(0.125rem), its children are transparent, the title `.inner` is collapsed (`max-height: 0`, no vertical padding,
opacity 0), the footer is transparent and the background overlay is black. 100 ms after `window.load`, remove
`is-preload`: everything fades in, the title block expands (0.75 s after a 0.25 s delay) and the black overlay
fades to the normal tint (2.5 s after a 0.75 s delay).

**Open (landing → panel):** lock → add `body.is-article-visible` (header and footer go to `scale(.95)`,
`blur(.1rem)`, opacity 0; background zooms to 1.0825 and blurs) → after 325 ms hide header + footer
(`display: none`), show `#main` and the article → after 25 ms add `.active` (fade + rise 0.25rem), scroll to top,
move focus to the panel heading → after 325 ms unlock.

**Switch (panel → panel):** lock → remove `.active` from current → after 325 ms hide it, show the new one →
after 25 ms add `.active`, scroll to top, focus → after 325 ms unlock.

**Close:** lock → remove `.active` → after 325 ms hide article and `#main`, show header + footer →
after 25 ms remove `body.is-article-visible` (header fades back in), scroll top, return focus to the nav link →
after 325 ms unlock.

**If locked** when a request arrives, or on first load with a hash: do the steps instantly (no delays) with a
temporary `body.is-switching` class.

**Triggers:** nav and in-text links are plain `href="#id"` → `hashchange` opens/switches. Empty hash closes.
Close button sets `location.hash = ''`. Clicking the page outside the panel or pressing **Escape** closes
(pushes a clean URL to history). Clicks inside a panel stop propagation. Back/forward work through `hashchange`.
`history.scrollRestoration = 'manual'`. Opening a URL with a valid hash shows that panel on load.

---

## 11. Contact form behaviour

- Validate on submit (`novalidate` on the form): required name, valid email, non-empty message. Show the message
  under each bad field (`aria-describedby`, `aria-invalid`) and focus the first bad field.
- With `data-endpoint` set (e.g. a Formspree URL): `fetch` POST with `Accept: application/json`; disable the
  button while sending. On `res.ok` → reset form and open the dialog. Otherwise show an inline status explaining
  what failed and offering the email address. **Never show "Message sent" unless the service confirmed it.**
- With no endpoint: open a pre-filled `mailto:` and say so in the status line.
- Dialog: fixed full-screen backdrop, fades in 250 ms; card starts `translateY(12px) scale(.98)` and settles to
  `none`. Title "Message sent", text "Thanks for getting in touch. I'll reply by email.", primary **OK** button that
  receives focus. OK, backdrop click or Escape closes it (Escape must not also close the panel behind it), and
  focus returns to the submit button.

---

## 11b. Components added for the media-rich panels

All reuse the template's language: 1px white lines, 4px radius, translucent dark fills, 0.2s hovers, uppercase
tracked labels for short labels only.

- **Video:** full-width `<video controls muted loop playsinline preload="metadata" poster>`, radius 4px. Autoplays
  (muted) while its panel is open **and** at least 50 % of it is on screen (IntersectionObserver); pauses when
  scrolled away, when the tab is hidden (`visibilitychange`, `pagehide`), or when the panel closes or switches.
  If the visitor pauses it with the controls it stays paused until the panel is reopened.
- **Gallery:** 2-column grid (1 column ≤480px), gap `1.5rem 1rem`, thumbnails cropped to 16:10 with
  `object-fit: cover`, 0.8rem captions at 85 % opacity. Each thumbnail links to the full image (works without JS).
- **Image viewer:** fixed overlay `rgba(10,12,14,.92)` + 4px backdrop blur, fades in 250 ms, image scales from 0.98.
  Circular 3rem buttons with 1px white rings for previous/next (thin chevrons) and an unringed X close. Caption +
  "3 / 10" counter under the image. Arrow keys, swipe, Escape (closes only the viewer), backdrop click; focus is
  trapped in the viewer and returns to the thumbnail. Groups come from `data-gallery`; listen for clicks in the
  **capture phase**, because panels stop click propagation.
- **Study list:** rows separated by 1px white rules (`ul.alt` pattern); 11rem square thumbnail left, text right;
  stacked on phones with a 16:9 thumbnail.
- **Key numbers:** 2 × 2 grid inside a 1px white border with inner dividers (same as the nav), number 1.6rem / 600,
  label 0.8rem at 85 %.
- **Tables:** Dimension style — header 0.75rem uppercase tracked, rows with top/bottom 1px white borders, odd rows
  `rgba(255,255,255,.075)`; wrapped in a horizontal scroller on small screens.
- **Project screenshots:** `repeat(auto-fill, minmax(8rem, 1fr))`, 4:3 thumbnails anchored top-left.
- **Tools grid:** `repeat(auto-fill, minmax(8.25rem, 1fr))` tiles with a 1px ring at 35 % white (100 % on hover);
  each holds a 2.75rem white chip with the product logo in **greyscale** (colour on hover) and a 0.75rem uppercase name.
  Logos without a file use a monogram in the chip.

## 12. Accessibility additions (beyond the template)

Semantic `header/nav/main/article/footer`; `aria-labelledby` on each article; headings get `tabindex="-1"` for
programmatic focus (no outline on that focus); visible `:focus-visible` outline (1 px white, 3 px offset) on links,
buttons and nav cells; icon links carry visually hidden labels; the close button is a real `<button>` with hidden
text "Close"; `prefers-reduced-motion: reduce` → near-zero durations, no blur/scale/translate, JS delay ≈ 10 ms;
without JavaScript, all panels show stacked under the header and the nav links scroll to them.

---

## 13. Content (Bipul Roy)

**Title:** BIPUL ROY. **Subtitle line 1:** Computational geographer working on flood modelling, Earth observation
and environmental data science. **Line 2:** MIKE+ • MIKE 21 FM • HEC-RAS • ArcGIS • QGIS • Google Earth Engine • Python.

**Nav (7):** Intro · Education · Experience · Research · Projects · Software · Contact.
Five more panels (`#study-shasthopath`, `#study-hakaluki`, `#study-cht`, `#study-dhaka`, `#study-urban-forestry`) are
not in the nav; they open from the Research panel and from direct links.

- **Intro:** headshot (4:3 crop); two paragraphs: GIS Analyst at SPEKTER GmbH (remote, Germany; data for coupled
  1D/2D drainage and flood models) and Research Assistant at SERC (satellite methane over rice landscapes); research
  areas (compound flooding, SAR and optical remote sensing, wetland ecohydrology, spatial epidemiology); builds
  Python/QGIS/Earth Engine tools; teaches GIS at the School of Research; links to #research and #software.
  Icons: LinkedIn, Email, GitHub.
- **Education:** graduate studies, GIS for Environment and Development, Jahangirnagar University (thesis research on
  compound tidal–rainfall flooding in Chattogram's khal system); BSc Geography and Environment, SUST, Feb 2019 –
  Mar 2024 (thesis: dengue spatial epidemiology in Chattogram). Skills: GIS & EO; hydraulic modelling; programming &
  statistics; English IELTS 7.5.
- **Experience:** main media = the flood-simulation video (100-year flood, 6 h); then the roles. The SPEKTER role
  holds a "Selected work" 10-image gallery directly under its description; later roles follow below it (SMS mesh, MIKE 11 culvert, MIKE+ network table and map, open channel to
  network, underground channel, culvert structure, MIKE 21 FM mesh, Bad Brückenau risk map, pipe digitisation). SPEKTER GmbH (Jul 2025 – present); SERC (Feb 2025 –
  present); CEGIS Research Consultant (May 2024 – Jul 2025); SUST Field Researcher (Feb – Mar 2024).
  Teaching & community: GIS Instructor, School of Research; rapid flood mapping, 2024 Feni–Cumilla floods.
- **Research:** intro with an honesty note; a list of five studies (square thumbnail, title, italic subtitle, one-line
  scope, one selected result, "Read the study" → its panel); Other research (dengue risk, coastal change, crop
  phenology, SAR flood segmentation, aerosol–cloud); Current work (4); Manuscripts (2, "under review" / "preprint" —
  never present as published); Conference presentations (2).
- **Study panels (5):** "← All research" link, title + italic subtitle, lead paragraph, data/tools line, 2 × 2 key-number
  grid, findings as headings in sentence case, bulleted results, figures with captions (each opens in the viewer),
  tables, data-and-code links, "What this does not show", ongoing work. Content ported from the old Jekyll pages
  without changing any number.
- **Projects:** Hydraulic modelling tools (MIKE cross-check, pipe & culvert mesh tool, MU node updater, MIKE FLOOD
  setup); Geospatial software (Universal Satellite, Earth Engine Research Workbench, Sentinel toolbox for QGIS, Field
  Atlas, LST mapping, LULC engine, Watershed Rainfall Analyzer, water balance & recharge, surface-water dynamics).
  ShasthoPath is presented only as a research study. Each: name, description, a row of screenshot thumbnails (viewer), Code/Docs/Website links.
- **Software:** tools used, in four groups (GIS & modelling 14, Programming & data 8, Statistics & survey 6,
  AI & GeoAI 3), plus a trademark note.
- **Contact:** one line on collaboration interests and location (Chattogram); Name/Email side by side, Message full
  width; Send message + Reset; icons LinkedIn, GitHub, Email.

---

## 14. Corrections to the earlier draft prompt

| Draft said | Source actually does |
|---|---|
| Nav letter-spacing ~0.15rem | 0.2rem (0.1rem in the tablet grid) |
| Navigation "approximately" sized | `min-width 7.5rem`, height 2.75rem, padding `0 1.25rem 0 1.45rem` |
| Root font size not specified | 16pt → 12pt (≤1680) → 11pt (≤736) → 10pt (≤360); all rem values scale with it |
| Panel "moves slightly upward" | exactly `translateY(0.25rem) → 0` |
| Mobile panel padding 3rem/1.5rem/0.5rem | that's ≤480px; ≤736px is `3.5rem 2rem 0.5rem` |
| Background just "fixed" | also zooms 1.125 → 1.0825 and blurs 0.2rem when a panel opens; fades from black on load |
| Header radial overlay "if needed" | always: `radial-gradient(rgba(0,0,0,.25) 25%, transparent 55%)` |
| Success popup inside the contact panel | must sit outside `#main`: the panel's transform traps `position: fixed` |
| Escape closes the popup | in the reference it closes the popup *and* the panel; close only the popup |
| Use Google Fonts | self-host; Google's API now serves "Source Sans 3" and is an extra third-party request |
| Reuse the repository's images | they are the reference owner's personal photos; use your own |

---

## 15. Acceptance checks

1. Compare against the reference at 1440, 820 and 390 px wide: landing, one panel, contact.
2. Click a nav item, an in-panel link, the X, the page outside the panel; press Escape; use Back; open `/#contact` directly.
3. Submit the empty form, a bad email, then a valid one (with and without an endpoint; simulate a 500).
4. Tab through with the keyboard: focus is visible and moves into the panel on open and back to the nav on close.
5. Turn on reduced motion: no blur, scale or slide.
6. Disable JavaScript: every section still readable.
