"""Live 5th FSS Facilities scraper for Rough Rider Lanes (Bowling) & Rough Rider Golf Course.

Polls the live WordPress page API for both facilities every 6 hours so:
  1. Rough Rider Lanes hours, Thursday specials, and Saturday 18+ Afterhours
     stay automatically synced across winter/summer hour changes or closures.
  2. Rough Rider Golf Course hours, seasonal status, and page-listed golf
     tournaments are pulled automatically as spring/summer approaches.
  3. Live hours metadata is exported to site/data/events.json so the Quick Links
     cards display current hours automatically without manual edits.
"""

from __future__ import annotations

import json
import re
from datetime import date, datetime, timedelta
from html import unescape
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from http_utils import fetch_json, fetch_text
from models import MINOT_TZ, make_event, sanitize_url

FSS_HOME_URL = "https://5thforcesupport.com/"
BOWLING_API = "https://5thforcesupport.com/wp-json/wp/v2/pages?slug=bowling&_fields=title,link,content"
GOLF_API = "https://5thforcesupport.com/wp-json/wp/v2/pages?slug=golf-course&_fields=title,link,content"
BOWLING_URL = "https://5thforcesupport.com/bowling/"
GOLF_URL = "https://5thforcesupport.com/golf-course/"
MANUAL_RECURRING_PATH = Path(__file__).resolve().parent.parent / "base_recurring.json"

MONTH_MAP = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}

DAY_INDEX = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}


def _clean_divi_lines(rendered_html: str) -> List[str]:
    # Strip Divi shortcodes like [et_pb_...] while keeping inner text
    no_sc = re.sub(r"\[/?(?:et_pb|dmpro)[^\]]*\]", "\n", rendered_html)
    no_tags = re.sub(r"<[^>]+>", "\n", no_sc)
    out = []
    for raw in no_tags.splitlines():
        line = re.sub(r"\s+", " ", unescape(raw)).strip()
        if line:
            out.append(line)
    return out


def _extract_popup_hours(rendered_html: str) -> List[str]:
    """Extract the official hours popup lines embedded in 5th FSS Divi pages."""
    m = re.search(r'\[dmpro_popup[^\]]*\](.*?)\[/dmpro_popup\]', rendered_html, re.I | re.S)
    block = m.group(1) if m else ""
    if not block:
        # Fallback: look for lines containing day-of-week + time ranges
        lines = _clean_divi_lines(rendered_html)
        return [
            l for l in lines[:35]
            if re.search(r"\b(?:mon|tue|wed|thu|fri|sat|sun)\b", l, re.I)
            and (re.search(r"\d{3,4}|am|pm|dusk|closed", l, re.I))
        ][:8]

    lines = _clean_divi_lines(block)
    return [l for l in lines if len(l) <= 90][:8]


def _fmt_24h(hhmm: str) -> Tuple[int, int]:
    """Convert '1600' or '2400' or '21:00' into (hour, minute)."""
    s = hhmm.replace(":", "").strip()
    if len(s) == 3:
        s = "0" + s
    h, m = int(s[:2]), int(s[2:4])
    if h == 24:
        return 23, 59
    return h % 24, m % 60


def _fmt_12h_label(hhmm: str) -> str:
    h, m = _fmt_24h(hhmm)
    if hhmm.strip() in ("2400", "24:00"):
        return "Midnight"
    suffix = "AM" if h < 12 else "PM"
    h12 = h % 12 or 12
    return f"{h12}:{m:02d} {suffix}" if m else f"{h12} {suffix}"


def _format_hours_readable(lines: List[str]) -> str:
    pretty = []
    for line in lines:
        # Convert military time ranges like 1600-2100 -> 4 PM-9 PM
        def _rep(m: re.Match) -> str:
            return f"{_fmt_12h_label(m.group(1))}-{_fmt_12h_label(m.group(2))}"
        conv = re.sub(r"\b(\d{4})\s*[-–]\s*(\d{4})\b", _rep, line)
        conv = re.sub(r"Sat\s+Afterhours\s*18\+", "Sat Adults-Only Bowling", conv, flags=re.I)
        conv = conv.replace("–", "-").replace("—", "-")
        pretty.append(conv)
    return " | ".join(pretty)


