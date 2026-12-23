#!/usr/bin/env python3
"""Automated event sync orchestrator for Minot AFB & Minot Community Events Hub.

Runs all configured source adapters in isolation, deduplicates and normalizes events
into Central Time (America/Chicago), preserves still-upcoming cached events if a source
is temporarily unreachable, and exports JSON + subscribeable .ics calendar feeds.
"""

from __future__ import annotations

import json
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List

# Allow running from repo root or scraper/
SCRAPER_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRAPER_DIR.parent
if str(SCRAPER_DIR) not in sys.path:
    sys.path.insert(0, str(SCRAPER_DIR))

from adapters.bottineau_winter_park import fetch_bottineau_winter_park_events
from adapters.downtown_minot import fetch_downtown_minot_events
from adapters.fss_facilities import fetch_fss_facilities_live
from adapters.mouse_river_players import fetch_mouse_river_players_events
from adapters.mrpc import fetch_mrpc_events
from adapters.msu_beavers import fetch_msu_events
from adapters.msu_campus import fetch_msu_campus_events
from adapters.nd_state_fair import fetch_nd_state_fair_events
from adapters.northern_sentry import fetch_northern_sentry_events
from adapters.tribe_events import fetch_tribe_events
from adapters.whofi_library import fetch_library_events
from adapters.ymca_minot import fetch_ymca_events
from ics_export import build_ics
from models import MINOT_TZ, VALID_CATEGORIES, deduplicate_and_filter

OUT_DIR = REPO_ROOT / "site" / "data"
EVENTS_JSON_PATH = OUT_DIR / "events.json"
MAX_EVENTS_PER_SOURCE = 400
MAX_TOTAL_EVENTS = 1500

SOURCES: List[Dict[str, Any]] = [
    {
        "id": "5fss",
        "name": "5th FSS (Minot AFB)",
        "scope": "on-base",
        "url": "https://5thforcesupport.com/events/",
        "fetcher": lambda: fetch_tribe_events(
            source_id="5fss",
            source_name="5th FSS (Minot AFB)",
            base_url="https://5thforcesupport.com",
            source_page_url="https://5thforcesupport.com/events/",
            force_scope="on-base",
        ),
    },
    {
        "id": "fss-facilities",
        "name": "5th FSS Bowling & Golf (Live)",
        "scope": "mixed",
        "url": "https://5thforcesupport.com/bowling/",
        "fetcher": None,
    },
    {
        "id": "mrpc",
        "name": "Minot Rifle & Pistol Club",
        "scope": "off-base",
        "url": "http://www.minotrifleandpistol.com/calendar.html",
        "fetcher": fetch_mrpc_events,
    },
    {
        "id": "visit-minot",
        "name": "Visit Minot",
        "scope": "off-base",
        "url": "https://visitminot.org/",
        "fetcher": lambda: fetch_tribe_events(
            source_id="visit-minot",
            source_name="Visit Minot",
            base_url="https://visitminot.org",
            source_page_url="https://visitminot.org/",
        ),
    },
    {
        "id": "minot-parks",
        "name": "Minot Park District",
        "scope": "off-base",
        "url": "https://minotparks.com/events/",
        "fetcher": lambda: fetch_tribe_events(
            source_id="minot-parks",
            source_name="Minot Park District",
            base_url="https://minotparks.com",
            source_page_url="https://minotparks.com/events/",
            force_scope="off-base",
        ),
    },
    {
        "id": "minot-library",
        "name": "Minot Public Library",
        "scope": "off-base",
        "url": "https://www.minotlibrary.org/calendar/",
        "fetcher": fetch_library_events,
    },
    {
        "id": "msu-beavers",
        "name": "Minot State Beavers",
        "scope": "off-base",
        "url": "https://msubeavers.com/calendar",
        "fetcher": fetch_msu_events,
    },
    {
        "id": "msu-campus",
        "name": "Minot State Arts & Campus",
        "scope": "off-base",
        "url": "https://www.minotstateu.edu/calendar/",
        "fetcher": fetch_msu_campus_events,
    },
    {
        "id": "mouse-river-players",
        "name": "Mouse River Players",
        "scope": "off-base",
        "url": "https://mouseriverplayers.com/mrp-calendar/",
        "fetcher": fetch_mouse_river_players_events,
    },
    {
        "id": "bottineau-winter-park",
        "name": "Bottineau Winter Park",
        "scope": "off-base",
        "url": "https://skibwp.com/events/",
        "fetcher": fetch_bottineau_winter_park_events,
    },
    {
        "id": "northern-sentry",
        "name": "Northern Sentry",
        "scope": "mixed",
        "url": "https://northernsentry.com/events/",
        "fetcher": fetch_northern_sentry_events,
    },
    {
        "id": "nd-state-fair",
        "name": "ND State Fair Center",
        "scope": "off-base",
        "url": "https://ndstatefair.com/events/",
        "fetcher": fetch_nd_state_fair_events,
    },
    {
        "id": "downtown-minot",
        "name": "Downtown Minot",
        "scope": "off-base",
        "url": "https://downtownminot.com/events/",
        "fetcher": fetch_downtown_minot_events,
    },
    {
        "id": "ymca-minot",
        "name": "Minot Family YMCA",
        "scope": "off-base",
        "url": "https://www.ymcaminot.org/events",
        "fetcher": fetch_ymca_events,
    },
]


