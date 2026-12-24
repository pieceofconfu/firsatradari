"""YouthWorksHub (youthworkshub.org) resmi JSON API adaptörü + özel RSS desteği.

`eligibleCountry=Türkiye` filtresiyle Türkiye'den başvurulabilen tüm aktif
Erasmus+, ESC gönüllülük, staj, burs, fellowship ve diğer gençlik ilanlarını
gerçek kapak görselleri (thumbnailUrl) ve son başvuru tarihleriyle çeker.
"""

from __future__ import annotations

from datetime import date, timedelta
import os
from typing import Any

from bs4 import BeautifulSoup

from scraper.models import RawOpportunity
from scraper.sources.base import extract_deadline_from_text, parse_rss_items, safe_get


YWH_API_BASE = "https://api.youthworkshub.org/api/posts"
YWH_WEB_BASE = "https://youthworkshub.org"

# (category_slug, program_type_hint, pages_to_fetch)
YWH_CATEGORIES: tuple[tuple[str, str, int], ...] = (
    ("erasmus-projects", "Gençlik Değişimi", 3),
    ("esc-projects", "ESC Gönüllülük", 3),
    ("internship", "Staj", 2),
    ("scholarships", "Burs", 2),
    ("fellowships", "Burs", 1),
    ("others", "Yaz Okulu", 1),
)


def parse_ywh_items(
    items: list[dict[str, Any]],
    program_type_hint: str,
    today: date | None = None,
) -> list[RawOpportunity]:
    """YouthWorksHub API 'items' dizisini RawOpportunity listesine çevirir."""
    ref_today = today or date.today()
    results: list[RawOpportunity] = []

    for item in items:
        if item.get("layout") and item.get("layout") != "opportunity":
            continue

        title = (item.get("title") or "").strip()
        slug = str(item.get("slug") or item.get("id") or "").strip()
        if not title or not slug:
            continue

        raw_deadline = (item.get("deadline") or "")[:10]
        if not raw_deadline:
            # 'ASAP' / 'Ongoing' ilanlar için taze yayınlandıysa 30 gün sonrası varsayılır
            post_date = (item.get("postDate") or "")[:10]
            try:
                published = date.fromisoformat(post_date)
                if (ref_today - published).days > 45:
                    continue
                raw_deadline = (ref_today + timedelta(days=30)).isoformat()
            except ValueError:
                continue

        excerpt = (item.get("excerpt") or "").strip()
        country = (item.get("country") or "").strip() or "Europe"
        city = (item.get("city") or "").strip()
        thumbnail = (item.get("thumbnailUrl") or "").strip()
        cat_slug = (item.get("categorySlug") or "").lower()
        raw_start_date = (item.get("startDate") or item.get("start_date") or "")[:10]
        raw_duration = str(item.get("duration") or "").strip()

        is_esc = cat_slug == "esc-projects" or program_type_hint == "ESC Gönüllülük"
        is_erasmus = cat_slug == "erasmus-projects"

        funding_items = (
            ["Konaklama", "Ulaşım", "Yemek", "Cep Harçlığı"]
            if is_esc
            else ["Konaklama", "Ulaşım", "Yemek"]
            if is_erasmus
            else ["Konaklama", "Ulaşım"]
        )

        results.append(
            RawOpportunity(
                source_name="YouthWorksHub",
                source_url=f"{YWH_WEB_BASE}/{slug}",
                title=title,
                description=excerpt[:500] or f"YouthWorksHub Türkiye'ye açık ilan: {title}",
                country=country,
                city=city,
                deadline=raw_deadline,
                start_date=raw_start_date,
                duration=raw_duration,
                program_type_hint=program_type_hint,
                funding_status="Tam Fonlu / Ücretsiz" if (is_esc or is_erasmus) else "",
                funding_items=funding_items,
                age_min=18,
                age_max=30,
                eligible_countries=["Turkey", "Programme Countries"],
                turkey_eligible_override=True,
                visa_support="Vize Desteği Var" if is_esc else "",
                sending_org_required=is_esc,
                image_url=thumbnail,
                verified=True,
            )
        )

    return results


def _fetch_extra_rss_feeds(timeout: int = 15) -> list[RawOpportunity]:
    raw_env = os.getenv("EXTRA_OPPORTUNITY_FEEDS", "").strip()
    if not raw_env:
        return []
    collected: list[RawOpportunity] = []
    for feed_url in [u.strip() for u in raw_env.split(",") if u.strip()]:
        try:
            response = safe_get(feed_url, timeout=timeout)
            for item in parse_rss_items(response.text, limit=15):
                clean_desc = BeautifulSoup(item["description"], "lxml").get_text(" ", strip=True)
                collected.append(
                    RawOpportunity(
                        source_name="Özel RSS Kaynağı",
                        source_url=item["link"],
                        title=item["title"],
                        description=clean_desc[:450],
                        country="Europe",
                        deadline=extract_deadline_from_text(clean_desc, default_days_ahead=30),
                        funding_items=["accommodation", "travel", "food"],
                        verified=True,
                    )
                )
        except Exception:  # noqa: BLE001
            continue
    return collected


def fetch_youth_work_hub(timeout: int = 15) -> list[RawOpportunity]:
    """YouthWorksHub resmi API'sinden Türkiye'ye açık fırsatları toplar."""
    collected: list[RawOpportunity] = []

    for cat_slug, program_hint, max_pages in YWH_CATEGORIES:
        for page in range(1, max_pages + 1):
            url = (
                f"{YWH_API_BASE}?eligibleCountry=T%C3%BCrkiye"
                f"&category={cat_slug}&pageSize=48&page={page}"
            )
            try:
                resp = safe_get(url, timeout=timeout)
                payload = resp.json()
            except Exception:  # noqa: BLE001
                break

            items = payload.get("items") or []
            if not items:
                break

            parsed = parse_ywh_items(items, program_type_hint=program_hint)
            collected.extend(parsed)

            # Sayfa tam dolmadıysa son sayfaya ulaşıldı
            if len(items) < 40:
                break

    collected.extend(_fetch_extra_rss_feeds(timeout=timeout))
    return collected
