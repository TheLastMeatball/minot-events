# Minot Events Hub

A **100% automated, zero-maintenance** events hub for **Minot Air Force Base (5th FSS)**, **Minot Rifle & Pistol Club (MRPC) competitions**, and the **greater Minot, ND community**.

## What It Pulls Automatically

| Source | Scope | Feed Type |
| --- | --- | --- |
| **5th Force Support Squadron (5th FSS)** | On-Base (MAFB) | WordPress Tribe Events JSON API |
| **Minot Rifle & Pistol Club (MRPC)** | Shooting Sports | Public Google Calendar `.ics` (with recurring match expansion) |
| **Visit Minot** | Off-Base (Minot) | WordPress Tribe Events JSON API |
| **Minot Park District** | Off-Base (Minot) | WordPress Tribe Events JSON API |
| **Minot Public Library** | Off-Base (Family/Free) | WhoFi Calendar JSON API |
| **Minot State University Beavers** | Off-Base (Home Sports) | Sidearm Athletics `.ics` (home games in Minot only) |
| **Minot State Arts & Campus** | Off-Base (Music/Plays/Campus) | CalendarWiz `.ics` (public arts, music & campus events) |
| **Mouse River Players** | Off-Base (Community Theater) | Public Google Calendar `.ics` (shows & open auditions) |
| **Bottineau Winter Park** | Regional (Ski/Tubing/Music) | Events page (`skibwp.com/events/`) |
| **Northern Sentry** | Base & Community | `schema.org/Event` JSON-LD |
| **ND State Fair Center** | Off-Base (Fair/Concerts) | EventON / RSS |
| **Downtown Minot** | Off-Base (Downtown) | Featured Event Cards |
| **Minot Family YMCA** | Off-Base (Family/Fitness) | `schema.org/Event` JSON-LD |

> **Zero external dependencies:** Both the Python sync bot (`scraper/`) and the static web app (`site/`) use zero third-party packages — nothing to `npm install`, nothing to break, and runs in ~20 seconds on GitHub Actions for **$0/month**.

## Quick Local Commands

Refresh live events right now:
```bash
python3 scraper/sync.py
```

Preview the website locally:
```bash
python3 -m http.server 8000 --directory site
```
Then open `http://localhost:8000`.

## Putting It Online (Free & Automated)

See **[SETUP_GUIDE.md](./SETUP_GUIDE.md)** for a plain-English, step-by-step walkthrough to publish this on GitHub Pages with 6-hour automatic updates (no server, no credit card, no manual upkeep).
