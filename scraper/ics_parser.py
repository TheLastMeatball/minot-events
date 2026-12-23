"""Pure-Python RFC 5545 iCalendar (.ics) parser with RRULE expansion for America/Chicago."""

from __future__ import annotations

import calendar
import re
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Set, Tuple
from zoneinfo import ZoneInfo

from models import MINOT_TZ

WEEKDAY_MAP = {"MO": 0, "TU": 1, "WE": 2, "TH": 3, "FR": 4, "SA": 5, "SU": 6}


def _unfold_ics(text: str) -> List[str]:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    unfolded: List[str] = []
    for line in lines:
        if line.startswith((" ", "\t")) and unfolded:
            unfolded[-1] += line[1:]
        else:
            unfolded.append(line)
    return unfolded


def _unescape_ics(val: str) -> str:
    return (
        val.replace("\\n", "\n")
        .replace("\\N", "\n")
        .replace("\\,", ",")
        .replace("\\;", ";")
        .replace("\\\\", "\\")
    )


def _parse_ics_dt(raw_val: str, params: Dict[str, str]) -> Tuple[Optional[datetime], bool]:
    val = raw_val.strip()
    if not val:
        return None, False

    tz_name = params.get("TZID", "")
    tz = MINOT_TZ
    if tz_name:
        try:
            tz = ZoneInfo(tz_name)
        except Exception:
            tz = MINOT_TZ

    # Date-only (all-day)
    if params.get("VALUE") == "DATE" or re.fullmatch(r"\d{8}", val):
        try:
            d = datetime.strptime(val[:8], "%Y%m%d")
            return d.replace(tzinfo=MINOT_TZ), True
        except ValueError:
            return None, True

    # UTC timestamp
    if val.endswith("Z"):
        try:
            dt = datetime.strptime(val, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
            return dt.astimezone(MINOT_TZ), False
        except ValueError:
            return None, False

    # Floating or TZID local timestamp
    try:
        dt = datetime.strptime(val[:15], "%Y%m%dT%H%M%S").replace(tzinfo=tz)
        return dt.astimezone(MINOT_TZ), False
    except ValueError:
        return None, False


def _parse_rrule(rrule_str: str) -> Dict[str, str]:
    parts: Dict[str, str] = {}
    for item in rrule_str.split(";"):
        if "=" in item:
            k, v = item.split("=", 1)
            parts[k.strip().upper()] = v.strip()
    return parts


def _nth_weekday_of_month(year: int, month: int, weekday: int, nth: int) -> Optional[date]:
    days_in_month = calendar.monthrange(year, month)[1]
    matches = [
        date(year, month, day)
        for day in range(1, days_in_month + 1)
        if date(year, month, day).weekday() == weekday
    ]
    if not matches:
        return None
    if nth > 0 and nth <= len(matches):
        return matches[nth - 1]
    if nth < 0 and abs(nth) <= len(matches):
        return matches[nth]
    return None


def _expand_rrule(
    dtstart: datetime,
    rrule_str: str,
    window_start: datetime,
    window_end: datetime,
    exdates: Set[date],
) -> List[datetime]:
    rule = _parse_rrule(rrule_str)
    freq = rule.get("FREQ", "")
    interval = max(1, int(rule.get("INTERVAL", "1")))
    count_limit = int(rule["COUNT"]) if rule.get("COUNT", "").isdigit() else None

    until_dt: Optional[datetime] = None
    if "UNTIL" in rule:
        u_parsed, _ = _parse_ics_dt(rule["UNTIL"], {})
        if u_parsed:
            until_dt = u_parsed.replace(hour=23, minute=59, second=59)

    effective_end = min(window_end, until_dt) if until_dt else window_end
    if dtstart > effective_end:
        return []

    results: List[datetime] = []
    emitted_total = 0

    def maybe_add(cand: datetime) -> bool:
        nonlocal emitted_total
        if cand < dtstart:
            return True
        if cand > effective_end:
            return False
        emitted_total += 1
        if count_limit is not None and emitted_total > count_limit:
            return False
        if cand >= window_start and cand.date() not in exdates:
            results.append(cand)
        return True

    if freq == "DAILY":
        cur = dtstart
        if count_limit is None and cur < window_start:
            delta_days = (window_start.date() - cur.date()).days
            steps = max(0, (delta_days // interval) - 1)
            cur = cur + timedelta(days=steps * interval)
        while cur <= effective_end and len(results) < 200:
            if not maybe_add(cur):
                break
            cur += timedelta(days=interval)

    elif freq == "WEEKLY":
        byday_raw = rule.get("BYDAY", "")
        weekdays = [
            WEEKDAY_MAP[d[-2:]]
            for d in byday_raw.split(",")
            if len(d) >= 2 and d[-2:] in WEEKDAY_MAP
        ]
        if not weekdays:
            weekdays = [dtstart.weekday()]
        weekdays = sorted(set(weekdays))

        # Start at Monday of dtstart's week
        week_start = dtstart - timedelta(days=dtstart.weekday())
        if count_limit is None and week_start < window_start - timedelta(days=7):
            weeks_diff = (window_start.date() - week_start.date()).days // 7
            steps = max(0, (weeks_diff // interval) - 1)
            week_start += timedelta(weeks=steps * interval)

        while week_start <= effective_end + timedelta(days=7) and len(results) < 200:
            stop = False
            for wd in weekdays:
                cand = week_start + timedelta(days=wd)
                cand = cand.replace(
                    hour=dtstart.hour,
                    minute=dtstart.minute,
                    second=dtstart.second,
                    tzinfo=dtstart.tzinfo,
                )
                if not maybe_add(cand):
                    stop = True
                    break
            if stop:
                break
            week_start += timedelta(weeks=interval)

    elif freq == "MONTHLY":
        byday_raw = rule.get("BYDAY", "")
        bymonthday_raw = rule.get("BYMONTHDAY", "")
        year, month = dtstart.year, dtstart.month

        if count_limit is None and date(year, month, 1) < date(window_start.year, window_start.month, 1):
            months_diff = (window_start.year - year) * 12 + (window_start.month - month)
            steps = max(0, (months_diff // interval) - 1)
            total_m = (year * 12 + (month - 1)) + steps * interval
            year, month = divmod(total_m, 12)
            month += 1

        while date(year, month, 1) <= effective_end.date() and len(results) < 120:
            cand_dates: List[date] = []
            if byday_raw:
                for token in byday_raw.split(","):
                    m = re.fullmatch(r"([+-]?\d)?(MO|TU|WE|TH|FR|SA|SU)", token.strip())
                    if not m:
                        continue
                    nth_str, wd_str = m.groups()
                    wd = WEEKDAY_MAP[wd_str]
                    if nth_str:
                        d = _nth_weekday_of_month(year, month, wd, int(nth_str))
                        if d:
                            cand_dates.append(d)
                    else:
                        days_in_m = calendar.monthrange(year, month)[1]
                        for day_i in range(1, days_in_m + 1):
                            d = date(year, month, day_i)
                            if d.weekday() == wd:
                                cand_dates.append(d)
            elif bymonthday_raw:
                days_in_m = calendar.monthrange(year, month)[1]
                for tok in bymonthday_raw.split(","):
                    try:
                        md = int(tok)
                        if 1 <= md <= days_in_m:
                            cand_dates.append(date(year, month, md))
                    except ValueError:
                        pass
            else:
                days_in_m = calendar.monthrange(year, month)[1]
                if dtstart.day <= days_in_m:
                    cand_dates.append(date(year, month, dtstart.day))

            stop = False
            for d in sorted(set(cand_dates)):
                cand = datetime(
                    d.year, d.month, d.day,
                    dtstart.hour, dtstart.minute, dtstart.second,
                    tzinfo=dtstart.tzinfo,
                )
                if not maybe_add(cand):
                    stop = True
                    break
            if stop:
                break

            total_m = (year * 12 + (month - 1)) + interval
            year, month = divmod(total_m, 12)
            month += 1

    elif freq == "YEARLY":
        year = dtstart.year
        while year <= effective_end.year and len(results) < 20:
            try:
                cand = dtstart.replace(year=year)
                if not maybe_add(cand):
                    break
            except ValueError:
                pass
            year += interval

    return results


def parse_ics_events(
    ics_text: str,
    *,
    window_start: Optional[datetime] = None,
    window_end: Optional[datetime] = None,
) -> List[Dict[str, Any]]:
    """Parse VEVENTs from an ICS string and expand recurring events within the date window."""
    now = datetime.now(MINOT_TZ)
    w_start = window_start or now.replace(hour=0, minute=0, second=0, microsecond=0)
    w_end = window_end or (w_start + timedelta(days=120))

    raw_events: List[Dict[str, Any]] = []
    cur: Optional[Dict[str, Any]] = None

    for line in _unfold_ics(ics_text):
        if line == "BEGIN:VEVENT":
            cur = {"exdates": []}
            continue
        if line == "END:VEVENT":
            if cur:
                raw_events.append(cur)
            cur = None
            continue
        if cur is None or ":" not in line:
            continue

        key_part, value = line.split(":", 1)
        segs = key_part.split(";")
        prop = segs[0].upper()
        params: Dict[str, str] = {}
        for seg in segs[1:]:
            if "=" in seg:
                pk, pv = seg.split("=", 1)
                params[pk.upper()] = pv.strip('"')

        if prop == "EXDATE":
            for part in value.split(","):
                dt, _ = _parse_ics_dt(part, params)
                if dt:
                    cur["exdates"].append(dt.date())
        elif prop in ("DTSTART", "DTEND", "RECURRENCE-ID"):
            dt, is_all_day = _parse_ics_dt(value, params)
            cur[prop] = dt
            if prop == "DTSTART":
                cur["all_day"] = is_all_day
        elif prop in ("SUMMARY", "DESCRIPTION", "LOCATION", "URL", "UID", "RRULE", "STATUS"):
            cur[prop] = _unescape_ics(value)

    # Track overridden recurrence instances by (UID, recurrence_date)
    overridden: Set[Tuple[str, date]] = set()
    for ev in raw_events:
        if ev.get("RECURRENCE-ID") and ev.get("UID"):
            overridden.add((ev["UID"], ev["RECURRENCE-ID"].date()))

    expanded: List[Dict[str, Any]] = []
    for ev in raw_events:
        if ev.get("STATUS", "").upper() == "CANCELLED":
            continue
        dtstart: Optional[datetime] = ev.get("DTSTART")
        if not dtstart:
            continue
        dtend: Optional[datetime] = ev.get("DTEND")
        all_day = bool(ev.get("all_day"))
        duration = (dtend - dtstart) if (dtend and dtend >= dtstart) else None
        uid = ev.get("UID", "")

        if ev.get("RRULE"):
            exdates = set(ev.get("exdates", []))
            for o_uid, o_date in overridden:
                if o_uid == uid:
                    exdates.add(o_date)
            occs = _expand_rrule(dtstart, ev["RRULE"], w_start, w_end, exdates)
            for occ in occs:
                occ_end = (occ + duration) if duration else None
                if all_day and occ_end and occ_end > occ:
                    occ_end = occ_end - timedelta(seconds=1)
                expanded.append({
                    "uid": f"{uid}_{occ.strftime('%Y%m%d')}",
                    "summary": ev.get("SUMMARY", ""),
                    "description": ev.get("DESCRIPTION", ""),
                    "location": ev.get("LOCATION", ""),
                    "url": ev.get("URL", ""),
                    "start": occ,
                    "end": occ_end,
                    "all_day": all_day,
                })
        else:
            adj_end = dtend
            if all_day and adj_end and adj_end > dtstart:
                adj_end = adj_end - timedelta(seconds=1)
            eff_end = adj_end or (dtstart + timedelta(hours=3))
            if eff_end >= w_start and dtstart <= w_end:
                expanded.append({
                    "uid": uid,
                    "summary": ev.get("SUMMARY", ""),
                    "description": ev.get("DESCRIPTION", ""),
                    "location": ev.get("LOCATION", ""),
                    "url": ev.get("URL", ""),
                    "start": dtstart,
                    "end": adj_end,
                    "all_day": all_day,
                })

    return expanded
