# Minot Events Hub - Project Rules & Context

## Architecture & Hosting
- **Live site:** `https://minoteventshub.com` (`minoteventshub.org` 301-redirects to `.com`)
- **Repo:** `https://github.com/TheLastMeatball/minot-events` (GitHub Pages deploys `site/` via `.github/workflows/sync-and-deploy.yml`)
- **Automation:** GitHub Actions runs `scraper/sync.py` every 6 hours, updating `site/data/events.json` and `.ics` feeds automatically.
- **Tech stack:** Zero-dependency Python 3.9+ stdlib scraper (`scraper/`) + vanilla HTML/CSS/ES-module JS static frontend (`site/`). No Node/npm build step.

## Deployment Workflow (Important!)
- **NEVER commit or leave dirty changes in `site/data/*` locally.** Because the 6-hour cloud bot commits fresh `site/data/events.json` and `.ics` files to `main`, leaving `site/data/` modified locally causes pull/stash conflicts in GitHub Desktop.
- After making code edits locally, commit only the code files (`site/index.html`, `site/styles.css`, `site/app.js`, `scraper/...`). The user deploys by clicking **Pull origin** then **Push origin** in **GitHub Desktop**.
- When changing `site/styles.css` or `site/app.js`, bump the `?v=N` cache-busting query string in `site/index.html`.

## Strict Content, Style & Security Rules
- **No em-dashes:** Never use `—` or `&mdash;` anywhere on the website or in chat responses.
- **Base access wording:** Never mention "visitor pass". On-base cards use a blue `DoD ID Required` pill; event modals say `"Located on Minot AFB. Valid DoD ID required for base access."`
- **Footer disclaimer (keep verbatim):** `"Unofficial community resource. Not affiliated with or endorsed by the U.S. Air Force, Department of War, the City of Minot, or any websites/organizations that appear on this page."`
- **Strict CSP:** Keep `script-src 'self' https://static.cloudflareinsights.com; style-src 'self'` with zero inline `<script>`, zero inline `on*=` handlers, zero inline `style=` HTML attributes, and `Referrer-Policy: no-referrer`.
- **Event filtering:** Strictly religious worship services and non-event holiday/closure notices (e.g., "Christmas Day", "AFGSC Family Day") are filtered out automatically in `scraper/models.py`. One-off canceled events can be suppressed via `scraper/event_exclusions.json`.
- **Hero weather:** Uses free Open-Meteo API for fixed Minot coordinates (`48.2325, -101.2963`), cached in `localStorage` for 30 minutes per browser (no user geolocation prompts, no API keys). Top-only frost at `<= 32°F` (no bottom-corner frost); wind gusts at `18+ mph` (wind speed shown in pill at `15+ mph`).
