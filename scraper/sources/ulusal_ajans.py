"""Türkiye Ulusal Ajansı (ua.gov.tr) kamuya açık duyuru ve çağrı adaptörü."""

from __future__ import annotations

from bs4 import BeautifulSoup

from scraper.models import RawOpportunity
from scraper.sources.base import extract_deadline_from_text, safe_get


UA_ANNOUNCEMENTS_URL = "https://www.ua.gov.tr/haberler/"
RELEVANT_KEYWORDS = (
    "erasmus",
    "esc",
    "dayanışma",
    "gönüllülük",
    "gençlik",
    "burs",
    "staj",
    "çağrı",
    "başvuru",
    "discovereu",
)


def parse_ulusal_ajans_html(html: str, limit: int = 10) -> list[RawOpportunity]:
    """Ulusal Ajans duyurularından gençlere yönelik çağrıları filtreler."""
    soup = BeautifulSoup(html, "lxml")
    results: list[RawOpportunity] = []

    for link_el in soup.select("a[href]")[:120]:
        title = link_el.get_text(" ", strip=True)
        href = link_el.get("href", "").strip()
        if len(title) < 18 or not href:
            continue
        if not any(k in title.lower() for k in RELEVANT_KEYWORDS):
            continue

        full_url = href if href.startswith("http") else f"https://www.ua.gov.tr{href}"
        results.append(
            RawOpportunity(
                source_name="Türkiye Ulusal Ajansı",
                source_url=full_url,
                title=title,
                description=f"Türkiye Ulusal Ajansı resmi çağrısı: {title}.",
                country="Europe",
                city="Çeşitli Şehirler",
                deadline=extract_deadline_from_text(title, default_days_ahead=30),
                program_type_hint="Gençlik Değişimi",
                funding_status="Tam Fonlu / Ücretsiz",
                funding_items=["accommodation", "travel", "food"],
                eligible_countries=["Turkey"],
                turkey_eligible_override=True,
                already_localized=True,
                verified=True,
            )
        )
        if len(results) >= limit:
            break

    return results


def fetch_ulusal_ajans(timeout: int = 15) -> list[RawOpportunity]:
    """Türkiye Ulusal Ajansı duyuru sayfasını tarar."""
    response = safe_get(UA_ANNOUNCEMENTS_URL, timeout=timeout)
    return parse_ulusal_ajans_html(response.text)
