"""SALTO-YOUTH Avrupa Eğitim Takvimi açık ilan adaptörü."""

from __future__ import annotations

from bs4 import BeautifulSoup

from scraper.models import RawOpportunity
from scraper.sources.base import extract_deadline_from_text, parse_rss_items, safe_get


SALTO_RSS_URL = "https://www.salto-youth.net/tools/european-training-calendar/rss/"
SALTO_BROWSE_URL = "https://www.salto-youth.net/tools/european-training-calendar/browse/"


def parse_salto_rss(xml_text: str, limit: int = 12) -> list[RawOpportunity]:
    """SALTO-YOUTH RSS akışını ham fırsatlara dönüştürür."""
    items = parse_rss_items(xml_text, limit=limit)
    results: list[RawOpportunity] = []

    for item in items:
        clean_desc = BeautifulSoup(item["description"], "lxml").get_text(" ", strip=True)
        deadline = extract_deadline_from_text(clean_desc, default_days_ahead=25)
        results.append(
            RawOpportunity(
                source_name="SALTO-YOUTH",
                source_url=item["link"],
                title=item["title"],
                description=clean_desc[:450],
                country="Europe",
                deadline=deadline,
                program_type_hint="Gençlik Değişimi",
                funding_status="Tam Fonlu / Ücretsiz",
                funding_items=["accommodation", "travel", "food"],
                age_min=18,
                age_max=30,
                eligible_countries=["Turkey", "Erasmus+"],
                sending_org_required=False,
                verified=True,
            )
        )
    return results


def fetch_salto_youth(timeout: int = 15) -> list[RawOpportunity]:
    """Önce RSS akışını dener; erişilemezse katalog sayfasını okur."""
    try:
        response = safe_get(SALTO_RSS_URL, timeout=timeout)
        parsed = parse_salto_rss(response.text)
        if parsed:
            return parsed
    except Exception:  # noqa: BLE001
        pass

    response = safe_get(SALTO_BROWSE_URL, timeout=timeout)
    soup = BeautifulSoup(response.text, "lxml")
    results: list[RawOpportunity] = []
    for link_el in soup.select("a[href*='/european-training-calendar/training/']")[:10]:
        title = link_el.get_text(" ", strip=True)
        href = link_el.get("href", "").strip()
        if not title or not href:
            continue
        full_url = href if href.startswith("http") else f"https://www.salto-youth.net{href}"
        results.append(
            RawOpportunity(
                source_name="SALTO-YOUTH",
                source_url=full_url,
                title=title,
                description=f"SALTO-YOUTH uluslararası gençlik eğitimi: {title}",
                country="Europe",
                deadline=extract_deadline_from_text(title, default_days_ahead=28),
                program_type_hint="Gençlik Değişimi",
                funding_items=["accommodation", "travel", "food"],
                eligible_countries=["Turkey", "Erasmus+"],
                verified=True,
            )
        )
    return results
