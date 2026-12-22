"""SALTO-YOUTH Avrupa Eğitim Takvimi açık ilan adaptörü (çok sayfalı)."""

from __future__ import annotations

from bs4 import BeautifulSoup

from scraper.localizer import detect_city_from_text, detect_country_from_text
from scraper.models import RawOpportunity
from scraper.sources.base import extract_deadline_from_text, parse_rss_items, safe_get


SALTO_RSS_URL = "https://www.salto-youth.net/tools/european-training-calendar/rss/"
SALTO_BROWSE_PAGES = (
    "https://www.salto-youth.net/tools/european-training-calendar/browse/",
    "https://www.salto-youth.net/tools/european-training-calendar/browse/?b_offset=10",
    "https://www.salto-youth.net/tools/european-training-calendar/browse/?b_offset=20",
    "https://www.salto-youth.net/tools/european-training-calendar/browse/?b_offset=30",
)


def parse_salto_rss(xml_text: str, limit: int = 20) -> list[RawOpportunity]:
    """SALTO-YOUTH RSS akışını ham fırsatlara dönüştürür."""
    items = parse_rss_items(xml_text, limit=limit)
    results: list[RawOpportunity] = []

    for item in items:
        clean_desc = BeautifulSoup(item["description"], "lxml").get_text(" ", strip=True)
        deadline = extract_deadline_from_text(clean_desc, default_days_ahead=25)
        country = detect_country_from_text(f"{item['title']} {clean_desc}")
        city = detect_city_from_text(f"{item['title']} {clean_desc}")
        results.append(
            RawOpportunity(
                source_name="SALTO-YOUTH (Erasmus+)",
                source_url=item["link"],
                title=item["title"],
                description=clean_desc[:450],
                country=country,
                city=city,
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


def parse_salto_browse_html(html: str) -> list[RawOpportunity]:
    """SALTO-YOUTH katalog sayfasındaki Erasmus+ eğitim/gençlik ilanlarını ayrıştırır."""
    soup = BeautifulSoup(html, "lxml")
    results: list[RawOpportunity] = []
    seen_urls: set[str] = set()

    for link_el in soup.select("a[href*='/european-training-calendar/training/']"):
        title = link_el.get_text(" ", strip=True)
        href = (link_el.get("href") or "").strip()
        if not title or len(title) < 8 or not href:
            continue
        full_url = href if href.startswith("http") else f"https://www.salto-youth.net{href}"
        if full_url in seen_urls:
            continue
        seen_urls.add(full_url)

        card_node = link_el.find_parent(["article", "li", "tr", "div"])
        card_text = card_node.get_text(" ", strip=True) if card_node else title
        country = detect_country_from_text(card_text)
        city = detect_city_from_text(card_text)
        deadline = extract_deadline_from_text(card_text, default_days_ahead=30)

        results.append(
            RawOpportunity(
                source_name="SALTO-YOUTH (Erasmus+)",
                source_url=full_url,
                title=title,
                description=card_text[:450],
                country=country,
                city=city,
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
    """SALTO-YOUTH çok sayfalı Erasmus+ katalog sayfalarını tarar."""
    collected: list[RawOpportunity] = []
    for url in SALTO_BROWSE_PAGES:
        try:
            response = safe_get(url, timeout=timeout)
            collected.extend(parse_salto_browse_html(response.text))
        except Exception:  # noqa: BLE001
            continue
    return collected
