# Design

<!-- impeccable:design-schema 1 -->

## World

**Daylight Render Room.** The site behaves like a bright, quiet gallery studio built around a live viewport: cool plaster walls, crisp ink typography, one saturated ultramarine accent, and artwork that is treated like a framed render rather than a card in a feed. It refuses the two category defaults for 3D portfolios: the near-black neon showreel and the cream-and-serif editorial magazine.

## Direction contract

- **THESIS:** A daylight studio gallery where framed renders and direct typography carry the page, refusing the dark neon showreel default of 3D portfolios.
- **OWN-WORLD:** Cool plaster field (`#ECEEE8`), paper panels (`#F8F8F4`), ink (`#101614`), and ultramarine (`#2438FF`); sharp art frames with crop-mark details, pill controls, oversized Bricolage Grotesque headlines, and a full-bleed blue contact room.
- **STORY:** A visitor sees a finished frame and a clear point of view in the first viewport, browses selected work, understands Michael's range through about, skills, and projects, then moves into gallery, writing, motion, or contact.
- **FIRST VIEWPORT:** Asymmetric two-column hero: a large left-aligned headline and short introduction with two actions on the left; a featured render in a crop-marked frame over a blue offset slab on the right; a three-part studio meta strip closes the fold.
- **FORM:** Code-led Experience build; seed: none (launcher unavailable). Form is an asymmetric gallery editorial with a framed viewport hero and typographic project rows.
- **FINISH:** "unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"

## Color

| Token | Value | Role |
| --- | --- | --- |
| `--field` | `#ECEEE8` | Default studio-wall background |
| `--field-deep` | `#DFE3DA` | Quiet bands, hover fills, input wells |
| `--paper` | `#F8F8F4` | Featured work band, lightbox caption, surfaces |
| `--ink` | `#101614` | Headlines, body text, dark controls |
| `--ink-soft` | `#3B4743` | Secondary paragraphs |
| `--muted` | `#56635E` | Meta labels (AA on field) |
| `--line` | `rgba(16, 22, 20, 0.16)` | Hairlines and frame borders |
| `--accent` | `#2438FF` | Primary action, focus, contact room, active states |
| `--accent-deep` | `#1729C9` | Accent hover |
| `--lime` | `#DFF25B` | Rare highlight on blue surfaces only |
| `--clay` | `#FF6B4A` | Editorial category marks, artwork color |

Color strategy: **Restrained** on the studio pages (tinted neutrals plus one saturated accent), with the contact band **Drenched** in ultramarine so the page ends on a decisive field.

## Typography

- **Display:** Bricolage Grotesque variable (self-hosted, latin), weight 600–800, width 88–92%, optical size 72, tracking `-0.03em`, line-height `0.95`. Used for h1, section h2, project row titles, article titles, and the contact statement.
- **Body and UI:** Hanken Grotesk variable (self-hosted, latin), weight 400–700, line-height `1.6`. Body measure capped at 68ch.
- **Scale:** 0.8125rem meta, 1rem body, 1.125rem lead, `clamp(1.65rem, 2.6vw, 2.35rem)` h3, `clamp(2.2rem, 4.6vw, 3.9rem)` section h2, `clamp(3.2rem, 7.2vw, 5.75rem)` hero h1. Display max stays under 6rem.
- **Rules:** No all-caps eyebrows above headings, no gradient text, no accenting a single word in a headline. Small labels use sentence case, weight 600, and color/role for hierarchy.

## Space, Shape, and Motion

- Container `max-width: 1320px`, gutter `clamp(20px, 4.5vw, 56px)`.
- Section rhythm `clamp(72px, 9vw, 128px)`; heading-to-content gap tighter than section-to-section gap.
- Radii: art frames `4px`, controls and inputs `6px`, pills `999px`. No soft rounded cards around whole sections.
- Borders are full hairlines or none. No one-sided colored rails. No zero-offset glow.
- Shadows only on the mobile nav sheet and lightbox dialog, with offset and blur.
- **Signature motion:** the hero lands once on page load: headline lines rise out of a clipped baseline, followed by the hero frame wiping open with `clip-path`, all under 700ms with exponential ease-out. Everything else responds to the visitor (hover, open, filter, nav).
- Reduced motion removes transforms, reveals, and smooth scrolling; all content is visible by default.

## Components

- **Header:** solid field background, wordmark "Michael [3D]" where the mark is a blue rounded chip; sentence-case nav links with an active underline; "Say hello" ink pill. On scroll a hairline appears. Mobile uses a full-width sheet under the header with a menu button (`aria-expanded`).
- **Buttons:** `.btn--primary` ink pill with paper text; `.btn--accent` ultramarine pill; `.btn--ghost` underlined text link; all with 2px accent focus ring and offset.
- **Art frames:** sharp-cornered figures with optional crop marks, caption below (title + category or description). Images use responsive `srcset` and fixed aspect boxes to prevent layout shift.
- **Featured work band:** paper ground; asymmetric 12-column mosaic, first render spans 7 columns, supporting renders stack in 5 columns.
- **Project rows:** hairline-separated rows with thumbnail, large title, summary, stack tags, and a clear action. Rows shift to a blue-tinted fill on hover.
- **Skills:** grouped lists in editorial columns, no progress bars or percentages.
- **Journal cards:** text-led rows with cover thumbnail, topic, date, title, excerpt.
- **Video facade:** 16:9 thumbnail with an ink play control; detail pages embed YouTube (privacy-enhanced nocookie) or a native `<video>` player.
- **Lightbox:** native `<dialog>` with image left, paper caption panel right, counter, previous/next, close; arrow keys and Escape supported; backdrop dims the room.
- **Admin bulk upload:** studio-styled admin page with a multi-file picker, auto-created rows, previews, per-image title/description/category, and add/remove controls.

## Layouts

- **Home:** hero → studio meta strip → selected frames (paper) → about + skills → featured projects → journal preview → featured video → ultramarine contact room + footer.
- **Gallery:** page heading with count → category filter pills → 3-column masonry (2 at tablet, 1 on phone) → lightbox.
- **Journal / Videos / Projects:** compact page heading, listing grid or rows, detail page with readable measure.

## Imagery and Icons

- Sample renders come from the owner's local `Desktop\edited renders` test set (concept roadster studio renders and viewport captures) and are copied into `static/img/demo/`; the file-by-file mapping is recorded in `static/img/demo/PROVENANCE.md`. Replace them through admin whenever final work is ready.
- Icons are authored inline SVGs with a consistent 1.7 stroke (or filled brand glyphs for social marks); no emoji or icon fonts.
- No stock photography, fake portraits, or borrowed logos.

## Accessibility

- Skip link to `#main`; landmarks (`header`, `nav`, `main`, `footer`).
- Focus-visible rings use `2px solid var(--accent)` with `2px` offset; on blue surfaces the ring switches to `--lime`.
- Interactive art triggers are `<button>` elements with accessible names; lightbox controls have `aria-label`s; dialog traps focus natively.
- Contrast targets: body/meta at least 4.5:1, large display at least 3:1. `--muted` is reserved for 13px+ meta on light grounds.
- Touch targets at least 44px on mobile navigation, filters, and lightbox controls.
