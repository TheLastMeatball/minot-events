"""North Dakota State Fair & State Fair Center adapter.

Reads EventON structured attributes / JSON-LD from https://ndstatefair.com/events/
and supplements with WordPress event REST/RSS items when dates are available.
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from html import unescape
from typing import Any, Dict, List
from xml.etree import ElementTree as ET

from http_utils import fetch_text
from models import MINOT_TZ, make_event

NDSF_EVENTS_URL = "https://ndstatefair.com/events/"
NDSF_RSS_URL = "https://ndstatefair.com/events/feed/"


def fetch_nd_state_fair_events() -> List[Dict[str, Any]]:
    events: List[Dict[str, Any]] = []
    html_text = fetch_text(NDSF_EVENTS_URL, timeout=20)

    # 1. EventON embeds schema.org JSON-LD blocks or data-time unix timestamps per event
    for raw_ld in re.findall(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        html_text,
        flags=re.I | re.S,
    ):
        try:
            obj = json.loads(raw_ld.strip())
        except Exception:
            continue
        candidates = obj if isinstance(obj, list) else (obj.get("@graph", [obj]) if isinstance(obj, dict) else [])
        for item in candidates:
            if not isinstance(item, dict) or item.get("@type") != "Event":
                continue
            ev = make_event(
                source_id="nd-state-fair",
                source_name="ND State Fair Center",
                source_url=NDSF_EVENTS_URL,
                title=item.get("name", ""),
                start=item.get("startDate"),
                end=item.get("endDate"),
                venue="ND State Fair Center",
                address="2005 Burdick Expy E, Minot, ND",
                description=item.get("description") or "",
                url=item.get("url") or NDSF_EVENTS_URL,
                raw_categories=["Community & Fair"],
                source_event_id=str(item.get("url") or item.get("name", "")),
                force_scope="off-base",
            )
            if ev:
                events.append(ev)

    # 2. EventON HTML event blocks with data-time="start-end" unix timestamps
    if not events:
        blocks = re.split(r'(?=<div[^>]+class="[^"]*eventon_list_event)', html_text)
        for blk in blocks[1:]:
            time_m = re.search(r'data-time="(\d+)-(\d+)"', blk)
            title_m = re.search(r'evcal_event_title[^>]*>(.*?)<', blk, re.I | re.S)
            if not time_m or not title_m:
                continue
            try:
                sdt = datetime.fromtimestamp(int(time_m.group(1)), tz=MINOT_TZ)
                edt = datetime.fromtimestamp(int(time_m.group(2)), tz=MINOT_TZ)
            except Exception:
                continue
            link_m = re.search(r'href="(https://ndstatefair\.com/[^"]+)"', blk)
            desc_m = re.search(r'evcal_event_subtitle[^>]*>(.*?)<', blk, re.I | re.S)
            ev = make_event(
                source_id="nd-state-fair",
                source_name="ND State Fair Center",
                source_url=NDSF_EVENTS_URL,
                title=unescape(title_m.group(1)),
                start=sdt,
                end=edt,
                venue="ND State Fair Center",
                address="2005 Burdick Expy E, Minot, ND",
                description=unescape(desc_m.group(1)) if desc_m else "Event at the North Dakota State Fairgrounds.",
                url=link_m.group(1) if link_m else NDSF_EVENTS_URL,
                raw_categories=["Community & Fair"],
                source_event_id=f"{time_m.group(1)}-{title_m.group(1)[:30]}",
                force_scope="off-base",
            )
            if ev:
                events.append(ev)

    # 3. Fallback: scan RSS items that contain explicit dates in description/title
    if not events:
        try:
            rss_xml = fetch_text(NDSF_RSS_URL, timeout=15)
            root = ET.fromstring(rss_xml)
            for item in root.findall(".//item"):
                title = (item.findtext("title") or "").strip()
                link = (item.findtext("link") or NDSF_EVENTS_URL).strip()
                desc = (item.findtext("description") or "").strip()
                m = re.search(
                    r"\b(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
                    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
                    r"\s+(\d{1,2}),?\s+(20\d{2})\b",
                    f"{title} {desc}",
                )
                if not m:
                    continue
                mon_str, day_str, yr_str = m.groups()
                parsed = None
                for fmt in ("%B %d %Y", "%b %d %Y"):
                    try:
                        parsed = datetime.strptime(f"{mon_str} {day_str} {yr_str}", fmt).replace(tzinfo=MINOT_TZ)
                        break
                    except ValueError:
                        pass
                if not parsed:
                    continue
                ev = make_event(
                    source_id="nd-state-fair",
                    source_name="ND State Fair Center",
                    source_url=NDSF_EVENTS_URL,
                    title=title,
                    start=parsed,
                    all_day=True,
                    venue="ND State Fair Center",
                    address="2005 Burdick Expy E, Minot, ND",
                    description=desc,
                    url=link,
                    raw_categories=["Community & Fair", "Arts & Music"],
                    source_event_id=link,
                    force_scope="off-base",
                )
                if ev:
                    events.append(ev)
        except Exception:
            pass

    return events
