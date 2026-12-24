"""Core event schema, normalization, categorization, and deduplication for Minot Events Hub."""

from __future__ import annotations

import hashlib
import html
import json
import re
import urllib.parse
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional
from zoneinfo import ZoneInfo

MINOT_TZ = ZoneInfo("America/Chicago")
EXCLUSIONS_PATH = Path(__file__).resolve().parent / "event_exclusions.json"
_EXCLUSIONS_CACHE: Optional[List[Dict[str, str]]] = None

VALID_CATEGORIES = [
    "Shooting Sports",
    "Family & Kids",
    "Sports",
    "Fitness",
    "Arts & Music",
    "Outdoors & Rec",
    "Food & Social",
    "Community & Fair",
    "Free",
]


def sanitize_url(raw: Optional[str], *, require_https: bool = False) -> str:
    """Allow only clean http(s) URLs without embedded credentials; strip javascript:/data: traps."""
    if not raw:
        return ""
    s = str(raw).strip()
    if not s or len(s) > 1000:
        return ""
    try:
        parsed = urllib.parse.urlparse(s)
    except Exception:
        return ""
    allowed = ("https",) if require_https else ("https", "http")
    if parsed.scheme.lower() not in allowed:
        return ""
    if not parsed.netloc or parsed.username or parsed.password:
        return ""
    return s


def strip_html(raw: Optional[str], max_len: int = 320) -> str:
    if not raw:
        return ""
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.I | re.S)
    text = re.sub(r"<br\s*/?>", " ", text, flags=re.I)
    text = re.sub(r"</p>|</div>|</li>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > max_len:
        text = text[: max_len - 1].rsplit(" ", 1)[0].rstrip(".,;:") + "…"
    return text


def normalize_title_key(title: str) -> str:
    t = title.lower().replace("’", "'").replace("‘", "'")
    t = re.sub(r"'s\b", "s", t)
    t = re.sub(r"\b(the|at|in|on|minot|afb|nd|north dakota|beavers|university)\b", " ", t)
    t = re.sub(r"[^a-z0-9]+", "", t)
    return t


def to_minot_dt(value: Any) -> Optional[datetime]:
    """Parse common ISO / WordPress / iCal datetime strings into America/Chicago aware datetime."""
    if not value:
        return None
    if isinstance(value, datetime):
        return value.astimezone(MINOT_TZ) if value.tzinfo else value.replace(tzinfo=MINOT_TZ)
    s = str(value).strip()
    if not s:
        return None

    # Handle Z suffix
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"

    # Try Python ISO parser first
    try:
        dt = datetime.fromisoformat(s)
        return dt.astimezone(MINOT_TZ) if dt.tzinfo else dt.replace(tzinfo=MINOT_TZ)
    except ValueError:
        pass

    # Common WordPress / Tribe / RSS / custom formats
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
        "%Y%m%dT%H%M%S",
        "%Y%m%d",
        "%a, %d %b %Y %H:%M:%S %z",
        "%b %d, %Y %I:%M %p",
        "%B %d, %Y %I:%M %p",
        "%m/%d/%Y %I:%M %p",
        "%m/%d/%Y",
    ]
    for fmt in formats:
        try:
            dt = datetime.strptime(s, fmt)
            return dt.astimezone(MINOT_TZ) if dt.tzinfo else dt.replace(tzinfo=MINOT_TZ)
        except ValueError:
            continue
    return None


def classify_scope(source_id: str, title: str, venue: str, address: str, description: str) -> str:
    if source_id == "5fss":
        return "on-base"
    hay = f"{title} {venue} {address} {description}".lower()
    on_base_signals = [
        "minot afb",
        "minot air force base",
        "mafb",
        "5th fss",
        "5 fss",
        "j.r. rockers",
        "jr rockers",
        "rough rider lanes",
        "rough rider golf",
        "bomber bistro",
        "mcdowell fitness",
        "minot afb library",
        "base chapel",
        "airman's attic",
        "youth center",
        "outdoor rec",
        "missile ave",
        "tanker trail",
        "peacekeeper",
        "summit ave",
        "bomber blvd",
        "58705",
    ]
    if any(sig in hay for sig in on_base_signals):
        return "on-base"
    return "off-base"


def _has_any_word(hay: str, terms: List[str]) -> bool:
    for term in terms:
        if re.search(rf"\b{re.escape(term)}\b", hay):
            return True
    return False