def _find_day_hours_24h(hours_lines: List[str], target_day: str) -> Optional[Tuple[Tuple[int, int], Tuple[int, int]]]:
    """Find (start_hm, end_hm) for a weekday like 'thu' from lines like 'Tue-Thu: 1600-2100'."""
    t_idx = DAY_INDEX[target_day]
    for line in hours_lines:
        low = line.lower()
        if "afterhours" in low or "closed" in low:
            continue
        tm = re.search(r"\b(\d{4})\s*[-–]\s*(\d{4})\b", line)
        if not tm:
            continue
        # Range like Tue-Thu
        rm = re.search(r"\b(mon|tue|wed|thu|fri|sat|sun)\s*[-–]\s*(mon|tue|wed|thu|fri|sat|sun)\b", low)
        if rm:
            a, b = DAY_INDEX[rm.group(1)], DAY_INDEX[rm.group(2)]
            if a <= t_idx <= b:
                return _fmt_24h(tm.group(1)), _fmt_24h(tm.group(2))
        if re.search(rf"\b{target_day}\b", low):
            return _fmt_24h(tm.group(1)), _fmt_24h(tm.group(2))
    return None


def _scrape_bowling(now: datetime, horizon_days: int = 45) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    pages = fetch_json(BOWLING_API, timeout=20)
    rendered = pages[0]["content"]["rendered"] if pages else ""
    hours_lines = _extract_popup_hours(rendered)
    plain_lines = _clean_divi_lines(rendered)
    plain_blob = "\n".join(plain_lines)
    low_blob = plain_blob.lower()

    is_closed_season = bool(re.search(r"closed\s+for\s+the\s+season|temporarily\s+closed", low_blob))
    hours_summary = _format_hours_readable(hours_lines) if hours_lines else "Check 5thforcesupport.com/bowling for current hours"

    meta = {
        "id": "bowling",
        "name": "Rough Rider Lanes",
        "url": BOWLING_URL,
        "phone": "701-727-4715",
        "status": "seasonal_closed" if is_closed_season else "open",
        "hours_summary": "Closed for the season" if is_closed_season else hours_summary,
        "checked_at": now.isoformat(),
    }

    events: List[Dict[str, Any]] = []
    if is_closed_season:
        return events, meta

    start_day = now.date()

    # 1. Detect live Thursday special (e.g. "Thursday: $2 per game")
    thu_special_m = re.search(r"Thursday:\s*\n?\s*(\$\d+(?:\.\d{2})?\s*per\s*game)", plain_blob, re.I)
    thu_hours = _find_day_hours_24h(hours_lines, "thu")
    if thu_special_m and thu_hours:
        price_str = thu_special_m.group(1).strip()
        (sh, sm), (eh, em) = thu_hours
        for offset in range(horizon_days + 1):
            day = start_day + timedelta(days=offset)
            if day.weekday() != 3:  # Thursday
                continue
            ymd = day.isoformat()
            if ymd in ("2026-12-24", "2026-12-31"):
                continue
            sdt = datetime(day.year, day.month, day.day, sh, sm, tzinfo=MINOT_TZ)
            edt = datetime(day.year, day.month, day.day, eh, em, tzinfo=MINOT_TZ)
            ev = make_event(
                source_id="fss-facilities",
                source_name="5th FSS Facilities (Live)",
                source_url=BOWLING_URL,
                title=f"Rough Rider Lanes: {price_str.split()[0]} Bowling Night",
                start=sdt,
                end=edt,
                venue="Rough Rider Lanes",
                address="140 Peacekeeper Place, Minot AFB, ND",
                cost=price_str,
                description=f"{price_str} bowling every Thursday at Rough Rider Lanes (plus Multi-Sport Simulator and snack bar). Call 701-727-4715 for lane availability or holiday hours.",
                url=BOWLING_URL,
                raw_categories=["Sports", "Food & Social"],
                source_event_id=f"rrl-thu-{ymd}",
                force_scope="on-base",
            )
            if ev:
                events.append(ev)

    # 2. Detect live Saturday 18+ Afterhours (e.g. "Sat Afterhours 18+: 2100-2400" + "$15 pp for unlimited bowl")
    ah_time_m = re.search(r"afterhours[^\n]*?(\d{4})\s*[-–]\s*(\d{4})", plain_blob, re.I)
    ah_price_m = re.search(r"(\$\d+(?:\.\d{2})?)\s*(?:pp|per\s*person)?\s*for\s*unlimited\s*bowl", plain_blob, re.I)
    if ah_time_m:
        sh, sm = _fmt_24h(ah_time_m.group(1))
        eh, em = _fmt_24h(ah_time_m.group(2))
        price_label = f"{ah_price_m.group(1)} unlimited" if ah_price_m else "$15 unlimited"
        for offset in range(horizon_days + 1):
            day = start_day + timedelta(days=offset)
            if day.weekday() != 5:  # Saturday
                continue
            ymd = day.isoformat()
            sdt = datetime(day.year, day.month, day.day, sh, sm, tzinfo=MINOT_TZ)
            edt = datetime(day.year, day.month, day.day, eh, em, tzinfo=MINOT_TZ)
            if edt <= sdt:
                edt = sdt + timedelta(hours=3)
            ev = make_event(
                source_id="fss-facilities",
                source_name="5th FSS Facilities (Live)",
                source_url=BOWLING_URL,
                title="Rough Rider Lanes (Adult Only Bowling)",
                start=sdt,
                end=edt,
                venue="Rough Rider Lanes",
                address="140 Peacekeeper Place, Minot AFB, ND",
                cost=price_label,
                description=f"Saturday late-night unlimited bowling for ages 18 and older at Rough Rider Lanes ({price_label} per person). Call 701-727-4715 to confirm holiday hours.",
                url=BOWLING_URL,
                raw_categories=["Sports", "Food & Social"],
                source_event_id=f"rrl-sat-ah-{ymd}",
                force_scope="on-base",
            )
            if ev:
                events.append(ev)

    return events, meta


