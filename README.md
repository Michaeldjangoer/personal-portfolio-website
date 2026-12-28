# Personal Portfolio

A local-first Django 5 portfolio for a 3D artist and developer: a responsive render gallery with an accessible lightbox, a Markdown studio journal, YouTube or uploaded videos, projects, skills, and editable social links — all managed from Django admin.

The visual direction and content model are documented in [`DESIGN.md`](DESIGN.md) and [`PRODUCT.md`](PRODUCT.md).

## Quick start

Requires Python 3.11 or newer (built and tested on Python 3.13).

```powershell
# 1. Create and activate a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
python -m pip install -r requirements.txt

# 3. Create the database
python manage.py migrate

# 4. (Optional) Load starter content and the sample renders
python manage.py seed_demo

# 5. Create your admin login
python manage.py createsuperuser

# 6. Run the site
python manage.py runserver
```

Then open:

- Site: <http://127.0.0.1:8000/>
- Admin: <http://127.0.0.1:8000/admin/>

On macOS/Linux the activation command is `source .venv/bin/activate`; the rest is the same.

### About the starter content

`python manage.py seed_demo` is optional and idempotent — it only adds items that are missing. Use `python manage.py seed_demo --reset` to wipe portfolio content (profile, skills, social links, gallery, projects, articles, videos) and seed fresh starter content.

Everything it creates is placeholder material meant to be replaced from admin:

- **Gallery pictures:** 16 test renders taken from the owner's local `Desktop\edited renders` set (a blue and graphite concept roadster in a night studio plus viewport process captures). The file-by-file mapping from original filename to demo name is in [`static/img/demo/PROVENANCE.md`](static/img/demo/PROVENANCE.md). Running `seed_demo` copies them into `media/` and generates WebP renditions.
- **Copy, skills, projects, and articles:** synthetic starter text about the imagined studio and the roadster series.
- **Social links:** GitHub points to the real `Michaeldjangoer` account; LinkedIn, Instagram, ArtStation, and YouTube point to the platform homepages as placeholders. Update them in admin.
- **Email:** `hello@example.com` is a placeholder.
- **Video:** a YouTube entry using a public sample video ID (network access is needed to load its thumbnail and player). Replace it with your own link or upload.

## Managing content in admin

Sign in at `/admin/`. The admin is grouped into **Portfolio**, **Gallery**, **Journal**, and **Videos**.

### Homepage profile and copy — Portfolio › Site profile

There is a single profile record. Opening it from the sidebar goes straight to the edit form. It controls the brand name and mark, role, hero headline and intro, about section, location/availability, contact email, contact heading and text, footer note, and the meta description used for search/social previews.

Use the hero headline's line break to split the two display lines (`Worlds,\nrendered with intent.`).

### Featured renders

**Gallery › Gallery images** has `Featured`, `Published`, and `Order` controls. On the homepage, the first featured published image (lowest order) becomes the large hero frame, and the next three fill the mosaic. If fewer than four images exist, non-featured published images fill the remaining slots so the layout still works.

### Uploading several renders at once

1. Go to **Gallery › Gallery images** and click **Upload multiple images** (top right).
2. Click the picker or drop image files onto it. You can select several files at once.
3. One row is created per file, with a preview and a title guessed from the filename.
4. Edit the **Title** and short **Description** for each row (both are required once a file is attached). Optionally set a category and alt text. Use the row's remove button to discard a row.
5. Click **Upload images**. Empty rows are ignored. Rows with a file but missing title/description (or text without a file) are rejected with an error next to the row.

Images uploaded in bulk are published immediately. You can also add or edit a single image on the normal change form, where a preview of the generated rendition is shown.

### How image renditions work

When you save a gallery image, the original upload is stored untouched under `media/gallery/originals/`, and Pillow generates:

- a display rendition (longest edge up to 1800 px, WebP) used by the lightbox and homepage hero;
- a thumbnail (longest edge up to 800 px, WebP) used in the gallery grid and admin list.

EXIF rotation is applied, small images are not upscaled, and transparent images are flattened onto the site's plaster background. Replacing an image or deleting it removes the old files. The usual change form (`Gallery › Gallery images › Add`) works for one image at a time.

**Gallery categories** (Gallery › Gallery categories) drive the filter chips and heading copy. Deleting a category leaves its images in place, uncategorised.

### Journal articles — Journal › Articles

Fields: title, slug (auto-filled from the title; edit it if you want a custom URL), topic, excerpt, optional cover image, Markdown body, featured, published, and publish date/time. Saving from admin publishes immediately when **Published** is ticked; unticking it hides the article and its URL returns 404.

The body uses Markdown: headings (`##`), bold/italic, lists, links, blockquotes, images, and code. Reading time is estimated at 200 words per minute. Featured articles are preferred on the homepage.

### Videos — Videos › Videos

Two source types:

- **YouTube link:** paste a watch, `youtu.be`, Shorts, live, embed, or `youtube-nocookie` URL. The link is validated, the player uses `youtube-nocookie.com`, and the thumbnail is taken from YouTube.
- **Uploaded video:** upload an MP4, WebM, MOV, M4V, or OGV file and optionally a poster image. Browsers play the file with the native `<video>` element.