def classify_categories(
    source_id: str,
    title: str,
    description: str,
    venue: str,
    raw_categories: Optional[List[str]] = None,
    cost: str = "",
) -> List[str]:
    cats = set()
    hay = " ".join([
        title or "",
        description or "",
        venue or "",
        " ".join(raw_categories or []),
        cost or "",
    ]).lower()

    if source_id == "mrpc" or _has_any_word(hay, [
        "uspsa", "idpa", "multi-gun", "multigun", "rifle", "pistol", "shotgun",
        "marksmanship", "firearm", "firearms", "ccw", "concealed carry",
        "buffalo shoot", "quigley", "range safety", "rso", "steel challenge",
        "2-gun", "3-gun", "shooting match", "bullseye", "rimfire",
        "practical shooting", "nra", "cmp", "benchrest", "gun show", "skeet",
        "trap shoot", "air rifle",
    ]):
        cats.add("Shooting Sports")

    if source_id in ("minot-library", "magic-city-discovery") or _has_any_word(hay, [
        "kids", "kid", "child", "children", "youth", "family", "storytime", "story time",
        "toddler", "teen", "teens", "lego", "pokemon", "pokémon", "baby", "preschool",
        "stem", "steam", "discovery center", "santa", "easter", "halloween", "zoo",
        "craft", "crafts", "parent", "babies", "playgroup", "fun zone",
    ]):
        cats.add("Family & Kids")

    is_non_sport_game = _has_any_word(hay, ["poker", "blackjack", "bingo", "trivia", "chess", "board game", "euchre", "pinochle"])

    if source_id in ("msu-beavers", "minotauros") or (
        not is_non_sport_game
        and _has_any_word(hay, [
            "hockey", "minotauros", "basketball", "football", "volleyball", "baseball",
            "softball", "wrestling", "soccer", "track & field", "cross country", "golf",
            "bowling", "intramural", "tournament", "vs", "beavers", "curling", "league",
            "tug of war", "pickleball",
        ])
    ):
        cats.add("Sports")

    fit_hay = f"{title or ''} {description or ''}".lower()
    if _has_any_word(fit_hay, [
        "5k", "10k", "half marathon", "marathon", "triathlon", "fun run", "road race",
        "strides", "yoga", "workout", "pilates", "zumba", "crossfit", "hiit",
        "biggest loser", "wellness", "swim", "swimming", "cycling", "weigh-in",
        "body composition", "powerlifting", "weightlifting", "fitness challenge",
        "fitness class", "group fitness", "spin class", "bootcamp", "boot camp",
        "color run", "turkey trot", "obstacle race",
    ]):
        cats.add("Fitness")

    if _has_any_word(hay, [
        "concert", "music", "live band", "symphony", "theatre", "theater", "comedy",
        "art", "arts", "gallery", "painting", "paint", "pottery", "museum", "film",
        "movie", "movies", "flicks", "choir", "dance", "opera", "musical", "open mic",
        "karaoke", "trivia", "band", "jazz", "acoustic", "improv",
    ]):
        cats.add("Arts & Music")

    if _has_any_word(hay, [
        "5k", "10k", "marathon", "triathlon", "strides", "hike", "hiking",
        "bike", "cycling", "kayak", "outdoor rec", "odr", "camp",
        "camping", "fishing", "hunting", "park", "trail", "ski", "snowshoe",
        "skating", "open skate", "ice skate", "ice skating", "tubing",
        "archery", "paintball", "winter park",
    ]):
        cats.add("Outdoors & Rec")

    if is_non_sport_game or _has_any_word(hay, [
        "dinner", "brunch", "breakfast", "lunch", "bbq", "brewery", "beer", "wine",
        "tasting", "pub crawl", "coffee", "cocoa", "food truck", "happy hour",
        "buffet", "steak", "taco", "bingo", "mixer", "social", "rockers", "bistro",
        "bar", "banquet", "chili", "fish fry", "luau", "party", "poker",
    ]):
        cats.add("Food & Social")

    if source_id in ("nd-state-fair", "downtown-minot", "citizens-alley") or _has_any_word(hay, [
        "fair", "expo", "festival", "market", "farmers market", "flea market", "parade",
        "craft show", "vendor", "downtown", "citizens alley", "fundraiser", "volunteer",
        "charity", "blood drive", "civic", "community", "meeting", "workshop", "class",
        "seminar", "conference", "career", "job fair", "holiday", "celebration",
    ]):
        cats.add("Community & Fair")

    cost_low = (cost or "").strip().lower()
    if (
        cost_low in ("free", "$0", "0", "$0.00", "no cost")
        or _has_any_word(hay, ["free admission", "free event", "free to attend", "free book day"])
        or "open to the public for free" in hay
        or source_id == "minot-library"
    ):
        cats.add("Free")

    if not cats:
        cats.add("Community & Fair")

    return [c for c in VALID_CATEGORIES if c in cats]