def _parse_golf_date_line(line: str, now: datetime) -> Optional[Tuple[date, Optional[date]]]:
    """Parse tournament dates like 'Saturday, 16 May' or '29-30 Aug' or 'May 16'."""
    clean = line.strip()
    # Pattern 1: "29-30 Aug" or "16-17 May"
    m = re.search(r"\b(\d{1,2})\s*[-–]\s*(\d{1,2})\s+([A-Za-z]{3,9})\b", clean)
    if m:
        d1, d2, mon_s = int(m.group(1)), int(m.group(2)), m.group(3).lower()
        mon = MONTH_MAP.get(mon_s)
        if mon:
            yr = now.year if date(now.year, mon, d1) >= now.date() - timedelta(days=3) else now.year + 1
            try:
                return date(yr, mon, d1), date(yr, mon, d2)
            except ValueError:
                return None

    # Pattern 2: "Saturday, 16 May" or "16 May"
    m = re.search(r"\b(\d{1,2})\s+([A-Za-z]{3,9})\b", clean)
    if m:
        d1, mon_s = int(m.group(1)), m.group(2).lower()
        mon = MONTH_MAP.get(mon_s)
        if mon:
            yr = now.year if date(now.year, mon, d1) >= now.date() - timedelta(days=3) else now.year + 1
            try:
                return date(yr, mon, d1), None
            except ValueError:
                return None

    # Pattern 3: "May 16"
    m = re.search(r"\b([A-Za-z]{3,9})\s+(\d{1,2})\b", clean)
    if m:
        mon_s, d1 = m.group(1).lower(), int(m.group(2))
        mon = MONTH_MAP.get(mon_s)
        if mon:
            yr = now.year if date(now.year, mon, d1) >= now.date() - timedelta(days=3) else now.year + 1
            try:
                return date(yr, mon, d1), None
            except ValueError:
                return None

    return None


