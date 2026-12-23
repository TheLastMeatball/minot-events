"""Mouse River Players Community Theatre adapter via public Google Calendar ICS.

Filters out internal rehearsals, set builds, and board meetings so public plays,
musicals, and open auditions shine cleanly.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Any, Dict, List

from http_utils import fetch_text
from ics_parser import parse_ics_events
from models import MINOT_TZ, make_event

MRP_ICS_URL = (
    "https://calendar.google.com/calendar/ical/"
    "mouseriverplayers1%40gmail.com/public/basic.ics"
)
MRP_PAGE_URL = "https://mouseriverplayers.com/mrp-calendar/"

SKIP_INTERNAL_PATTERNS = [
    re.compile(r"\brehearsal\b", re.I),
    re.compile(r"\bboard\s+meeting\b", re.I),
    re.compile(r"\bset\s+build\b|\bstrike\b|\bload\s+in\b|\btech\s+week\b|\bdark\b", re.I),
    re.compile(r"\bcommittee\b|\bclean\s*up\b|\brental\b|\bprivate\b", re.I),
]


def fetch_mouse_river_players_events(days_ahead: int = 120) -> List[Dict[str, Any]]:
    now = datetime.now(MINOT_TZ)
    w_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    w_end = w_start + timedelta(days=days_ahead)

    ics_text = fetch_text(MRP_ICS_URL, timeout=20)
    raw_items = parse_ics_events(ics_text, window_start=w_start, window_end=w_end)

    events: List[Dict[str, Any]] = []
    for item in raw_items:
        title = (item.get("summary") or "").strip()
        if not title:
            continue
        if any(pat.search(title) for pat in SKIP_INTERNAL_PATTERNS):
            continue

        loc = (item.get("location") or "").strip()
        venue = loc if loc else "Arlene Theater (Mouse River Players)"
        address = "115 1st St SE, Minot, ND" if "minot" not in venue.lower() else ""

        ev = make_event(
            source_id="mouse-river-players",
            source_name="Mouse River Players",
            source_url=MRP_PAGE_URL,
            title=title,
            start=item["start"],
            end=item.get("end"),
            all_day=bool(item.get("all_day")),
            venue=venue,
            address=address,
            description=item.get("description") or "Live community theater performance or audition at Mouse River Players in Downtown Minot.",
            url=item.get("url") or MRP_PAGE_URL,
            raw_categories=["Arts & Music"],
            source_event_id=item.get("uid", ""),
            force_scope="off-base",
        )
        if ev:
            events.append(ev)

    return events