WORSHIP_TITLE_PATTERNS = [
    re.compile(r"\bworship\b", re.I),
    re.compile(r"\b(?:church|sunday|midweek|evening|morning|candlelight|sunrise|christmas eve|good friday|easter|holy week|advent|lenten|prayer|memorial)\s+service\b", re.I),
    re.compile(r"\b(?:ash wednesday|maundy thursday|holy communion|vespers|midnight mass|holy mass|catholic mass|shabbat service|jummah|bible study|sunday school|prayer meeting|prayer vigil|sermon|devotional|catechism)\b", re.I),
]

RELIGIOUS_VENUE_RE = re.compile(r"\b(?:church|parish|cathedral|synagogue|mosque|temple|chapel|lutheran|baptist|methodist|catholic|presbyterian|episcopal|assemblies of god)\b", re.I)


def is_religious_worship_service(title: str, venue: str = "", description: str = "") -> bool:
    """Filter out strictly religious worship/liturgical services while keeping general community events hosted at churches."""
    t = (title or "").strip()
    if not t:
        return False
    if any(pat.search(t) for pat in WORSHIP_TITLE_PATTERNS):
        return True
    # Catch generic "<Holiday> Service" when hosted at a religious venue (without catching "community service" or "service member")
    if (
        re.search(r"\bservice\b", t, re.I)
        and not re.search(r"\b(?:community|customer|military|air force|public|food|career|tax|shuttle)\s+service|\bservice\s+(?:member|dog|project|day)\b", t, re.I)
        and RELIGIOUS_VENUE_RE.search(f"{t} {venue}")
    ):
        return True
    return False


BARE_HOLIDAY_NOTICE_RE = re.compile(
    r"^(?:"
    r"afgsc\s+family\s+day|family\s+day|down\s+day|goal\s+day|"
    r"new\s+year'?s?\s+day|martin\s+luther\s+king(?:\s+jr\.?)?\s+day|mlk\s+day|"
    r"presidents?'?\s+day|memorial\s+day|juneteenth(?:\s+national\s+independence\s+day)?|"
    r"independence\s+day|4th\s+of\s+july|labor\s+day|columbus\s+day|"
    r"indigenous\s+peoples?'?\s+day|veterans?'?\s+day|thanksgiving(?:\s+day)?|"
    r"christmas\s+eve|christmas\s+day|holiday\s+closure|facility\s+closed|closed"
    r")$",
    re.I,
)


def is_holiday_or_closure_notice(
    title: str,
    description: str = "",
    raw_categories: Optional[List[str]] = None,
    all_day: bool = False,
) -> bool:
    """Filter out bare holiday/family-day/closure calendar notices that are not actual attendable events."""
    t_norm = re.sub(r"\s+", " ", (title or "").replace("’", "'").replace("‘", "'")).strip()
    if not t_norm:
        return False
    if any((c or "").strip().lower() == "closures" for c in (raw_categories or [])):
        return True
    desc_low = (description or "").strip().lower()
    if desc_low.startswith("for all 5 fss holiday hours of operation"):
        return True
    if all_day and BARE_HOLIDAY_NOTICE_RE.match(t_norm):
        return True
    return False


def _load_exclusions() -> List[Dict[str, str]]:
    global _EXCLUSIONS_CACHE
    if _EXCLUSIONS_CACHE is not None:
        return _EXCLUSIONS_CACHE
    if not EXCLUSIONS_PATH.exists():
        _EXCLUSIONS_CACHE = []
        return _EXCLUSIONS_CACHE
    try:
        data = json.loads(EXCLUSIONS_PATH.read_text(encoding="utf-8"))
        _EXCLUSIONS_CACHE = [x for x in (data.get("exclusions") or []) if isinstance(x, dict)]
    except Exception:
        _EXCLUSIONS_CACHE = []
    return _EXCLUSIONS_CACHE


def is_manually_excluded(title: str, ymd: str) -> bool:
    t_low = (title or "").lower()
    for rule in _load_exclusions():
        rule_date = (rule.get("date") or "").strip()
        rule_title = (rule.get("title_contains") or "").strip().lower()
        if rule_date and rule_date != ymd:
            continue
        if rule_title and rule_title in t_low:
            return True
    return False