def _scrape_golf(now: datetime) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    pages = fetch_json(GOLF_API, timeout=20)
    rendered = pages[0]["content"]["rendered"] if pages else ""
    hours_lines = _extract_popup_hours(rendered)
    plain_lines = _clean_divi_lines(rendered)
    low_blob = "\n".join(plain_lines).lower()

    is_closed_season = bool(re.search(r"closed\s+for\s+the\s+season|winter\s+closure", low_blob))
    # Rough Rider Golf Course is seasonal (typically Apr-Oct in ND); also check live text
    in_winter_months = now.month in (11, 12, 1, 2, 3)
    hours_summary = _format_hours_readable(hours_lines) if hours_lines else "Mon-Fri 9 AM-Dusk | Sat-Sun 8 AM-Dusk"

    status = "seasonal_closed" if (is_closed_season or in_winter_months) else "open"
    display_hours = (
        f"Seasonal (Spring-Fall): {hours_summary}"
        if status == "seasonal_closed"
        else hours_summary
    )

    meta = {
        "id": "golf",
        "name": "Rough Rider Golf Course",
        "url": GOLF_URL,
        "phone": "701-723-3164",
        "status": status,
        "hours_summary": display_hours,
        "checked_at": now.isoformat(),
    }

    events: List[Dict[str, Any]] = []
    # Scan consecutive line pairs for tournament title followed by date line (e.g. "National Golf Day" / "Saturday, 16 May")
    for idx in range(1, len(plain_lines)):
        date_line = plain_lines[idx]
        if len(date_line) > 36:
            continue
        parsed = _parse_golf_date_line(date_line, now)
        if not parsed:
            continue
        title = plain_lines[idx - 1].strip()
        if (
            len(title) < 4
            or len(title) > 75
            or ":" in title
            or "$" in title
            or any(bad in title.lower() for bad in ("hours", "registration", "memberplanet", "basket", "daily", "hole", "cart"))
        ):
            continue

        d_start, d_end = parsed
        sdt = datetime(d_start.year, d_start.month, d_start.day, 8, 0, tzinfo=MINOT_TZ)
        edt = datetime(d_end.year, d_end.month, d_end.day, 17, 0, tzinfo=MINOT_TZ) if d_end else None

        ev = make_event(
            source_id="fss-facilities",
            source_name="5th FSS Facilities (Live)",
            source_url=GOLF_URL,
            title=f"Rough Rider Golf: {title}",
            start=sdt,
            end=edt,
            all_day=True,
            venue="Rough Rider Golf Course",
            address="1176 Golf Drive, Minot AFB, ND (Off US-83)",
            description="Tournament at Rough Rider Golf Course (open to military and the general public, entered directly off US Highway 83). Registration closes one week prior. Call 701-723-3164.",
            url=GOLF_URL,
            raw_categories=["Sports", "Outdoors & Rec"],
            source_event_id=f"rrgc-{d_start.isoformat()}-{title[:24]}",
            force_scope="off-base",
        )
        if ev:
            events.append(ev)

    return events, meta


