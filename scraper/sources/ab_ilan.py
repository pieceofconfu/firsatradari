"""AB-İlan (ab-ilan.com) Türkiye odaklı Erasmus+, ESC ve burs ilanları adaptörü."""

from __future__ import annotations

from bs4 import BeautifulSoup

from scraper.localizer import detect_city_from_text, detect_country_from_text
from scraper.models import RawOpportunity
from scraper.sources.base import extract_deadline_from_text, parse_rss_items, safe_get


AB_ILAN_RSS_URLS = (
    "https://www.ab-ilan.com/feed/",
    "https://www.ab-ilan.com/feed/?paged=2",
    "https://www.ab-ilan.com/feed/?paged=3",
)

INCLUDE_KEYWORDS = (
    "erasmus",
    "esc",
    "gönüllü",
    "gençlik",
    "burs",
    "staj",
    "yaz okulu",
    "kış okulu",
    "katılımcı çağrısı",
    "değişim",
    "fellowship",
    "avrupa dayanışma",
    "eğitim kursu",
)

EXCLUDE_KEYWORDS = (
    "personel alım",
    "işçi alım",
    "memur alım",
    "sürekli işçi",
    "ihale",
    "ipard",
    "satın alma",
    "uzman yardımcısı",
    "sözleşmeli personel",
)


def parse_ab_ilan_rss(xml_text: str, limit: int = 30) -> list[RawOpportunity]:
    """AB-İlan RSS akışından yalnızca öğrenci/gençlik fırsatlarını ayıklar."""
    items = parse_rss_items(xml_text, limit=limit)
    results: list[RawOpportunity] = []

    for item in items:
        title = item["title"]
        lowered = title.lower()
        if any(bad in lowered for bad in EXCLUDE_KEYWORDS):
            continue
        if not any(good in lowered for good in INCLUDE_KEYWORDS):
            continue

        clean_desc = BeautifulSoup(item["description"], "lxml").get_text(" ", strip=True)
        full_text = f"{title} {clean_desc}"
        country = detect_country_from_text(full_text)
        city = detect_city_from_text(full_text)
        deadline = extract_deadline_from_text(full_text, default_days_ahead=25)

        results.append(
            RawOpportunity(
                source_name="AB-İlan (Türkiye)",
                source_url=item["link"],
                title=title,
                description=clean_desc[:320] if clean_desc else f"Türkiye'den başvurulabilen güncel duyuru: {title}.",
                country=country,
                city=city,
                deadline=deadline,
                eligible_countries=["Turkey"],
                turkey_eligible_override=True,
                already_localized=True,
                verified=True,
            )
        )
    return results


def fetch_ab_ilan(timeout: int = 15) -> list[RawOpportunity]:
    """AB-İlan RSS sayfalarından güncel Türkçe fırsatları toplar."""
    collected: list[RawOpportunity] = []
    for url in AB_ILAN_RSS_URLS:
        try:
            resp = safe_get(url, timeout=timeout)
            collected.extend(parse_ab_ilan_rss(resp.text, limit=25))
        except Exception:  # noqa: BLE001
            continue
    return collected
