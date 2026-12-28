# Handoff — session status and next steps

_Last updated: 28 December 2026_

## Where things stand

The portfolio is built, seeded, tested, and committed locally on `main` in
`C:\Users\alstor\Desktop\projects_by_agents-michael\personal-portfolio-website`.

- **Working locally:** `python manage.py runserver` serves the homepage, gallery, journal, videos, projects, and admin.
- **Seeded data:** `python manage.py seed_demo` (and `--reset`) populates 1 profile, 10 skills, 5 social links, 4 gallery categories, 16 gallery images (from `static/img/demo/`), 3 projects, 2 Markdown articles, and 1 placeholder YouTube video.
- **Local database:** `db.sqlite3` exists with the seeded content. `media/` holds the generated originals, display renditions, thumbnails, and covers. Both are gitignored and easy to recreate (`migrate` → `seed_demo`).
- **Tests:** `python manage.py test` → 60 passing tests.
- **Browser QA:** a 52-check Playwright run against desktop and mobile Chrome passed (no horizontal overflow, mobile nav, homepage and gallery lightboxes, keyboard controls, category filters, `?frame=` deep links, copy-link, bulk upload with three files, incomplete-row validation, rendition paths, no JS errors). The script lives outside the repo at `%LOCALAPPDATA%\Temp\opencode\qa_e2e.py` and needs `playwright` (not a project dependency).
- **Commits:** 9 logical commits exist locally (see `git log --oneline`).

## The one thing that did not finish: pushing to GitHub

`git push -u origin main` was attempted safely (empty credential helper, prompts disabled) and failed with:

```
fatal: could not read Username for 'https://github.com': terminal prompts disabled
```

Why: this machine has no credentials for **Michaeldjangoer**. The stored Windows
credential and global Git config belong to a different account, and the available
SSH keys belong to other accounts. Those were deliberately not used, per the rule
to commit and push only as Michaeldjangoer.

### How to finish the push (next session, with internet)

1. Get a Michaeldjangoer-only authentication method:
   - a GitHub fine-grained/classic PAT for the `Michaeldjangoer` account with repo write access, or
   - sign in via Git Credential Manager as `Michaeldjangoer` (and make sure the global credential is not the other account).
2. From the project folder, push without touching the global helper:
   ```powershell
   # Option A: use a Michael PAT for this command only (do not save it to disk)
   $env:GIT_ASKPASS = ''            # or use Git Credential Manager interactively if signed in as Michaeldjangoer
   git push -u origin main
   ```
   If Git Credential Manager is still tied to the other account, set a temporary local credential:
   ```powershell
   git config --local credential.username Michaeldjangoer
   git push -u origin main
   ```
   and enter the Michael PAT when prompted (or use a temporary `GIT_ASKPASS` helper that reads the token from an environment variable).
3. Verify the remote: `git ls-remote origin` / open <https://github.com/Michaeldjangoer/personal-portfolio-website>.
4. Do **not** run `git config --global --unset` or change anything belonging to other repositories/accounts unless the owner asks.

No other commits are pending after `docs: add handoff notes`.

## Optional polish ideas (not required)

- Visual review of the journal list/detail, videos list/detail, projects list/detail, and admin pages in a real browser (only home, gallery, mobile home, mobile lightbox, and the admin bulk upload screen were screenshot-reviewed).
- Check the homepage video thumbnail when YouTube is reachable; the demo video ID `aqz-KE-bpKQ` was never verified against YouTube from this machine, and the UI hides broken remote thumbnails automatically.
- Add a project screenshot after the site is deployed (optional).
- Deployment (not in scope for this local-first build): set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS`, serve `staticfiles/` after `collectstatic`, and configure media serving.

## Content still to replace before publishing

All starter content is placeholder material — see `README.md` → "Before publishing".

- Profile copy, hero headline, contact email (`hello@example.com`).
- Social links: LinkedIn, Instagram, ArtStation, and YouTube currently point to platform homepages; GitHub is real.
- Gallery images: the 16 files are test renders from `Desktop\edited renders` (mapping in `static/img/demo/PROVENANCE.md`); replace with final work or keep as a demo.
- Project and article copy, skills, and the placeholder video.

## Useful commands

```powershell
python manage.py runserver          # local site at http://127.0.0.1:8000/
python manage.py test               # 60 tests
python manage.py seed_demo --reset  # rebuild starter content (wipes portfolio content)
python manage.py createsuperuser    # make your admin login
git status --short                  # expect a clean tree
```

## Environment notes

- `numpy` (2.5.5) and `playwright` were installed into the user's Python 3.13 environment during verification. Neither is in `requirements.txt`; numpy is unused by the project, so you can `python -m pip uninstall numpy` if you want a clean environment.
- No background `runserver` process is left running at the end of the session.
- The `media/` and `db.sqlite3` files on disk are local-only; a fresh clone only needs `pip install -r requirements.txt`, `migrate`, `seed_demo`, `createsuperuser`, `runserver`.