def _load_manual_overrides(now: datetime) -> List[Dict[str, Any]]:
    """Optional manual items from scraper/base_recurring.json (e.g. Bowling League Night once enabled)."""
    if not MANUAL_RECURRING_PATH.exists():
        return []
    try:
        cfg = json.loads(MANUAL_RECURRING_PATH.read_text(encoding="utf-8"))
    except Exception:
        return []

    horizon = int(cfg.get("horizon_days") or 45)
    start_day = now.date()
    events: List[Dict[str, Any]] = []

    for item in cfg.get("items") or []:
        if not item.get("enabled"):
            continue
        weekdays = set(int(w) for w in (item.get("weekdays") or []))
        excludes = set(str(d) for d in (item.get("exclude_dates") or []))
        sh, sm = (int(x) for x in str(item.get("start_time", "18:00")).split(":"))
        eh, em = (int(x) for x in str(item.get("end_time", "21:00")).split(":"))
        for offset in range(horizon + 1):
            day = start_day + timedelta(days=offset)
            if day.weekday() not in weekdays:
                continue
            ymd = day.isoformat()
            if ymd in excludes:
                continue
            sdt = datetime(day.year, day.month, day.day, sh, sm, tzinfo=MINOT_TZ)
            edt = datetime(day.year, day.month, day.day, eh, em, tzinfo=MINOT_TZ)
            ev = make_event(
                source_id="fss-facilities",
                source_name="5th FSS Facilities (Live)",
                source_url=item.get("url") or BOWLING_URL,
                title=item.get("title", ""),
                start=sdt,
                end=edt,
                venue=item.get("venue") or "Minot AFB",
                address=item.get("address") or "Minot AFB, ND",
                description=item.get("description") or "",
                url=item.get("url") or BOWLING_URL,
                cost=item.get("cost") or "",
                raw_categories=item.get("categories") or [],
                source_event_id=f"{item.get('id', 'rec')}-{ymd}",
                force_scope="on-base",
            )
            if ev:
                events.append(ev)
    return events


def _scrape_holiday_hours(now: datetime) -> Optional[Dict[str, Any]]:
    """Detect any live Holiday Hours or Special Hours PDF/image flyer posted on 5thforcesupport.com."""
    try:
        html_text = fetch_text(FSS_HOME_URL, timeout=20, max_bytes=1_500_000)
    except Exception:
        return None

    links = re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html_text, re.I | re.S)
    for href, raw_txt in links:
        clean_txt = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", raw_txt))).strip()
        href_clean = sanitize_url(href, require_https=True)
        if not href_clean:
            continue
        if not re.search(r"\.(?:pdf|jpe?g|png|webp)(?:\?|$)", href_clean, re.I):
            continue
        hay = f"{clean_txt} {href_clean}".lower()
        if any(k in hay for k in ("holiday-hours", "holiday hours", "special-hours", "special hours", "facility-holiday", "facility hours")):
            # Ignore stale uploads older than ~2 months if 5th FSS forgets to remove an old link
            ym = re.search(r"/uploads/(20\d{2})/(\d{2})/", href_clean)
            if ym:
                up_year, up_month = int(ym.group(1)), int(ym.group(2))
                age_months = (now.year - up_year) * 12 + (now.month - up_month)
                if age_months > 1 or age_months < -1:
                    continue
            is_img = bool(re.search(r"\.(?:jpe?g|png|webp)(?:\?|$)", href_clean, re.I))
            title = clean_txt if (clean_txt and len(clean_txt) <= 60) else "Minot AFB Facility Holiday Hours"
            return {
                "title": title,
                "url": href_clean,
                "is_image": is_img,
                "checked_at": now.isoformat(),
            }
    return None


def fetch_fss_facilities_live() -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    now = datetime.now(MINOT_TZ)
    all_events: List[Dict[str, Any]] = []
    facilities_meta: Dict[str, Any] = {}

    bowling_events, bowling_meta = _scrape_bowling(now)
    all_events.extend(bowling_events)
    facilities_meta["bowling"] = bowling_meta

    golf_events, golf_meta = _scrape_golf(now)
    all_events.extend(golf_events)
    facilities_meta["golf"] = golf_meta

    holiday = _scrape_holiday_hours(now)
    if holiday:
        facilities_meta["holiday_hours"] = holiday

    all_events.extend(_load_manual_overrides(now))
    return all_events, facilities_meta
