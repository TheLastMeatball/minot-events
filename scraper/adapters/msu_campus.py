"""Minot State University Campus Arts, Music & Community Events adapter.

Pulls from MSU's public CalendarWiz iCal feed and filters out internal academic
registrar/enrollment deadlines so public concerts, symphony shows, plays,
recitals, gallery exhibits, and campus community events shine cleanly.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Any, Dict, List

from http_utils import fetch_text
from ics_parser import parse_ics_events
from models import MINOT_TZ, make_event

MSU_CAMPUS_ICS = "https://www.calendarwiz.com/CalendarWiz_iCal.php?crd=minotstateuniversity"
MSU_CAMPUS_URL = "https://www.minotstateu.edu/calendar/"

# Skip internal student registration, scholarship windows, campus-only admin,
# and athletics games (already covered cleanly by the msu-beavers adapter).
SKIP_ACADEMIC_PATTERNS = [
    re.compile(r"\blast day to\b|\bfirst (?:full )?day of\b", re.I),
    re.compile(r"\bregistration\b|\bwithdraw\b|\bdrop/add\b|\badd/drop\b|\brefund\b", re.I),
    re.compile(r"\bgrade[sd]?\b|\bmidterm\b|\bfinals?\s+week\b|\bfinal\s+exam", re.I),
    re.compile(r"\bno classes\b|\buniversity closed\b|\boffices closed\b|\bspring break\b|\beaster break\b", re.I),
    re.compile(r"\bdeadline\b|\bapplication due\b|\bfafsa\b|\btuition\b|\bpayment due\b|\bscholarship\b", re.I),
    re.compile(r"\bassessment day\b|\bclasses begin\b|\bclasses end\b|\bcommencement rehearsal\b", re.I),
    re.compile(r"\bfaculty senate\b|\bstaff senate\b|\bsga meeting\b|\bfunding meeting\b", re.I),
    re.compile(r"\bprospective student\b|\bsoup tuesday\b|\bmeet minot state\b", re.I),
    re.compile(r"\bvs\.?\s+", re.I),
]


def fetch_msu_campus_events(days_ahead: int = 120) -> List[Dict[str, Any]]:
    now = datetime.now(MINOT_TZ)
    w_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    w_end = w_start + timedelta(days=days_ahead)

    ics_text = fetch_text(MSU_CAMPUS_ICS, timeout=20)
    raw_items = parse_ics_events(ics_text, window_start=w_start, window_end=w_end)

    events: List[Dict[str, Any]] = []
    for item in raw_items:
        title = (item.get("summary") or "").strip()
        if not title:
            continue
        if any(pat.search(title) for pat in SKIP_ACADEMIC_PATTERNS):
            continue

        loc = (item.get("location") or "").strip()
        venue = loc if loc else "Minot State University"
        address = "500 University Ave W, Minot, ND" if "minot" not in venue.lower() else ""

        ev = make_event(
            source_id="msu-campus",
            source_name="Minot State Arts & Campus",
            source_url=MSU_CAMPUS_URL,
            title=title,
            start=item["start"],
            end=item.get("end"),
            all_day=bool(item.get("all_day")),
            venue=venue,
            address=address,
            description=item.get("description") or "Campus performance, exhibit, or community event at Minot State University.",
            url=item.get("url") or MSU_CAMPUS_URL,
            source_event_id=item.get("uid", ""),
            force_scope="off-base",
        )
        if ev:
            events.append(ev)

    return events
