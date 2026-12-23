"""Northern Sentry (Minot AFB & Minot community newspaper) adapter via JSON-LD."""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List

from http_utils import fetch_text
from models import make_event

NORTHERN_SENTRY_URL = "https://northernsentry.com/events/"


def fetch_northern_sentry_events() -> List[Dict[str, Any]]:
    html_text = fetch_text(NORTHERN_SENTRY_URL, timeout=20)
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
            if not isinstance(obj, dict):
                continue
            if obj.get("@type") != "Event":
                continue

            loc = obj.get("location") or {}
            venue_name = ""
            address = ""
            if isinstance(loc, dict):
                venue_name = loc.get("name") or ""
                addr = loc.get("address")
                if isinstance(addr, str):
                    address = addr
                elif isinstance(addr, dict):
                    address = ", ".join(
                        str(addr.get(k) or "")
                        for k in ("streetAddress", "addressLocality", "addressRegion")
                        if addr.get(k)
                    )

            img = obj.get("image")
            image_url = img if isinstance(img, str) else (img.get("url", "") if isinstance(img, dict) else "")

            offers = obj.get("offers")
            cost = ""
            if isinstance(offers, dict):
                price = offers.get("price")
                if price is not None and str(price).strip() != "":
                    cost = "Free" if str(price).strip() in ("0", "0.00") else f"${price}"

            start_val = obj.get("startDate") or ""
            all_day = bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(start_val).strip()))

            ev = make_event(
                source_id="northern-sentry",
                source_name="Northern Sentry",
                source_url=NORTHERN_SENTRY_URL,
                title=obj.get("name", ""),
                start=start_val,
                end=obj.get("endDate"),
                all_day=all_day,
                venue=venue_name,
                address=address,
                description=obj.get("description") or "",
                url=obj.get("url") or NORTHERN_SENTRY_URL,
                image=image_url,
                cost=cost,
                source_event_id=str(obj.get("url") or obj.get("name", "")),
            )
            if ev:
                events.append(ev)

    return events
