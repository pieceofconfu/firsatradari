"""Program süresi ve başlangıç tarihi ayrıştırıcı (İngilizce + Türkçe)."""

from __future__ import annotations

from datetime import date, timedelta
import re


MONTHS_ALL: dict[str, int] = {
    # İngilizce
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
    # Türkçe
    "ocak": 1, "oca": 1,
    "şubat": 2, "subat": 2, "şub": 2,
    "mart": 3,
    "nisan": 4, "nis": 4,
    "mayıs": 5, "mayis": 5,
    "haziran": 6, "haz": 6,
    "temmuz": 7, "tem": 7,
    "ağustos": 8, "agustos": 8, "ağu": 8,
    "eylül": 9, "eylul": 9, "eyl": 9,
    "ekim": 10, "eki": 10,
    "kasım": 11, "kasim": 11, "kas": 11,
    "aralık": 12, "aralik": 12, "ara": 12,
}

UNIT_TO_DAYS: dict[str, int] = {
    "day": 1, "days": 1, "gün": 1, "gun": 1, "iş günü": 1, "is gunu": 1,
    "week": 7, "weeks": 7, "hafta": 7,
    "month": 30, "months": 30, "ay": 30,
    "year": 365, "years": 365, "yıl": 365, "yil": 365,
}

_UNIT_PATTERN = r"(?:iş\s+günü|is\s+gunu|days?|weeks?|months?|years?|gün|gun|hafta|ay|yıl|yil)"

# Süre aralığı veya tekil süre (ör. "2-4 weeks", "7 to 10 days", "6 months", "20–30 İş Günü")
DURATION_RE = re.compile(
    rf"\b(\d{{1,3}})\s*(?:(?:-|–|—|to)\s*(\d{{1,3}}))?\s*({_UNIT_PATTERN})\b",
    re.IGNORECASE,
)

# "10-18 June 2027" veya "10–18 Haziran 2027"
RANGE_DMY_SAME_MONTH_RE = re.compile(
    r"\b(\d{1,2})\s*(?:-|–|—|to)\s*(\d{1,2})\s+([A-Za-zÇĞİÖŞÜçğıöşü]{3,12}),?\s+(202\d)\b",
    re.IGNORECASE,
)

# "June 10-18, 2027"
RANGE_MDY_SAME_MONTH_RE = re.compile(
    r"\b([A-Za-zÇĞİÖŞÜçğıöşü]{3,12})\s+(\d{1,2})\s*(?:-|–|—|to)\s*(\d{1,2}),?\s+(202\d)\b",
    re.IGNORECASE,
)

# "28 June - 5 July 2027"
RANGE_CROSS_MONTH_RE = re.compile(
    r"\b(\d{1,2})\s+([A-Za-zÇĞİÖŞÜçğıöşü]{3,12})\s*(?:-|–|—|to)\s*(\d{1,2})\s+([A-Za-zÇĞİÖŞÜçğıöşü]{3,12}),?\s+(202\d)\b",
    re.IGNORECASE,
)

# "15.06.2027 - 25.06.2027" veya "15/06/2027 – 25/06/2027"
RANGE_NUMERIC_EU_RE = re.compile(
    r"\b(\d{1,2})[./](\d{1,2})[./](202\d)\s*(?:-|–|—|to)\s*(\d{1,2})[./](\d{1,2})[./](202\d)\b",
    re.IGNORECASE,
)

# Açık başlangıç bağlamı ("Start date: 15 June 2027", "Dates: 2027-06-15", "Başlangıç: 15.06.2027")
START_CONTEXT_RE = re.compile(
    r"(?:start\s*date|starts?\s*(?:on|from)?|starting|begins?\s*(?:on)?|program\s*dates?|project\s*dates?|activity\s*dates?|event\s*dates?|training\s*dates?|dates?|when|başlangıç(?:\s*tarihi)?|program\s*tarih(?:i|leri)?)"
    r"[:\s\-–]{0,20}"
    r"(\d{4}-\d{2}-\d{2}|\d{1,2}[./]\d{1,2}[./]202\d|\d{1,2}\s+[A-Za-zÇĞİÖŞÜçğıöşü]{3,12},?\s+202\d|[A-Za-zÇĞİÖŞÜçğıöşü]{3,12}\s+\d{1,2},?\s+202\d)",
    re.IGNORECASE,
)


