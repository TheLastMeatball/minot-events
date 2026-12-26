# Minot Events Hub - Project Rules & Context

## Architecture & Hosting
- **Live site:** `https://minoteventshub.com` (`minoteventshub.org` 301-redirects to `.com` via Cloudflare Redirect Rule).
- **Security & CDN:** Cloudflare proxied (`Full (strict)` SSL, DNSSEC, Bot Fight Mode, Cloudflare Web Analytics).
- **Repo:** `https://github.com/TheLastMeatball/minot-events` (GitHub Pages deploys `site/` via `.github/workflows/sync-and-deploy.yml`).
- **Automation:** GitHub Actions runs `scraper/sync.py` every 6 hours, updating `site/data/events.json` and 3 `.ics` feeds (`minot-events.ics`, `on-base.ics`, `shooting-sports.ics`).
- **Tech stack:** Zero-dependency Python 3.9+ stdlib scraper (`scraper/`) + vanilla HTML/CSS/ES-module JS static frontend (`site/`). **No Node.js/npm** is installed on the user's Mac.

## Local Preview & Deployment Workflow (Critical!)
- **Preview locally first:** For visual or experimental changes, test on `python3 -m http.server 8123 --directory site` (`http://localhost:8123`) before committing, and stop the preview server when finished.
- **NEVER commit or leave dirty changes in `site/data/*` locally.** The 6-hour cloud bot commits fresh `site/data/events.json` and `.ics` files to `main`; modifying `site/data/` locally causes pull/stash conflicts in GitHub Desktop.
- **How the user deploys:** Commit only code/config files locally; the user clicks **Fetch/Pull origin** then **Push origin** in **GitHub Desktop**.
- **Cache busting:** Whenever editing `site/styles.css` or `site/app.js`, bump the `?v=N` query string in `site/index.html`.

## Strict Content, Style & Security Rules
- **No em-dashes:** Never use `—` or `&mdash;` anywhere on the website or in chat responses.
- **Base access wording:** Never mention "visitor pass". On-base cards show blue `MINOT AFB` + `DoD ID Required` pills; event modals state `"Located on Minot AFB. Valid DoD ID required for base access."`
- **Footer disclaimer (keep verbatim):** `"Unofficial community resource. Not affiliated with or endorsed by the U.S. Air Force, Department of War, the City of Minot, or any websites/organizations that appear on this page."`
- **Strict CSP:** Maintain `script-src 'self' https://static.cloudflareinsights.com; style-src 'self'` with zero inline `<script>`, zero inline `on*=` handlers, zero inline `style=` HTML attributes, and `Referrer-Policy: no-referrer`.

## UI & Copy Preferences
- **Keep copy tight:** Avoid filler subtitles/explanations under section headings or category headers.
- **Hero & status pills:** Eyebrow is `MINOT AFB · GREATER MINOT AREA`, headline is `See What's Happening in Minot!` (no "Get Out" wording, no visible sync timer). Use red `HAPPENING NOW` pill (never "Live Now").
- **Section order:** Hero -> Sticky Filter/Search Bar -> Happening Today (with auto-detected `Minot AFB Facility Holiday Hours` pill/flyer modal + `On-Base This Week` shelf) -> Monthly Calendar -> Join a League & Quick Links (blue `MINOT AFB ONLY · VALID DoD ID REQUIRED` vs green `GREATER MINOT · OPEN TO THE PUBLIC`) -> Browse by Category.
- **Uniform cards & mobile PWA:** Keep uniform `138px` card banners even without images. Mobile home-screen app name is `Minot Events` (custom icons in `site/icons/`), with the mobile-only floating `"Save Minot Events as a Phone App!"` bar (no extra sub-tagline; auto-hides in standalone mode).
- **Hero weather:** Free Open-Meteo API for fixed Minot coordinates (`48.2325, -101.2963`), cached 30 min per browser in `localStorage` (no geolocation prompt, no API keys). Day/Night skies for Clear, Cloudy, Fog, Snow, Rain, Storms; top-only ice-frost at `<= 32°F` (no bottom-corner frost); wind gusts at `18+ mph` (wind speed shown in pill at `15+ mph`).

## Scraper & Categorization Rules (Lessons Learned)
- **13 active sources** in `scraper/adapters/`. **Do NOT re-add `downtownminot.com`** (blocks GitHub Actions IPs with HTTP 403; Visit Minot already covers Downtown Minot & Citizens Alley).
- **5th FSS facilities (`scraper/adapters/fss_facilities.py`):** Auto-scrapes Rough Rider Lanes hours, Rough Rider Golf Course hours/seasonal tournaments, and the homepage holiday-hours flyer/PDF (auto-hides when removed or >1 month old). Automatically renames `"18+ Afterhours"` bowling to `"Rough Rider Lanes (Adult Only Bowling)"`.
- **Shooting sports (`scraper/adapters/mrpc.py`):** Spell out acronyms (`USPSA Practical Pistol Match (Action Shooting)`, `IDPA Defensive Pistol Match (Action Shooting)`, etc.) to welcome newcomers; avoid over-featuring shooting in hero copy.
- **Event filtering (`scraper/models.py`):** Auto-filters strictly religious worship services and non-event holiday/closure notices (e.g., "Christmas Day", "AFGSC Family Day"). Suppress individual canceled events via `scraper/event_exclusions.json`.
- **Categories (`scraper/models.py`):** Use word-boundary matching (avoid short substring false positives like `"rso"` in `"in-person"` or `"nra"` in `"intramural"`). Category label is `Sports` (not `Sports & Hockey`); 5K runs/races go under `Fitness`; ice skating goes under `Outdoors & Rec`.
