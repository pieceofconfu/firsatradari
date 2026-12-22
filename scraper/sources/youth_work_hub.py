"""Yapılandırılabilir gençlik ve burs kaynakları (YouthWorkHub + özel RSS listesi)."""

from __future__ import annotations

import os

from bs4 import BeautifulSoup

from scraper.models import RawOpportunity
from scraper.sources.base import extract_deadline_from_text, parse_rss_items, safe_get


DEFAULT_FEEDS = [
    "https://youthworkhub.org/feed/",
]


def _get_configured_feeds() -> list[str]:
    raw_env = os.getenv("EXTRA_OPPORTUNITY_FEEDS", "").strip()
    if not raw_env:
        return list(DEFAULT_FEEDS)
    extra = [u.strip() for u in raw_env.split(",") if u.strip()]
    return list(dict.fromkeys([*DEFAULT_FEEDS, *extra]))


def fetch_youth_work_hub(timeout: int = 15) -> list[RawOpportunity]:
    """Yapılandırılmış RSS kaynaklarından fırsatları toplar; hata veren akışı atlar."""
    collected: list[RawOpportunity] = []
    last_error: Exception | None = None

    for feed_url in _get_configured_feeds():
        try:
            response = safe_get(feed_url, timeout=timeout)
            items = parse_rss_items(response.text, limit=10)
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            continue

        for item in items:
            clean_desc = BeautifulSoup(item["description"], "lxml").get_text(" ", strip=True)
            collected.append(
                RawOpportunity(
                    source_name="YouthWorkHub / Açık RSS",
                    source_url=item["link"],
                    title=item["title"],
                    description=clean_desc[:450],
                    country="Europe",
                    deadline=extract_deadline_from_text(clean_desc, default_days_ahead=30),
                    funding_items=["accommodation", "travel", "food"],
                    verified=True,
                )
            )

    if not collected and last_error is not None:
        raise last_error

    return collected