# Yaş aralığı ("18-25 years", "aged 16 to 24", "18–30 yaş", "between 18 and 35")
AGE_RANGE_RE = re.compile(
    r"(?:(?:aged?|ages|between|yaş(?:\s+aralığı)?)\s*)?\b(\d{2})\s*(?:-|–|—|to|and)\s*(\d{2})\s*(?:years?(?:\s+old)?|yaş)\b",
    re.IGNORECASE,
)

# Üst yaş sınırı ("under 35", "up to 35 years", "35 yaş altı")
AGE_MAX_ONLY_RE = re.compile(
    r"(?:\b(?:under|up\s+to|below|max(?:imum)?\s+age(?:\s+of)?)\s+(\d{2})\b(?:\s*years?)?|\b(\d{2})\s*yaş(?:\s+ve)?\s+altı\b)",
    re.IGNORECASE,
)


def extract_age_range_from_text(text: str) -> tuple[int | None, int | None]:
    """Metinden açık yaş aralığını (age_min, age_max) olarak çıkarır; yoksa (None, None) döner."""
    lowered = _lower_tr(text)
    if not lowered.strip():
        return None, None

    m = AGE_RANGE_RE.search(lowered)
    if m:
        low, high = int(m.group(1)), int(m.group(2))
        if 13 <= low <= high <= 65:
            return low, high

    m_max = AGE_MAX_ONLY_RE.search(lowered)
    if m_max:
        raw_val = m_max.group(1) or m_max.group(2)
        if raw_val:
            high = int(raw_val)
            if 16 <= high <= 65:
                return 18, high

    return None, None


def _lower_tr(text: str) -> str:
    """Türkçe İ/I harflerini birleştirici nokta üretmeden küçük harfe çevirir."""
    return (text or "").replace("İ", "i").replace("I", "ı").lower()


def _safe_date(year: int, month: int, day: int) -> date | None:
    try:
        return date(year, month, day)
    except ValueError:
        return None


def _parse_single_date(token: str) -> date | None:
    cleaned = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", (token or "").strip(), flags=re.IGNORECASE)
    cleaned = cleaned.replace(",", "").strip()
    if not cleaned:
        return None

    iso = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", cleaned)
    if iso:
        return _safe_date(int(iso.group(1)), int(iso.group(2)), int(iso.group(3)))

    eu = re.match(r"^(\d{1,2})[./](\d{1,2})[./](202\d)$", cleaned)
    if eu:
        return _safe_date(int(eu.group(3)), int(eu.group(2)), int(eu.group(1)))

    parts = cleaned.split()
    if len(parts) != 3:
        return None

    p0, p1, p2 = parts
    if not p2.isdigit():
        return None
    year = int(p2)

    if p0.lower() in MONTHS_ALL and p1.isdigit():
        return _safe_date(year, MONTHS_ALL[p0.lower()], int(p1))
    if p1.lower() in MONTHS_ALL and p0.isdigit():
        return _safe_date(year, MONTHS_ALL[p1.lower()], int(p0))
    return None


def _is_plausible_program_date(candidate: date, ref_today: date) -> bool:
    return ref_today - timedelta(days=30) <= candidate <= ref_today + timedelta(days=900)


