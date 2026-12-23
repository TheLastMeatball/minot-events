"""WordPress The Events Calendar (Tribe) REST API adapter.

Powers:
  - 5th Force Support Squadron (Minot AFB) — https://5thforcesupport.com
  - Visit Minot — https://visitminot.org
  - Minot Park District — https://minotparks.com
"""

from __future__ import annotations

import urllib.parse
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from http_utils import fetch_json
from models import MINOT_TZ, make_event


def fetch_tribe_events(
    *,
    source_id: str,
    source_name: str,
    base_url: str,
    source_page_url: str,
    force_scope: Optional[str] = None,
    days_ahead: int = 120,
    max_pages: int = 6,
) -> List[Dict[str, Any]]:
    now = datetime.now(MINOT_TZ)
    start_str = now.strftime("%Y-%m-%d 00:00:00")
    end_str = (now + timedelta(days=days_ahead)).strftime("%Y-%m-%d 23:59:59")

    events: List[Dict[str, Any]] = []
    for page in range(1, max_pages + 1):
        params = urllib.parse.urlencode({
            "per_page": 50,
            "page": page,
            "start_date": start_str,
            "end_date": end_str,
            "status": "publish",
        })
        api_url = f"{base_url.rstrip('/')}/wp-json/tribe/events/v1/events?{params}"
        payload = fetch_json(api_url)
        raw_list = payload.get("events", [])
        if not raw_list:
            break

        for item in raw_list:
            venue_obj = item.get("venue")
            venue_name = ""
            address = ""
            if isinstance(venue_obj, dict):
                venue_name = venue_obj.get("venue") or ""
                addr_parts = [
                    venue_obj.get("address") or "",
                    venue_obj.get("city") or "",
                    venue_obj.get("stateprovince") or venue_obj.get("state") or "",
                ]
                address = ", ".join(p for p in addr_parts if p)

            image_url = ""
            img_obj = item.get("image")
            if isinstance(img_obj, dict):
                sizes = img_obj.get("sizes") or {}
                medium = sizes.get("medium_large") or sizes.get("medium") or {}
                image_url = medium.get("url") or img_obj.get("url") or ""

            raw_cats = [
                c.get("name", "")
                for c in (item.get("categories") or [])
                if isinstance(c, dict) and c.get("name")
            ]

            ev = make_event(
                source_id=source_id,
                source_name=source_name,
                source_url=source_page_url,
                title=item.get("title", ""),
                start=item.get("start_date"),
                end=item.get("end_date"),
                all_day=bool(item.get("all_day")),
                venue=venue_name,
                address=address,
                description=item.get("excerpt") or item.get("description") or "",
                url=item.get("url") or source_page_url,
                image=image_url,
                cost=item.get("cost") or "",
                raw_categories=raw_cats,
                source_event_id=str(item.get("id", "")),
                force_scope=force_scope,
            )
            if ev:
                events.append(ev)

        total_pages = int(payload.get("total_pages") or 1)
        if page >= total_pages:
            break

    return events
