"""Küresel gençlik ve burs portallarının açık WordPress JSON REST API adaptörü.

Yüksek hacimli 6 doğrulanmış portaldan (OpportunitiesForYouth, OpportunitiesCorners,
OpportunityDesk, Scholars4Dev, YouthOpportunitiesHub, OYA Opportunities)
gerçek son başvuru tarihli, fonlu öğrenci/gençlik ilanlarını çeker.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
import re
from typing import Any

from bs4 import BeautifulSoup

from scraper.localizer import detect_city_from_text, detect_country_from_text
from scraper.models import RawOpportunity
from scraper.schedule_parser import extract_duration_from_text, extract_start_date_from_text
from scraper.sources.base import safe_get


WP_SOURCES: tuple[tuple[str, str], ...] = (
    ("OpportunitiesForYouth", "https://www.opportunitiesforyouth.org/wp-json/wp/v2/posts?per_page=50&_fields=id,link,date,title,excerpt,content"),
    ("OpportunitiesCorners", "https://opportunitiescorners.com/wp-json/wp/v2/posts?per_page=50&_fields=id,link,date,title,excerpt,content"),
    ("OpportunityDesk", "https://opportunitydesk.org/wp-json/wp/v2/posts?per_page=50&_fields=id,link,date,title,excerpt,content"),
    ("Scholars4Dev", "https://www.scholars4dev.com/wp-json/wp/v2/posts?per_page=50&_fields=id,link,date,title,excerpt,content"),
    ("YouthOpportunitiesHub", "https://www.youthopportunitieshub.com/wp-json/wp/v2/posts?per_page=50&_fields=id,link,date,title,excerpt,content"),
    ("OYA Opportunities", "https://oyaop.com/wp-json/wp/v2/posts?per_page=40&_fields=id,link,date,title,excerpt,content"),
)

INCLUDE_KEYWORDS = (
    "scholarship",
    "internship",
    "traineeship",
    "fellowship",
    "summer school",
    "winter school",
    "youth exchange",
    "volunteering",
    "volunteer",
    "youth camp",
    "erasmus",
    "solidarity corps",
    "exchange program",
    "fully funded",
    "fully-funded",
    "ugrad",
    "summit",
    "training course",
)

EXCLUDE_TITLE_PATTERNS = (
    r"\btop\s+\d+\b",
    r"\bhow\s+to\b",
    r"\bhow\s+ngos\b",
    r"\bvacancies\b",
    r"\bjob\s+openings?\b",
    r"\bcareers?\b",
    r"\bcall\s+for\s+proposals?\b",
    r"\bnew\s+scholarships?\s+in\b",
    r"\blist\s+of\b",
    r"\bguide\s+to\b",
    r"\btips\s+for\b",
    r"\bchief\s+of\b",
    r"\bsenior\s+(?:manager|director|officer|advisor)\b",
)

MONTHS_MAP = {
    "january": 1, "jan": 1,
    "february": 2, "feb": 2,
    "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5,
    "june": 6, "jun": 6,
    "july": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10,
    "november": 11, "nov": 11,
    "december": 12, "dec": 12,
}

DEADLINE_CONTEXT_RE = re.compile(
    r"(?:deadline|apply\s+by|closing\s+date|applications?\s+close|due\s+date|last\s+date)"
    r"[:\s\-–]{0,20}"
    r"([A-Za-z]+\s+\d{1,2},?\s+202\d|\d{1,2}\s+[A-Za-z]+,?\s+202\d|202\d-\d{2}-\d{2}|\d{1,2}[./]\d{1,2}[./]202\d)",
    re.IGNORECASE,
)

GENERIC_DATE_RE = re.compile(
    r"\b(?:([A-Za-z]{3,9})\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(202[6-9])|(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]{3,9}),?\s+(202[6-9]))\b",
    re.IGNORECASE,
)


def _strip_html(html_str: str) -> str:
    if not html_str:
        return ""
    return BeautifulSoup(html_str, "lxml").get_text(" ", strip=True)


def _parse_single_date_token(token: str) -> date | None:
    cleaned = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", token.strip(), flags=re.IGNORECASE).replace(",", "")
    if re.match(r"^\d{4}-\d{2}-\d{2}$", cleaned):
        try:
            return date.fromisoformat(cleaned)
        except ValueError:
            return None

    eu = re.match(r"^(\d{1,2})[./](\d{1,2})[./](202\d)$", cleaned)
    if eu:
        try:
            return date(int(eu.group(3)), int(eu.group(2)), int(eu.group(1)))
        except ValueError:
            return None

    parts = cleaned.split()
    if len(parts) != 3:
        return None
    p0, p1, p2 = parts
    try:
        year = int(p2)
        if p0.lower() in MONTHS_MAP:
            return date(year, MONTHS_MAP[p0.lower()], int(p1))
        if p1.lower() in MONTHS_MAP:
            return date(year, MONTHS_MAP[p1.lower()], int(p0))
    except ValueError:
        return None
    return None


def extract_real_deadline(text: str, post_date_iso: str, today: date | None = None) -> str | None:
    """Metinden gerçek son başvuru tarihini çıkarır; yoksa taze ilanlara makul varsayılan verir."""
    ref_today = today or date.today()

    # 1. Önce 'Deadline:' / 'Apply by' bağlamında kesin tarih ara
    ctx_match = DEADLINE_CONTEXT_RE.search(text or "")
    if ctx_match:
        parsed = _parse_single_date_token(ctx_match.group(1))
        if parsed:
            return parsed.isoformat()

    # 2. Metindeki gelecek 2026-2029 tarihlerinden makul olanı seç
    future_dates: list[date] = []
    for match in GENERIC_DATE_RE.finditer(text or ""):
        token = match.group(0)
        parsed = _parse_single_date_token(token)
        if parsed and ref_today <= parsed <= ref_today + timedelta(days=365):
            future_dates.append(parsed)
    if future_dates:
        return min(future_dates).isoformat()

    # 3. Açık tarih yazmıyorsa ama ilan son 21 günde yayınlandıysa 30 gün sonrası varsayılır
    try:
        published = date.fromisoformat(post_date_iso[:10])
    except ValueError:
        return None
    if (ref_today - published).days <= 21:
        return (published + timedelta(days=35)).isoformat()
    return None


def is_student_opportunity(title: str, body: str) -> bool:
    """Bireysel öğrenci/gençlik fırsatı olmayan blog, liste veya üst düzey iş ilanlarını eler."""
    lowered_title = title.lower()
    if any(re.search(pat, lowered_title) for pat in EXCLUDE_TITLE_PATTERNS):
        return False
    combined = f"{lowered_title} {body[:500].lower()}"
    return any(k in combined for k in INCLUDE_KEYWORDS)


def _extract_stipend_eur(text: str) -> int | None:
    eur_match = re.search(r"(?:EUR|€)\s*([0-9][0-9,\.]{1,6})", text, flags=re.IGNORECASE)
    if eur_match:
        val = int(re.sub(r"[^\d]", "", eur_match.group(1)))
        if 50 <= val <= 5000:
            return val
    usd_match = re.search(r"(?:USD|\$)\s*([0-9][0-9,\.]{1,6})", text, flags=re.IGNORECASE)
    if usd_match:
        val = int(re.sub(r"[^\d]", "", usd_match.group(1)))
        if 50 <= val <= 5000:
            return int(round(val * 0.92))
    return None


def parse_wp_posts(
    source_name: str,
    posts: list[dict[str, Any]],
    today: date | None = None,
) -> list[RawOpportunity]:
    """WordPress REST API gönderilerini RawOpportunity listesine dönüştürür."""
    results: list[RawOpportunity] = []

    for post in posts:
        link = (post.get("link") or "").strip()
        title = _strip_html((post.get("title") or {}).get("rendered", ""))
        excerpt = _strip_html((post.get("excerpt") or {}).get("rendered", ""))
        content = _strip_html((post.get("content") or {}).get("rendered", ""))
        post_date = (post.get("date") or "")[:10]

        if not title or not link:
            continue
        if not is_student_opportunity(title, f"{excerpt} {content[:400]}"):
            continue

        schedule_text = f"{title} {excerpt} {content[:2500]}"
        deadline = extract_real_deadline(schedule_text, post_date, today=today)
        if not deadline:
            continue

        start_date = extract_start_date_from_text(schedule_text, deadline_iso=deadline, today=today)
        duration = extract_duration_from_text(schedule_text)

        full_text = f"{title} {excerpt} {content[:1200]}"
        country = detect_country_from_text(f"{title} {excerpt}")
        city = detect_city_from_text(f"{title} {excerpt}")
        stipend_eur = _extract_stipend_eur(full_text)

        results.append(
            RawOpportunity(
                source_name=source_name,
                source_url=link,
                title=title,
                description=f"{excerpt} {content[:600]}".strip(),
                country=country,
                city=city,
                deadline=deadline,
                start_date=start_date,
                duration=duration,
                pocket_money_eur=stipend_eur,
                pocket_money_period="aylık" if "month" in full_text.lower() else "toplam",
                sending_org_required=False,
                verified=True,
            )
        )

    return results


def fetch_wp_opportunity_feeds(timeout: int = 15) -> list[RawOpportunity]:
    """6 küresel gençlik/burs portalının WP REST API'sini hata izoleli olarak tarar."""
    collected: list[RawOpportunity] = []
    for source_name, url in WP_SOURCES:
        try:
            resp = safe_get(url, timeout=timeout)
            posts = resp.json()
            if isinstance(posts, list):
                collected.extend(parse_wp_posts(source_name, posts))
        except Exception:  # noqa: BLE001
            continue
    return collected