def _extract_date_range(text: str) -> tuple[date, date] | None:
    """Metindeki ilk geçerli program tarih aralığını (start, end) olarak döner."""
    if not text:
        return None

    m = RANGE_NUMERIC_EU_RE.search(text)
    if m:
        s = _safe_date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        e = _safe_date(int(m.group(6)), int(m.group(5)), int(m.group(4)))
        if s and e and e >= s:
            return s, e

    m = RANGE_CROSS_MONTH_RE.search(text)
    if m:
        m1 = MONTHS_ALL.get(m.group(2).lower())
        m2 = MONTHS_ALL.get(m.group(4).lower())
        year = int(m.group(5))
        if m1 and m2:
            s = _safe_date(year, m1, int(m.group(1)))
            e = _safe_date(year, m2, int(m.group(3)))
            if s and e and e >= s:
                return s, e

    m = RANGE_DMY_SAME_MONTH_RE.search(text)
    if m:
        month = MONTHS_ALL.get(m.group(3).lower())
        year = int(m.group(4))
        if month:
            s = _safe_date(year, month, int(m.group(1)))
            e = _safe_date(year, month, int(m.group(2)))
            if s and e and e >= s:
                return s, e

    m = RANGE_MDY_SAME_MONTH_RE.search(text)
    if m:
        month = MONTHS_ALL.get(m.group(1).lower())
        year = int(m.group(4))
        if month:
            s = _safe_date(year, month, int(m.group(2)))
            e = _safe_date(year, month, int(m.group(3)))
            if s and e and e >= s:
                return s, e

    return None


def extract_start_date_from_text(
    text: str,
    deadline_iso: str = "",
    today: date | None = None,
) -> str:
    """Metinden program başlangıç tarihini YYYY-MM-DD biçiminde çıkarır; yoksa '' döner."""
    if not text or not text.strip():
        return ""

    ref_today = today or date.today()

    # 1. Açık başlangıç bağlamı (Start date / Dates / Başlangıç)
    for match in START_CONTEXT_RE.finditer(text):
        parsed = _parse_single_date(match.group(1))
        if parsed and _is_plausible_program_date(parsed, ref_today):
            return parsed.isoformat()

    # 2. Tarih aralığı ("10-18 June 2027") — genelde doğrudan program tarihleridir
    date_range = _extract_date_range(text)
    if date_range:
        start_d, _ = date_range
        if _is_plausible_program_date(start_d, ref_today) and start_d.isoformat() != deadline_iso:
            return start_d.isoformat()

    return ""


def extract_duration_from_text(text: str) -> str:
    """Metinden açık süre ifadesini veya tarih aralığı farkını çıkarır; yoksa '' döner."""
    if not text or not text.strip():
        return ""

    # 1. Önce açık süre ifadesi ("2-4 weeks", "10 days", "6 months")
    for match in DURATION_RE.finditer(_lower_tr(text)):
        low = int(match.group(1))
        high = int(match.group(2)) if match.group(2) else low
        unit_raw = re.sub(r"\s+", " ", match.group(3).strip())
        factor = UNIT_TO_DAYS.get(unit_raw)
        if not factor or low <= 0 or high < low:
            continue
        # Yaş aralığı ("18-30 years") veya aşırı büyük sayıları süre sanma
        if factor == 365 and high > 6:
            continue
        if factor == 30 and high > 48:
            continue
        if factor == 7 and high > 104:
            continue
        if factor == 1 and high > 365:
            continue
        if match.group(2):
            return f"{low}–{high} {match.group(3).strip()}"
        return f"{low} {match.group(3).strip()}"

    # 2. Tarih aralığı varsa gün sayısını hesapla
    date_range = _extract_date_range(text)
    if date_range:
        start_d, end_d = date_range
        span_days = (end_d - start_d).days + 1
        if 1 <= span_days <= 730:
            return f"{span_days} Gün"

    return ""


def parse_duration_days(duration_text: str) -> tuple[int | None, int | None]:
    """Süre metnini (min_gün, max_gün) çiftine çevirir; ayrıştırılamazsa (None, None) döner."""
    if not duration_text or not duration_text.strip():
        return None, None

    match = DURATION_RE.search(_lower_tr(duration_text))
    if not match:
        return None, None

    low = int(match.group(1))
    high = int(match.group(2)) if match.group(2) else low
    unit_key = re.sub(r"\s+", " ", match.group(3).strip())
    factor = UNIT_TO_DAYS.get(unit_key)
    if not factor or low <= 0 or high < low:
        return None, None

    return low * factor, high * factor
