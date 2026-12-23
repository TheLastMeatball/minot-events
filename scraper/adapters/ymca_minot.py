"""Minot Family YMCA events adapter via schema.org/Event JSON-LD on ymcaminot.org/events."""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List

from http_utils import fetch_text
from models import make_event

YMCA_EVENTS_URL = "https://www.ymcaminot.org/events"


def fetch_ymca_events() -> List[Dict[str, Any]]:
    html_text = fetch_text(YMCA_EVENTS_URL, timeout=20, max_bytes=2_000_000)
    blocks = re.findall(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        html_text,
        flags=re.I | re.S,
    )

    events: List[Dict[str, Any]] = []
    for raw_block in blocks:
        try:
            data = json.loads(raw_block.strip())
        except Exception:
            continue

        items = data if isinstance(data, list) else [data]
        for obj in items:
            if not isinstance(obj, dict) or obj.get("@type") != "Event":
                continue

            loc = obj.get("location") or {}
            venue_name = "Minot Family YMCA"
            address = "3515 16th St SW, Minot, ND"
            if isinstance(loc, dict):
                if loc.get("name"):
                    venue_name = str(loc["name"])
                addr = loc.get("address")
                if isinstance(addr, str) and addr.strip():
                    address = addr.strip()
                elif isinstance(addr, dict):
                    parts = [
                        str(addr.get(k) or "")
                        for k in ("streetAddress", "addressLocality", "addressRegion")
                        if addr.get(k)
                    ]
                    if parts:
                        address = ", ".join(parts)

            img = obj.get("image")
            image_url = img if isinstance(img, str) else (img[0] if isinstance(img, list) and img else "")

            desc = obj.get("description") or ""
            cost = "Free" if "free" in desc.lower() else ""

            ev = make_event(
                source_id="ymca-minot",
                source_name="Minot Family YMCA",
                source_url=YMCA_EVENTS_URL,
                title=obj.get("name", ""),
                start=obj.get("startDate"),
                end=obj.get("endDate"),
                venue=venue_name,
                address=address,
                description=desc,
                url=obj.get("url") or YMCA_EVENTS_URL,
                image=image_url,
                cost=cost,
                raw_categories=["Outdoors & Rec", "Family & Kids"],
                source_event_id=str(obj.get("url") or obj.get("name", "")),
                force_scope="off-base",
            )
            if ev:
                events.append(ev)

    return events
