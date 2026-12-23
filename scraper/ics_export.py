"""Export normalized events to RFC 5545 iCalendar (.ics) feeds."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

from models import to_minot_dt


def _ics_escape(text: str) -> str:
    return (
        (text or "")
        .replace("\\", "\\\\")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
        .replace(",", "\\,")
        .replace(";", "\\;")
    )


def _fold_line(line: str) -> str:
    if len(line) <= 75:
        return line
    out = [line[:75]]
    rest = line[75:]
    while rest:
        out.append(" " + rest[:74])
        rest = rest[74:]
    return "\r\n".join(out)


def build_ics(events: List[Dict[str, Any]], cal_name: str = "Minot AFB & Community Events") -> str:
    now_utc = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Minot Events Hub//Automated Aggregator//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{_ics_escape(cal_name)}",
        "X-WR-TIMEZONE:America/Chicago",
    ]

    for ev in events:
        sdt = to_minot_dt(ev["start"])
        if not sdt:
            continue
        edt = to_minot_dt(ev.get("end")) if ev.get("end") else None

        lines.append("BEGIN:VEVENT")
        lines.append(f"UID:{ev['id']}@minot-events-hub")
        lines.append(f"DTSTAMP:{now_utc}")

        if ev.get("all_day"):
            lines.append(f"DTSTART;VALUE=DATE:{sdt.strftime('%Y%m%d')}")
            end_date = (edt + timedelta(days=1)) if edt else (sdt + timedelta(days=1))
            lines.append(f"DTEND;VALUE=DATE:{end_date.strftime('%Y%m%d')}")
        else:
            s_utc = sdt.astimezone(timezone.utc)
            e_utc = (edt or (sdt + timedelta(hours=2))).astimezone(timezone.utc)
            lines.append(f"DTSTART:{s_utc.strftime('%Y%m%dT%H%M%SZ')}")
            lines.append(f"DTEND:{e_utc.strftime('%Y%m%dT%H%M%SZ')}")

        scope_tag = "[MAFB] " if ev.get("scope") == "on-base" else ""
        lines.append(_fold_line(f"SUMMARY:{_ics_escape(scope_tag + ev['title'])}"))

        loc_parts = [p for p in (ev.get("venue"), ev.get("address")) if p]
        if loc_parts:
            lines.append(_fold_line(f"LOCATION:{_ics_escape(', '.join(loc_parts))}"))

        desc_parts = []
        if ev.get("description"):
            desc_parts.append(ev["description"])
        desc_parts.append(f"Source: {ev.get('source_name', '')}")
        if ev.get("url"):
            desc_parts.append(f"Details: {ev['url']}")
            lines.append(_fold_line(f"URL:{ev['url']}"))
        lines.append(_fold_line(f"DESCRIPTION:{_ics_escape(' | '.join(desc_parts))}"))

        if ev.get("categories"):
            lines.append(_fold_line(f"CATEGORIES:{','.join(_ics_escape(c) for c in ev['categories'])}"))

        lines.append("END:VEVENT")

    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"
