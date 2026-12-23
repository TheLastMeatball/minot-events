"""Resilient standard-library HTTP helpers for Minot Events Hub scrapers."""

from __future__ import annotations

import json
import ssl
import time
import urllib.error
import urllib.request
from typing import Any, Dict, Optional

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; MinotEventsHubBot/1.0; "
        "+https://github.com/minot-events-hub)"
    ),
    "Accept": "application/json, text/calendar, text/html, application/xml;q=0.9, */*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

SSL_CTX = ssl.create_default_context()


def fetch_text(
    url: str,
    *,
    headers: Optional[Dict[str, str]] = None,
    timeout: int = 20,
    retries: int = 2,
    max_bytes: int = 4_000_000,
) -> str:
    merged = dict(DEFAULT_HEADERS)
    if headers:
        merged.update(headers)

    last_err: Optional[Exception] = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=merged)
            with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
                raw = resp.read(max_bytes)
                return raw.decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code in (400, 401, 403, 404, 410):
                raise
        except Exception as e:
            last_err = e
        if attempt < retries:
            time.sleep(1.5 * (attempt + 1))

    assert last_err is not None
    raise last_err


def fetch_json(url: str, *, headers: Optional[Dict[str, str]] = None, timeout: int = 20) -> Any:
    hdrs = {"Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    text = fetch_text(url, headers=hdrs, timeout=timeout)
    return json.loads(text)
