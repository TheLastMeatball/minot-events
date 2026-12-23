"""Minot State University (MSU Beavers) Athletics adapter via Sidearm ICS feed.

Filters to home games/events hosted in Minot so the hub stays locally relevant.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, List

from http_utils import fetch_text
from ics_parser import parse_ics_events
from models import MINOT_TZ, make_event

MSU_ICS_URL = "https://msubeavers.com/calendar.ashx/calendar.ics"
MSU_CAL_URL = "https://msubeavers.com/calendar"


def fetch_msu_events(days_ahead: int = 120) -> List[Dict[str, Any]]:
    now = datetime.now(MINOT_TZ)
    w_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    w_end = w_start + timedelta(days=days_ahead)

    ics_text = fetch_text(MSU_ICS_URL, timeout=20)
    raw_items = parse_ics_events(ics_text, window_start=w_start, window_end=w_end)

    events: List[Dict[str, Any]] = []
    for item in raw_items:
        title = (item.get("summary") or "").strip()
        loc = (item.get("location") or "").strip()
        desc = (item.get("description") or "").strip()

        # Keep only home games / events actually hosted in Minot (if an explicit non-Minot
        # location is present, exclude away/neutral-site tournaments even when title has "vs")
        loc_low = loc.lower()
        hay = f"{title} {loc}".lower()
        local_venues = ("minot", "msu dome", "herb parker", "maysa arena", "corbett field", "all seasons arena", "air-supported dome")
        if loc_low and not any(v in loc_low for v in local_venues):
            continue
        is_home = (
            any(v in hay for v in local_venues)
            or " vs " in f" {title.lower()} "
            or " vs. " in f" {title.lower()} "
        )
        if not is_home:
            continue

        ev = make_event(
            source_id="msu-beavers",
            source_name="Minot State Beavers",
            source_url=MSU_CAL_URL,
            title=title,
            start=item["start"],
            end=item.get("end"),
            all_day=bool(item.get("all_day")),
            venue=loc or "Minot State University",
            address="500 University Ave W, Minot, ND" if "minot" not in loc_low else "",
            description=desc or "Minot State University Beavers home athletic event.",
            url=item.get("url") or MSU_CAL_URL,
            raw_categories=["Sports"],
            source_event_id=item.get("uid", ""),
            force_scope="off-base",
        )
        if ev:
            events.append(ev)

    return events