def make_event(
    *,
    source_id: str,
    source_name: str,
    source_url: str,
    title: str,
    start: Any,
    end: Any = None,
    all_day: bool = False,
    venue: str = "",
    address: str = "",
    description: str = "",
    url: str = "",
    image: str = "",
    cost: str = "",
    raw_categories: Optional[List[str]] = None,
    source_event_id: str = "",
    force_scope: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    clean_title = strip_html(title, max_len=160)
    if not clean_title:
        return None

    clean_venue = strip_html(venue, max_len=120)
    clean_desc = strip_html(description, max_len=320)
    if is_religious_worship_service(clean_title, clean_venue, clean_desc):
        return None
    if is_holiday_or_closure_notice(clean_title, clean_desc, raw_categories, bool(all_day)):
        return None

    start_dt = to_minot_dt(start)
    if not start_dt:
        return None
    if is_manually_excluded(clean_title, start_dt.strftime("%Y-%m-%d")):
        return None
    end_dt = to_minot_dt(end) if end else None
    if end_dt and end_dt < start_dt:
        end_dt = None

    clean_address = strip_html(address, max_len=160)
    clean_cost = strip_html(cost, max_len=40)

    scope = force_scope or classify_scope(source_id, clean_title, clean_venue, clean_address, clean_desc)
    categories = classify_categories(
        source_id=source_id,
        title=clean_title,
        description=clean_desc,
        venue=clean_venue,
        raw_categories=raw_categories,
        cost=clean_cost,
    )

    uid_seed = f"{source_id}|{source_event_id or clean_title}|{start_dt.isoformat()}"
    event_id = hashlib.sha1(uid_seed.encode("utf-8")).hexdigest()[:12]

    safe_link = sanitize_url(url) or sanitize_url(source_url)
    safe_img = sanitize_url(image, require_https=True)

    return {
        "id": event_id,
        "title": clean_title,
        "start": start_dt.isoformat(),
        "end": end_dt.isoformat() if end_dt else None,
        "date": start_dt.strftime("%Y-%m-%d"),
        "all_day": bool(all_day),
        "scope": scope,
        "venue": clean_venue,
        "address": clean_address,
        "description": clean_desc,
        "url": safe_link,
        "image": safe_img,
        "cost": clean_cost,
        "categories": categories,
        "source_id": source_id,
        "source_name": source_name,
    }


SOURCE_PRIORITY = {
    "5fss": 100,
    "mrpc": 95,
    "nd-state-fair": 90,
    "minot-parks": 85,
    "minot-library": 85,
    "downtown-minot": 85,
    "msu-beavers": 85,
    "minotauros": 85,
    "magic-city-discovery": 80,
    "visit-minot": 75,
    "northern-sentry": 70,
}


def deduplicate_and_filter(
    events: List[Dict[str, Any]],
    now: Optional[datetime] = None,
    days_ahead: int = 120,
) -> List[Dict[str, Any]]:
    """Drop past events, keep up to `days_ahead` days, and merge cross-source duplicates."""
    now = now or datetime.now(MINOT_TZ)
    start_floor = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end_ceiling = start_floor + timedelta(days=days_ahead)

    kept: List[Dict[str, Any]] = []
    for ev in events:
        sdt = to_minot_dt(ev["start"])
        edt = to_minot_dt(ev.get("end")) if ev.get("end") else None
        if not sdt:
            continue
        effective_end = edt or (sdt + timedelta(hours=3))
        if effective_end < start_floor:
            continue
        if sdt > end_ceiling:
            continue
        kept.append(ev)

    # Deduplicate by (date, normalized_title_key)
    buckets: Dict[tuple, Dict[str, Any]] = {}
    for ev in kept:
        key = (ev["date"], normalize_title_key(ev["title"])[:42])
        if key not in buckets:
            buckets[key] = ev
            continue

        existing = buckets[key]
        p_new = SOURCE_PRIORITY.get(ev["source_id"], 50)
        p_old = SOURCE_PRIORITY.get(existing["source_id"], 50)

        # Merge categories and pick richer metadata
        merged_cats = [c for c in VALID_CATEGORIES if c in set(existing["categories"]) | set(ev["categories"])]
        winner, loser = (ev, existing) if p_new > p_old else (existing, ev)
        if not winner["description"] and loser["description"]:
            winner["description"] = loser["description"]
        if not winner["venue"] and loser["venue"]:
            winner["venue"] = loser["venue"]
        if not winner["image"] and loser["image"]:
            winner["image"] = loser["image"]
        if not winner["cost"] and loser["cost"]:
            winner["cost"] = loser["cost"]
        if winner["scope"] == "off-base" and loser["scope"] == "on-base":
            winner["scope"] = "on-base"
        winner["categories"] = merged_cats
        buckets[key] = winner

    result = list(buckets.values())
    result.sort(key=lambda e: (e["start"], e["title"].lower()))
    return result
