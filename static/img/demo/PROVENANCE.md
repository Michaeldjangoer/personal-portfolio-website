# Demo render provenance

The 16 JPEG files in this folder are **sample / test pictures**, not final
portfolio claims. They were copied from the owner's local `Desktop\edited renders`
folder (41 files, all 1920×1080) so the starter site has real renders to show.
They depict a concept roadster (blue and graphite variants) in a dark studio
with halo ring lights, plus viewport captures of early look-development passes.

`python manage.py seed_demo` copies these files into Django's media upload
pipeline, where the gallery generates 1800px WebP display renditions and 800px
WebP thumbnails. Replace them from Django admin whenever you want to show your
own work.

| File in this folder | Original file in `Desktop\edited renders` | Used for |
| --- | --- | --- |
| `blue-hour-duo.jpg` | `10-20-pm--8-11-2026.jpg` | Gallery (Exterior, featured), Roadster concept project cover |
| `apex-study.jpg` | `4-03-am-8-11-2026.jpg` | Gallery (Exterior, featured) |
| `ring-light.jpg` | `6-22-pm-7-11-2026.jpg` | Gallery (Exterior, featured), lighting article cover, portfolio project cover |
| `liquid-blue.jpg` | `6-26-pm-7-11-2026.jpg` | Gallery (Exterior) |
| `night-runner.jpg` | `6-47-pm-7-11-2026.jpg` | Gallery (Exterior) |
| `overhead.jpg` | `7-00-pm-7-11-2026.jpg` | Gallery (Exterior) |
| `after-hours.jpg` | `10-33-pm--8-11-2026.jpg` | Gallery (Exterior) |
| `ink-and-ember.jpg` | `10-48-pm--8-11-2026.jpg` | Gallery (Exterior) |
| `signal-eyes.jpg` | `4-48-pm-7-11-2026.jpg` | Gallery (Details) |
| `cabin-study.jpg` | `6-51-pm-7-11-2026.jpg` | Gallery (Details) |
| `cockpit-glow.jpg` | `6-53-pm-7-11-2026.jpg` | Gallery (Details) |
| `clay-blockout.jpg` | `7-52-pm-8-11-2026.jpg` | Gallery (Look development), process article cover |
| `motor-pass.jpg` | `7-54-pm-8-11-2026-motor.jpg` | Gallery (Look development) |
| `blueprint-top.jpg` | `8-01-pm-8-11-2026.jpg` | Gallery (Look development) |
| `fender-reflection.jpg` | `cdcddcdcdscssdsdsdd.jpg` | Gallery (Behind the scenes) |
| `lighting-rig.jpg` | `7-04-pm-7-11-2026.jpg` | Gallery (Behind the scenes) |

Note: several gallery entries (`clay-blockout`, `motor-pass`, `blueprint-top`,
`fender-reflection`) are Blender viewport captures and therefore show interface
chrome. They are included on purpose as process / look-development pieces.
