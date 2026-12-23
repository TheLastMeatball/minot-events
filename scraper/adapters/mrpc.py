"""Minot Rifle & Pistol Club (MRPC) adapter via public Google Calendar ICS feed."""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Any, Dict, List

from http_utils import fetch_text
from ics_parser import parse_ics_events
from models import MINOT_TZ, make_event

MRPC_ICS_URL = (
    "https://calendar.google.com/calendar/ical/"
    "minotrifleandpistol%40gmail.com/public/basic.ics"
)
MRPC_PAGE_URL = "http://www.minotrifleandpistol.com/calendar.html"

# Filter out private bookings, routine daily open-hours, and internal meetings so
# competitions, matches, shoots, leagues, youth marksmanship, and classes shine cleanly.
SKIP_PATTERNS = [
    re.compile(r"\bprivate\s+event\b", re.I),
    re.compile(r"\bbci\s*[-–]", re.I),
    re.compile(r"^(?:indoor|outdoor)\s+range\s+open$", re.I),
    re.compile(r"^range\s+open$", re.I),
    re.compile(r"^(?:indoor\s+range\s+)?open\s+pistol$", re.I),
    re.compile(r"\bbusiness\s+meeting\b", re.I),
    re.compile(r"\bnew\s+member\s+meeting\b", re.I),
    re.compile(r"\bclosed\s*-\s*maintenance\b", re.I),
    re.compile(r"\bclean\s*up\s+days?\b", re.I),
    re.compile(r"\bset\s*up\s*-\s*outdoor\s+range\s+closed\b", re.I),
]


# Beginner-friendly titles and plain-English descriptions so newcomers understand
# what each shooting discipline is and feel welcome showing up.
FRIENDLY_MATCH_MAP = [
    (
        re.compile(r"\buspsa\b", re.I),
        "USPSA Practical Pistol Match (Action Shooting)",
        "United States Practical Shooting Association (USPSA) action pistol match at Minot Rifle & Pistol Club. Timed movement stages with paper and steel targets. Beginners are welcome, and no club membership is required to try a match.",
    ),
    (
        re.compile(r"\bidpa\b", re.I),
        "IDPA Defensive Pistol Match (Action Shooting)",
        "International Defensive Pistol Association (IDPA) defensive pistol competition using practical holsters and realistic scenarios. New shooters are welcome, and no club membership is required.",
    ),
    (
        re.compile(r"\bmulti[\s-]?gun\b", re.I),
        "Multi-Gun Match (Rifle, Pistol & Shotgun)",
        "Action shooting competition combining pistol, rifle, and shotgun across timed stages. New shooters and spectators are welcome.",
    ),
    (
        re.compile(r"\bbuffalo\s+shoot\b", re.I),
        "Buffalo Shoot (Long-Range Rifle Match)",
        "Long-range rifle competition (200 to 725 yards) modeled after the Quigley match. Open to new shooters and spectators.",
    ),
    (
        re.compile(r"^\.?22\s+rifle\s+night$", re.I),
        ".22 Rimfire Rifle Night (Open Shoot)",
        "Casual indoor .22 caliber rimfire rifle night at Minot Rifle & Pistol Club. Great low-recoil entry point for beginners.",
    ),
    (
        re.compile(r"\bjr\s+air\s+rifle\s+early\b", re.I),
        "Junior Air Rifle Marksmanship (Early Session)",
        "Youth air rifle marksmanship practice and coaching at Minot Rifle & Pistol Club.",
    ),
    (
        re.compile(r"\bjr\s+air\s+rifle\s+late\b", re.I),
        "Junior Air Rifle Marksmanship (Late Session)",
        "Youth air rifle marksmanship practice and coaching at Minot Rifle & Pistol Club.",
    ),
    (
        re.compile(r"\bstate\s+light\s+rifle\b", re.I),
        "State Light Rifle Match",
        "Precision light rifle target shooting competition at Minot Rifle & Pistol Club.",
    ),
    (
        re.compile(r"^ladies\s+night$", re.I),
        "Ladies Night (Range Shoot)",
        "Welcoming ladies-only range evening at Minot Rifle & Pistol Club. Great for beginners and experienced shooters alike.",
    ),
]


def _enrich_mrpc_event(title: str, raw_desc: str):
    clean_desc = re.sub(r"\bRSO\b", "Range Safety Officer", raw_desc or "")
    for pat, friendly_title, friendly_desc in FRIENDLY_MATCH_MAP:
        if pat.search(title):
            if clean_desc.strip():
                return friendly_title, f"{friendly_desc} Club notes: {clean_desc.strip()}"
            return friendly_title, friendly_desc
    fallback_desc = clean_desc.strip() or "Minot Rifle & Pistol Club scheduled match, class, or open shoot. Beginners welcome."
    return title, fallback_desc


def fetch_mrpc_events(days_ahead: int = 120) -> List[Dict[str, Any]]:
    now = datetime.now(MINOT_TZ)
    w_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    w_end = w_start + timedelta(days=days_ahead)

    ics_text = fetch_text(MRPC_ICS_URL, timeout=25)
    raw_items = parse_ics_events(ics_text, window_start=w_start, window_end=w_end)

    events: List[Dict[str, Any]] = []
    for item in raw_items:
        title = (item.get("summary") or "").strip()
        if not title:
            continue
        if any(pat.search(title) for pat in SKIP_PATTERNS):
            continue

        friendly_title, friendly_desc = _enrich_mrpc_event(title, item.get("description") or "")

        loc = (item.get("location") or "").strip()
        loc = re.sub(r"\bIndooor\b", "Indoor", loc, flags=re.I)
        venue = loc if loc else "Minot Rifle & Pistol Club"
        address = "1600 62nd St SW, Minot, ND" if "minot" not in venue.lower() else ""

        ev = make_event(
            source_id="mrpc",
            source_name="Minot Rifle & Pistol Club",
            source_url=MRPC_PAGE_URL,
            title=friendly_title,
            start=item["start"],
            end=item.get("end"),
            all_day=bool(item.get("all_day")),
            venue=venue,
            address=address,
            description=friendly_desc,
            url=item.get("url") or MRPC_PAGE_URL,
            raw_categories=["Shooting Sports"],
            source_event_id=item.get("uid", ""),
            force_scope="off-base",
        )
        if ev:
            events.append(ev)

    return events
