"""Bottineau Winter Park events adapter (Turtle Mountains skiing, tubing & live music)."""

from __future__ import annotations

import re
from datetime import datetime
from html import unescape
from typing import Any, Dict, List, Optional, Tuple

from http_utils import fetch_text
from models import MINOT_TZ, make_event

BWP_EVENTS_URL = "https://skibwp.com/events/"


def _parse_bwp_date(date_text: str, now: datetime) -> Tuple[Optional[datetime], Optional[datetime], bool]:
    clean = re.sub(r"\s+", " ", unescape(date_text)).strip()
    m = re.search(
        r"(January|February|March|April|May|June|July|August|September|October|November|December)"
        r"\s+(\d{1,2})(?:,?\s*(20\d{2}))?",
        clean,
        re.I,
    )
    if not m:
        return None, None, True
    mon, day_str, yr_str = m.groups()
    year = int(yr_str) if yr_str else now.year

    # Parse base date
    try:
        base = datetime.strptime(f"{mon} {day_str} {year}", "%B %d %Y").replace(tzinfo=MINOT_TZ)
    except ValueError:
        return None, None, True

    # If no explicit year and date is >30 days in the past, assume next year (e.g. Jan/Feb seen in Dec)
    if not yr_str and (now.date() - base.date()).days > 30:
        base = base.replace(year=year + 1)

    # Check for time range like "8:30 - 11:30" or "5:00 pm - 8:00 pm"
    tm = re.search(
        r"(\d{1,2})(?::(\d{2}))?\s*([ap]m)?\s*[-–]\s*(\d{1,2})(?::(\d{2}))?\s*([ap]m)?",
        clean,
        re.I,
    )
    if tm:
        sh, smin, sampm, eh, emin, eampm = tm.groups()
        sh_i = int(sh)
        smin_i = int(smin or 0)
        eh_i = int(eh)
        emin_i = int(emin or 0)
        # Infer PM for evening events if am/pm omitted
        if sampm:
            if sampm.lower() == "pm" and sh_i < 12:
                sh_i += 12
            elif sampm.lower() == "am" and sh_i == 12:
                sh_i = 0
        elif sh_i <= 11 and ("music" in clean.lower() or sh_i >= 5):
            sh_i += 12
        if eampm:
            if eampm.lower() == "pm" and eh_i < 12:
                eh_i += 12
            elif eampm.lower() == "am" and eh_i == 12:
                eh_i = 0
        elif eh_i <= 11 and sh_i >= 12:
            eh_i += 12
        start_dt = base.replace(hour=sh_i % 24, minute=smin_i)
        end_dt = base.replace(hour=eh_i % 24, minute=emin_i)
        if end_dt <= start_dt:
            end_dt = None
        return start_dt, end_dt, False

    return base, None, True


def fetch_bottineau_winter_park_events() -> List[Dict[str, Any]]:
    now = datetime.now(MINOT_TZ)
    html_text = fetch_text(BWP_EVENTS_URL, timeout=20)
    events: List[Dict[str, Any]] = []

    articles = re.findall(r'<article[^>]+class="[^"]*bwp-ev[^"]*"[^>]*>(.*?)</article>', html_text, re.I | re.S)
    for art in articles:
        title_m = re.search(r"<h[23][^>]*>(.*?)</h[23]>", art, re.I | re.S)
        date_m = re.search(r'class="bwp-ev-date"[^>]*>(.*?)</p>', art, re.I | re.S)
        if not title_m or not date_m:
            continue

        title = unescape(re.sub(r"<[^>]+>", "", title_m.group(1))).strip()
        date_raw = re.sub(r"<[^>]+>", " ", date_m.group(1))
        sdt, edt, all_day = _parse_bwp_date(date_raw, now)
        if not sdt:
            continue

        desc_m = re.search(r'class="bwp-ev-text"[^>]*>(.*?)</div>', art, re.I | re.S)
        desc = unescape(re.sub(r"<[^>]+>", " ", desc_m.group(1))).strip() if desc_m else ""
        img_m = re.search(r'<img[^>]+src="([^"]+)"', art, re.I)
        img = img_m.group(1) if img_m else ""
        cost = "Free" if "no cover" in desc.lower() or "free" in desc.lower() else ""

        ev = make_event(
            source_id="bottineau-winter-park",
            source_name="Bottineau Winter Park",
            source_url=BWP_EVENTS_URL,
            title=f"{title} (Bottineau Winter Park)" if "bottineau" not in title.lower() else title,
            start=sdt,
            end=edt,
            all_day=all_day,
            venue="Bottineau Winter Park",
            address="1 Winter Park Rd, Bottineau, ND",
            description=desc or "Winter skiing, tubing, or live music event at Bottineau Winter Park.",
            url=BWP_EVENTS_URL,
            image=img,
            cost=cost,
            raw_categories=["Outdoors & Rec"],
            source_event_id=f"{sdt.strftime('%Y%m%d')}-{title[:30]}",
            force_scope="off-base",
        )
        if ev:
            events.append(ev)

    return events
