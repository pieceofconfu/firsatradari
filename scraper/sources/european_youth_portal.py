"""Avrupa Gençlik Portalı (European Youth Portal / ESC) açık ilan adaptörü."""

from __future__ import annotations

from bs4 import BeautifulSoup

from scraper.models import RawOpportunity
from scraper.sources.base import extract_deadline_from_text, safe_get


EYP_SEARCH_URL = "https://youth.europa.eu/go-abroad/volunteering/opportunities_en"


def parse_eyp_html(html: str, limit: int = 12) -> list[RawOpportunity]:
    """EYP ilan kartlarını ayrıştırır; yapı değişirse boş liste döner."""
    soup = BeautifulSoup(html, "lxml")
    cards = soup.select("article, .views-row, .opportunity-card")
    results: list[RawOpportunity] = []

    for card in cards[:limit]:
        link_el = card.select_one("a[href]")
        if not link_el:
            continue
        title = link_el.get_text(" ", strip=True)
        href = link_el.get("href", "").strip()
        if not title or not href:
            continue

        full_url = href if href.startswith("http") else f"https://youth.europa.eu{href}"
        body_text = card.get_text(" ", strip=True)
        deadline = extract_deadline_from_text(body_text, default_days_ahead=35)

        results.append(
            RawOpportunity(
                source_name="Avrupa Gençlik Portalı (ESC)",
                source_url=full_url,
                title=title,
                description=body_text[:450],
                country="Europe",
                deadline=deadline,
                program_type_hint="ESC Gönüllülük",
                funding_status="Tam Fonlu / Ücretsiz",
                funding_items=["accommodation", "travel", "food", "pocket money"],
                age_min=18,
                age_max=30,
                eligible_countries=["Turkey", "Programme Countries"],
                visa_support="Vize Desteği Var",
                sending_org_required=True,
                verified=True,
            )
        )

    return results


def fetch_european_youth_portal(timeout: int = 15) -> list[RawOpportunity]:
    """European Youth Portal açık fırsatlarını çeker."""
    response = safe_get(EYP_SEARCH_URL, timeout=timeout)
    return parse_eyp_html(response.text)