def load_previous_data() -> tuple:
    by_source: Dict[str, List[Dict[str, Any]]] = {}
    prev_facilities: Dict[str, Any] = {}
    if not EVENTS_JSON_PATH.exists():
        return by_source, prev_facilities
    try:
        prev = json.loads(EVENTS_JSON_PATH.read_text(encoding="utf-8"))
        prev_facilities = prev.get("facilities") or {}
        for ev in prev.get("events", []):
            sid = ev.get("source_id")
            if sid:
                by_source.setdefault(sid, []).append(ev)
    except Exception:
        pass
    return by_source, prev_facilities


def run_sync() -> int:
    now = datetime.now(MINOT_TZ)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cached_by_source, facilities_meta = load_previous_data()

    all_raw_events: List[Dict[str, Any]] = []
    source_statuses: List[Dict[str, Any]] = []

    print(f"Starting Minot Events Hub sync at {now.isoformat()}")

    for src in SOURCES:
        sid = src["id"]
        sname = src["name"]
        fetcher: Callable[[], List[Dict[str, Any]]] = src["fetcher"]
        t0 = time.monotonic()
        try:
            if sid == "fss-facilities":
                fetched_raw, live_fac = fetch_fss_facilities_live()
                fetched = fetched_raw[:MAX_EVENTS_PER_SOURCE]
                facilities_meta = live_fac
            else:
                fetched = fetcher()[:MAX_EVENTS_PER_SOURCE]
            elapsed = round(time.monotonic() - t0, 2)
            all_raw_events.extend(fetched)
            status_entry = {
                "id": sid,
                "name": sname,
                "scope": src["scope"],
                "url": src["url"],
                "status": "ok",
                "raw_count": len(fetched),
                "duration_sec": elapsed,
                "error": None,
                "last_synced": now.isoformat(),
            }
            print(f"  [OK]   {sname:<28} {len(fetched):>4} events ({elapsed:.2f}s)")
        except Exception as exc:
            elapsed = round(time.monotonic() - t0, 2)
            fallback = cached_by_source.get(sid, [])
            all_raw_events.extend(fallback)
            status_entry = {
                "id": sid,
                "name": sname,
                "scope": src["scope"],
                "url": src["url"],
                "status": "cached" if fallback else "error",
                "raw_count": len(fallback),
                "duration_sec": elapsed,
                "error": str(exc)[:180],
                "last_synced": now.isoformat(),
            }
            print(f"  [WARN] {sname:<28} failed ({exc}); kept {len(fallback)} cached")
        source_statuses.append(status_entry)

    final_events = deduplicate_and_filter(all_raw_events, now=now, days_ahead=120)[:MAX_TOTAL_EVENTS]

    # Update final post-dedup counts per source
    counts_by_source: Dict[str, int] = {}
    for ev in final_events:
        counts_by_source[ev["source_id"]] = counts_by_source.get(ev["source_id"], 0) + 1
    for s in source_statuses:
        s["active_count"] = counts_by_source.get(s["id"], 0)

    on_base_events = [e for e in final_events if e["scope"] == "on-base"]
    off_base_events = [e for e in final_events if e["scope"] == "off-base"]
    shooting_events = [e for e in final_events if "Shooting Sports" in e.get("categories", [])]

    payload = {
        "generated_at": now.isoformat(),
        "timezone": "America/Chicago",
        "window_days": 120,
        "categories": VALID_CATEGORIES,
        "counts": {
            "total": len(final_events),
            "on_base": len(on_base_events),
            "off_base": len(off_base_events),
            "shooting_sports": len(shooting_events),
        },
        "facilities": facilities_meta,
        "sources": source_statuses,
        "events": final_events,
    }

    EVENTS_JSON_PATH.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # Export subscribeable .ics calendar feeds
    (OUT_DIR / "minot-events.ics").write_text(
        build_ics(final_events, "Minot AFB & Community Events"),
        encoding="utf-8",
    )
    (OUT_DIR / "on-base.ics").write_text(
        build_ics(on_base_events, "Minot AFB (On-Base) Events"),
        encoding="utf-8",
    )
    (OUT_DIR / "shooting-sports.ics").write_text(
        build_ics(shooting_events, "Minot Shooting Sports & MRPC Matches"),
        encoding="utf-8",
    )

    print(
        f"\nSync complete: {len(final_events)} total upcoming events "
        f"({len(on_base_events)} on-base, {len(off_base_events)} off-base, "
        f"{len(shooting_events)} shooting sports)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(run_sync())