Use the matching fields only: a YouTube entry needs a link and no file; an uploaded entry needs a file and no link. Leave both mismatched and admin shows a validation error. `Featured` puts a video in the homepage film section; `Order` controls listing order.

### Projects, skills, and social links

- **Portfolio › Projects:** title, slug, summary, Markdown description (shown on the detail page), optional cover image, tech stack line, repository URL, live URL and its button label, featured, published, order. Featured, published projects appear on the homepage and `/projects/`.
- **Portfolio › Skills:** name, category (group heading, e.g. "3D & Visualization"), description, order, active. Active skills are grouped on the homepage by category.
- **Portfolio › Social links:** platform (GitHub, LinkedIn, Instagram, ArtStation, YouTube, Behance, X, Website, Email), optional label override, URL, order, active. Icons are built in; `Email` should use a `mailto:` URL.

## Public URLs

| URL | What it shows |
| --- | --- |
| `/` | Homepage: hero render, selected frames mosaic, about, skills, projects, journal preview, featured video, contact |
| `/gallery/` | All published gallery images with category filters and lightbox |
| `/gallery/?category=<slug>` | Gallery pre-filtered to a category |
| `/gallery/?frame=<slug>` | Gallery with that image open in the lightbox (shareable link) |
| `/journal/` and `/journal/<slug>/` | Article list and Markdown article page |
| `/videos/` and `/videos/<slug>/` | Video list and player page |
| `/projects/` and `/projects/<slug>/` | Project list and case-study page |
| `/admin/` | Content management |

Gallery lightbox details: use arrow keys or the on-screen arrows to move between visible frames, `Esc` to close, and **Copy link** to copy a `?frame=` URL that reopens the same image. When a category filter is active, the lightbox cycles only through the filtered images.

## Design notes

- The visual system ("Daylight Render Room") lives in `DESIGN.md`: cool plaster field, paper cards, near-black ink, an ultramarine accent, and lime highlights on blue only.
- Fonts are self-hosted in `static/fonts/` (Bricolage Grotesque for display, Hanken Grotesk for body) with their OFL licences. No external CDN is needed.
- CSS is split into `static/css/site.css` (tokens, base, header, hero), `components.css` (sections, cards, lists, prose), and `pages.css` (gallery, lightbox, article/video/project pages, responsive rules), loaded in that order.
- JavaScript is plain vanilla: `static/js/site.js` (navigation, header hairline, lightbox) and `static/js/gallery.js` (filters, URL state, deep links). The site works without a build step.
- Motion respects `prefers-reduced-motion`; interactive controls have visible focus styles, labelled landmarks, a skip link, and a keyboard-operable lightbox dialog.

## Project structure

```text
personal_portfolio/       Django project settings and root URLs
core/
  models.py               SiteProfile, Skill, SocialLink, Project, slug helper
  views.py                Homepage and project views
  admin.py                Admin configuration and singleton profile redirect
  management/commands/    seed_demo.py
  templatetags/           Markdown + reading-friendly template filters
  templates/core/         Homepage and project templates
gallery/
  models.py               GalleryCategory, GalleryImage, WebP rendition pipeline
  forms.py                Bulk upload formset
  admin.py                Admin, preview column, custom bulk upload view
  templates/gallery/      Gallery page + admin bulk upload templates
journal/                  Article model, views, admin, templates
videos/                   Video model (YouTube parsing + upload validation), views, admin, templates
templates/                Base layout, 404, partials (icons, social links, footer, lightbox)
static/
  css/, js/, fonts/, img/ Stylesheets, scripts, self-hosted fonts, favicon, demo renders
media/                    Uploaded files and generated renditions (gitignored)
DESIGN.md, PRODUCT.md     Visual direction and product notes
```

## Tests

```powershell
python manage.py test
```

The suite (60 tests) covers the profile singleton, slug generation, gallery rendition sizes/WebP output/alpha flattening/file cleanup on replace and delete, lightbox payloads, gallery filters and deep links, bulk upload validation and saving, admin pages, YouTube URL parsing and video validation, Markdown article rendering and drafts, project pages, the custom 404, and the `seed_demo` command. Tests use throwaway media directories and never touch the real `media/` or `db.sqlite3`.

## Configuration

The defaults are meant for local use. They can be overridden with environment variables later without code changes:

| Variable | Default | Purpose |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | insecure development key | Set a unique secret before any real deployment |
| `DJANGO_DEBUG` | `1` | Set to `0` to disable debug output |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,[::1],testserver` | Comma-separated hostnames |

No deployment configuration (web server, object storage, production media serving) is included yet; this build targets local use with `runserver`.

## Before publishing

1. Replace the seeded copy, projects, articles, skills, and social links with real information.
2. Replace the sample gallery renders with final work (Gallery › Gallery images, or the bulk upload page).
3. Set a real contact email and real social profile URLs.
4. Replace the placeholder video with your own YouTube link or an uploaded file.
5. Change the superuser password and set `DJANGO_SECRET_KEY` / `DJANGO_DEBUG=0` before exposing the site publicly.
