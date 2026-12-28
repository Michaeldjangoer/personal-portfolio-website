# Project handoff

_Last updated: 29 December 2026_

## Current state

The portfolio is complete, tested, and pushed to
[`Michaeldjangoer/personal-portfolio-website`](https://github.com/Michaeldjangoer/personal-portfolio-website)
(branch `main`). All commits are authored as `Michaeldjangoer`.

- **Local run:** `python manage.py runserver` → homepage, gallery, journal, videos, projects, and `/admin/`.
- **Starter data:** `python manage.py seed_demo` (or `--reset`) loads 1 profile, 10 skills, 5 social links, 4 gallery categories, 16 renders, 3 projects, 2 Markdown articles, and 1 placeholder YouTube video.
- **Tests:** `python manage.py test` → 60 passing tests.
- **Browser checks:** desktop and mobile Chrome runs covered the homepage, gallery filters and lightbox (keyboard, `?frame=` deep links, copy-link), the mobile nav, and the admin bulk upload flow. Remaining public pages and admin screens were screenshot-reviewed.
- **Docs:** setup and admin instructions are in `README.md`; the visual direction is in `DESIGN.md`; product notes are in `PRODUCT.md`; demo image mapping is in `static/img/demo/PROVENANCE.md`.

This file is a working note for whoever picks the project up next. It is not linked from the site.

## How to run from a fresh clone

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo        # optional starter content
python manage.py createsuperuser  # your own admin login
python manage.py runserver
```

`db.sqlite3`, `media/`, and `staticfiles/` are gitignored and recreated locally.

## Remaining owner tasks (not code work)

1. Create your admin superuser and sign in at `/admin/`.
2. Replace the starter content listed in `README.md` → "Before publishing": profile copy, contact email (`hello@example.com`), placeholder social URLs (LinkedIn, Instagram, ArtStation, YouTube), sample projects and articles, and the placeholder video.
3. Decide whether the 16 sample renders stay in the gallery or are replaced with final work.
4. Before any public deployment: set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, and `DJANGO_ALLOWED_HOSTS`; run `collectstatic`; configure production media serving. No deployment stack is included yet.

## Optional future improvements

- Check the homepage video thumbnail and player on a network where YouTube is reachable. The sample ID `aqz-KE-bpKQ` could not be verified from the build machine; the site hides broken remote thumbnails automatically.
- Add a portrait or résumé in the site profile once available (both fields already render on the homepage when set).
- Add deployment configuration (for example WhiteNoise or a small production settings split) if the site moves beyond local use.
- Consider a continuous-integration workflow that runs `python manage.py test` on push.

## Notes about the build machine

- Git commits in this repo use the repository-local identity `Michaeldjangoer <370145170+Michaeldjangoer@users.noreply.github.com>` so the global Git identity on this PC is not used.
- GitHub authentication for the push was a temporary device-flow login as `Michaeldjangoer`; it was removed after pushing. Future pushes need a Michaeldjangoer-only PAT or a fresh login.
- `numpy` and `playwright` were installed into the system Python during testing and are not project dependencies (`requirements.txt` lists only Django, Pillow, and Markdown). They can be uninstalled if no longer wanted.
- No background `runserver` is left running.
