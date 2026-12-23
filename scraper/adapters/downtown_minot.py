"""Downtown Minot Business & Professional Association events adapter."""

from __future__ import annotations

import re
from datetime import datetime
from html import unescape
from typing import Any, Dict, List

from http_utils import fetch_text
from models import MINOT_TZ, make_event

DOWNTOWN_URL = "https://downtownminot.com/events/"


def _parse_downtown_date(text: str):
    clean = re.sub(r"\s+", " ", unescape(text)).strip()
    # Try formats like "January 17, 2027 5:00 pm" or "December 27, 2026"
    m = re.search(
        r"(January|February|March|April|May|June|July|August|September|October|November|December)"
        r"\s+(\d{1,2}),?\s+(20\d{2})(?:\s*(?:at|@)?\s*(\d{1,2}:\d{2}\s*[ap]m))?",
        clean,
        re.I,
    )
    if not m:
        return None, True
    mon, day, yr, tm = m.groups()
    if tm:
        tm_clean = re.sub(r"\s+", " ", tm.upper().strip())
        try:
            dt = datetime.strptime(f"{mon} {day} {yr} {tm_clean}", "%B %d %Y %I:%M %p").replace(tzinfo=MINOT_TZ)
            return dt, False
        except ValueError:
            pass
    try:
        dt = datetime.strptime(f"{mon} {day} {yr}", "%B %d %Y").replace(tzinfo=MINOT_TZ)
        return dt, True
    except ValueError:
        return None, True


def fetch_downtown_minot_events() -> List[Dict[str, Any]]:
    html_text = fetch_text(DOWNTOWN_URL, timeout=20)
    events: List[Dict[str, Any]] = []

    # Look for Elementor event cards linking to downtownminot.com/<slug>/ with Starts/Ends metadata
    card_pattern = re.compile(
        r'<h[23][^>]*>\s*<a[^>]+href="(https://downtownminot\.com/[^"]+)"[^>]*>(.*?)</a>\s*</h[23]>(.{0,2200}?)(?=<h[23][^>]*>\s*<a|</section>|$)',
        re.I | re.S,
    )
    for link, raw_title, snippet in card_pattern.findall(html_text):
        title = unescape(re.sub(r"<[^>]+>", "", raw_title)).strip()
        if not title or "submit your next event" in title.lower():
            continue
        plain_snip = re.sub(r"<[^>]+>", " ", snippet)
        sdt, all_day = _parse_downtown_date(plain_snip)
        if not sdt:
            continue

        ev = make_event(
            source_id="downtown-minot",
            source_name="Downtown Minot",
            source_url=DOWNTOWN_URL,
            title=title,
            start=sdt,
            all_day=all_day,
            venue="Downtown Minot",
            address="Downtown Minot, ND",
            description="Featured community event in Downtown Minot.",
            url=link,
            raw_categories=["Community & Fair"],
            source_event_id=link,
            force_scope="off-base",
        )
        if ev:
            events.append(ev)

    return events
