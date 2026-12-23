"""Minot Public Library adapter via WhoFi FullCalendar JSON endpoint."""

from __future__ import annotations

import re
import urllib.parse
from datetime import datetime, timedelta
from typing import Any, Dict, List

from http_utils import fetch_json
from models import MINOT_TZ, make_event

WHOFI_API_BASE = "https://minot-nd.whofi.com/calendar/fetch_calendar_events"
LIBRARY_CAL_URL = "https://www.minotlibrary.org/calendar/"
TIME_PREFIX_RE = re.compile(r"^\s*\d{1,2}(?::\d{2})?\s*[ap]m?\s*\|\s*", re.I)


def fetch_library_events(days_ahead: int = 45) -> List[Dict[str, Any]]:
    now = datetime.now(MINOT_TZ)
    start_str = now.strftime("%Y-%m-%d")
    end_str = (now + timedelta(days=days_ahead)).strftime("%Y-%m-%d")

    params = urllib.parse.urlencode({
        "start": start_str,
        "end": end_str,
        "locationid": "",
        "categoryid": "",
        "audienceid": "",
        "ageid": "",
    })
    url = f"{WHOFI_API_BASE}?{params}"
    data = fetch_json(url, timeout=20)
    if not isinstance(data, list):
        return []

    events: List[Dict[str, Any]] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        raw_title = (item.get("title") or "").strip()
        if not raw_title or "mpl closed" in raw_title.lower():
            continue
        clean_title = TIME_PREFIX_RE.sub("", raw_title).strip()

        ev_id = str(item.get("id") or "")
        ev_url = item.get("url") or (
            f"https://minot-nd.whofi.com/calendar/event/{ev_id}" if ev_id else LIBRARY_CAL_URL
        )
        if ev_url.startswith("/"):
            ev_url = "https://minot-nd.whofi.com" + ev_url

        ev = make_event(
            source_id="minot-library",
            source_name="Minot Public Library",
            source_url=LIBRARY_CAL_URL,
            title=clean_title,
            start=item.get("start"),
            end=item.get("end"),
            all_day=bool(item.get("allDay")),
            venue=item.get("room") or "Minot Public Library",
            address="516 2nd Ave SW, Minot, ND",
            description=item.get("description") or "Free program at the Minot Public Library.",
            url=ev_url,
            cost="Free",
            raw_categories=["Family & Kids", "Free"],
            source_event_id=ev_id,
            force_scope="off-base",
        )
        if ev:
            events.append(ev)

    return events
