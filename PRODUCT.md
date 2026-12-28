# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Django 5.2 with SQLite, Django templates, vanilla CSS and JavaScript, Pillow for image handling, and Python-Markdown for article bodies. Local-first: `python manage.py runserver` is the primary way the site is run. Production hosting is intentionally out of scope for this version.

## Users

- **Visitors:** people evaluating Michael's 3D and development work, arriving from a link or portfolio share. They want to see the strongest renders quickly, understand who made them, and find a way to get in touch.
- **Owner (Michael):** a 3D artist and developer who wants to publish renders, articles, videos, and projects from Django admin without editing code.

## Product Purpose

A personal portfolio and working studio for Michael's 3D art and development work. Success means a visitor can see the visual work within seconds, explore the gallery, writing, and motion work without friction, and the owner can add or rearrange any of it from the admin in a few minutes.

## Positioning

A self-managed studio site for a 3D artist who also builds software: the artwork leads, while a small Django backend makes publishing multiple renders, long-form notes, and video experiments straightforward.

## Operating Context

- Runs locally on localhost with SQLite and the Django development server.
- Content is created and edited in Django admin at `/admin/`.
- Uploaded images, posters, and videos are stored under `media/` in local development.
- Starter copy, projects, and the video entry are synthetic sample material created for this build. Gallery sample renders are taken from the owner's local test set (`Desktop\edited renders`) as test pictures; both are meant to be replaced by the owner.

## Capabilities and Constraints

- Homepage: editable introduction, featured renders, skills, featured projects/repositories, latest writing, featured video, social links, and contact call-to-action.
- Gallery: responsive masonry gallery, category filters, accessible lightbox, title and short description per image, featured/published/order controls, and a bulk multi-image upload screen in admin.
- Journal: Markdown articles with cover image, excerpt, topic, publish state, and reading time.
- Videos: YouTube links (watch, youtu.be, shorts, embed, live) or uploaded video files, with optional poster images and a validated single source.
- Projects: case-study entries with cover image, summary, description, tech stack, repository and live links.
- Social links: editable platform links with built-in icons for GitHub, LinkedIn, Instagram, ArtStation, YouTube, Behance, X, and websites.
- No production deployment setup, contact-form inbox, or third-party CMS is required in this version.

## Brand Commitments

- Name: Michael, presented as "Michael 3D" in the site mark. GitHub profile: `Michaeldjangoer`.
- Tone: confident, direct, craft-focused; no hype or inflated claims.
- The brief calls for a modern, clean, professional UI that is fully responsive and gives visual work priority.

## Evidence on Hand

- GitHub account `Michaeldjangoer` (display name "Michael 3d") and empty repository `Michaeldjangoer/personal-portfolio-website`.
- No supplied biography, headshot, or real project copy. Sample renders were supplied by the owner only as test pictures. All seeded copy, projects, articles, and video entries are clearly starter content to replace.
- Real social profile URLs beyond GitHub are not known; seeded LinkedIn, Instagram, ArtStation, and YouTube links point to the platform homepages as placeholders.

## Product Principles

1. The work leads: imagery gets scale, quiet chrome, and generous space.
2. Publishing stays effortless: if content needs a code change to add, the structure is wrong.
3. Every image earns its bytes: gallery uploads are converted to responsive WebP renditions automatically.
4. Calm, durable craft: strong hierarchy, readable type, keyboard-friendly controls, and motion that respects reduced-motion preferences.
5. Local-first honesty: simple setup, clear docs, and no deployment machinery ahead of need.

## Accessibility & Inclusion

- Semantic landmarks, visible keyboard focus, and a skip link.
- Lightbox and mobile navigation usable by keyboard and announced with appropriate ARIA state.
- Reduced-motion support for entrance and hover motion.
- Text contrast checked against the light studio palette; form errors in admin name the field and the fix.
