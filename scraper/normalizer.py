"""Ham fırsatları doğrular, süresi dolanları eler, Türkiye uygunluğunu işaretler ve Türkçeleştirir."""

from __future__ import annotations

from datetime import date, datetime, timezone
import hashlib
import re

from scraper.fx import eur_to_try_approx
from scraper.localizer import (
    build_details_tr,
    build_summary_tr,
    detect_category,
    detect_education_levels,
    detect_engineering_branches,
    detect_funding_status,
    detect_health_branches,
    detect_program_type,
    detect_teacher_tracks,
    localize_city,
    localize_duration,
    localize_funding_badges,
    localize_language_requirement,
    localize_title,
    resolve_country,
    resolve_visa_category,
)
from scraper.models import FxRates, Opportunity, RawOpportunity
from scraper.schedule_parser import (
    extract_age_range_from_text,
    extract_duration_from_text,
    extract_start_date_from_text,
    parse_duration_days,
)


TURKEY_ALIASES = {"tr", "turkey", "türkiye", "turkiye", "all", "worldwide", "global", "programme countries", "erasmus+"}
EU_ONLY_MARKERS = (
    "eu citizens only",
    "only eu nationals",
    "only for eu residents",
    "restricted to eu member states",
    "sadece ab vatandaşları",
)

NON_TURKEY_REGION_MARKERS = (
    "across africa",
    "african citizens",
    "african nationals",
    "african youth",
    "sub-saharan africa",
    "u.s. citizens only",
    "us citizens only",
    "american citizens only",
    "canadian citizens only",
    "uk citizens only",
    "indian nationals only",
    "nigerian students only",
)


def parse_iso_date(date_str: str) -> date | None:
    """YYYY-MM-DD, DD.MM.YYYY veya DD/MM/YYYY formatlarını date nesnesine çevirir."""
    cleaned = (date_str or "").strip()
    if not cleaned:
        return None

    # ISO timestamp gelirse ilk 10 karakteri al
    iso_match = re.match(r"^(\d{4})-(\d{2})-(\d{2})", cleaned)
    if iso_match:
        try:
            return date(int(iso_match.group(1)), int(iso_match.group(2)), int(iso_match.group(3)))
        except ValueError:
            return None

    for fmt in ("%d.%m.%Y", "%d/%m/%Y", "%Y/%m/%d", "%d %B %Y", "%B %d, %Y"):
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue
    return None


def is_expired(deadline_iso: str, today: date | None = None) -> bool:
    """Son başvuru tarihi bugünden önceyse True döner."""
    parsed = parse_iso_date(deadline_iso)
    if parsed is None:
        return True
    ref_today = today or datetime.now(timezone.utc).date()
    return parsed < ref_today


def evaluate_turkey_eligibility(raw: RawOpportunity, program_type: str) -> tuple[bool, str]:
    """Türkiye'den başvuru uygunluğunu ve kapsam etiketini belirler."""
    if raw.turkey_eligible_override is not None:
        scope = "Türkiye'ye Açık" if raw.turkey_eligible_override else "Sadece AB"
        return raw.turkey_eligible_override, scope

    combined = f"{raw.title} {raw.description}".lower()
    if raw.eu_only or any(marker in combined for marker in EU_ONLY_MARKERS):
        return False, "Sadece AB"
    if any(marker in combined for marker in NON_TURKEY_REGION_MARKERS):
        return False, "Bölge Kısıtlı (TR Dışı)"

    if raw.eligible_countries:
        lowered_countries = {c.strip().lower() for c in raw.eligible_countries}
        if lowered_countries & TURKEY_ALIASES:
            return True, "Türkiye'ye Açık"
        return False, "Sadece AB"

    # Türkiye Erasmus+ ve ESC Program Ülkesi (Programme Country) statüsündedir.
    if program_type in ("ESC Gönüllülük", "Gençlik Değişimi"):
        return True, "Türkiye'ye Açık"

    if any(k in combined for k in ("international students", "open to all", "worldwide", "türkiye", "turkey")):
        return True, "Herkese Açık"

    return True, "Türkiye'ye Açık"


def _make_stable_id(title_tr: str, country_code: str, deadline_iso: str, source_url: str) -> str:
    slug_base = re.sub(r"[^a-z0-9]+", "-", title_tr.lower()).strip("-")[:28]
    digest = hashlib.sha1(f"{source_url}|{deadline_iso}".encode("utf-8")).hexdigest()[:8]
    return f"{country_code.lower()}-{slug_base}-{digest}"


def _resolve_sending_org(raw: RawOpportunity, program_type: str) -> tuple[bool, str]:
    required = raw.sending_org_required
    if required is None:
        required = program_type == "ESC Gönüllülük"

    if required:
        note = (
            "Evet — Türkiye'den akredite bir Gönderici Kuruluş (Sending Organization) gerekir. "
            "Avrupa Gençlik Portalı veya Ulusal Ajans veri tabanından tamamen ücretsiz bulunabilir."
        )
        return True, note

    note = "Hayır — Gönderici kuruluş şartı olmadan doğrudan bireysel başvuru yapılabilir."
    return False, note


def normalize_opportunity(
    raw: RawOpportunity,
    fx: FxRates,
    today: date | None = None,
    scraped_at_iso: str | None = None,
) -> Opportunity | None:
    """Tek bir ham fırsatı doğrular, süresi geçmişse None döner, geçerliyse yerelleştirir."""
    if not raw.title.strip() or not raw.source_url.strip():
        return None

    deadline_date = parse_iso_date(raw.deadline)
    if deadline_date is None:
        return None

    ref_today = today or datetime.now(timezone.utc).date()
    if deadline_date < ref_today:
        return None

    deadline_iso = deadline_date.isoformat()
    raw_text_for_schedule = f"{raw.title} {raw.description}"
    start_date_obj = parse_iso_date(raw.start_date)
    if start_date_obj is None:
        inferred_start = extract_start_date_from_text(
            raw_text_for_schedule,
            deadline_iso=deadline_iso,
            today=ref_today,
        )
        start_date_obj = parse_iso_date(inferred_start)
    start_date_iso = start_date_obj.isoformat() if start_date_obj else ""

    program_type = detect_program_type(raw)
    category = detect_category(raw)
    health_branches = detect_health_branches(raw, category)
    engineering_branches = detect_engineering_branches(raw, category)
    teacher_tracks = detect_teacher_tracks(raw, category)
    country_code, country_tr, country_flag, is_schengen = resolve_country(raw.country)
    location_scope = (
        raw.location_scope
        if raw.location_scope in ("Yurt İçi", "Yurt Dışı")
        else ("Yurt İçi" if country_code == "TR" else "Yurt Dışı")
    )
    city_tr = localize_city(raw.city)
    effective_raw_duration = (raw.duration or "").strip() or extract_duration_from_text(
        raw_text_for_schedule
    )
    duration_estimated = not bool(effective_raw_duration)
    duration_tr = localize_duration(effective_raw_duration, program_type)
    duration_min_days, duration_max_days = parse_duration_days(duration_tr)

    inferred_age_min, inferred_age_max = (
        extract_age_range_from_text(raw_text_for_schedule)
        if raw.age_min is None and raw.age_max is None
        else (None, None)
    )
    default_age_min = 22 if category == "Öğretmen & Okul" else 18
    default_age_max = 65 if category == "Öğretmen & Okul" else 30
    age_min = raw.age_min if raw.age_min is not None else (inferred_age_min or default_age_min)
    age_max = raw.age_max if raw.age_max is not None else (inferred_age_max or default_age_max)
    age_label = f"{age_min}-{age_max} yaş"

    education_levels = detect_education_levels(raw, age_min, age_max, program_type)
    funding_badges = localize_funding_badges(raw, program_type)
    funding_status = detect_funding_status(raw, funding_badges)
    turkey_eligible, eligibility_scope = evaluate_turkey_eligibility(raw, program_type)
    visa_category, green_passport_friendly, visa_cost_covered = resolve_visa_category(
        raw, is_schengen, program_type, location_scope=location_scope
    )
    language_req = localize_language_requirement(raw, program_type)
    sending_org_required, sending_org_note = _resolve_sending_org(raw, program_type)

    title_tr = localize_title(raw, country_tr, city_tr, program_type)
    summary_tr = build_summary_tr(raw, country_tr, city_tr, program_type, funding_status, duration_tr)
    details_tr = build_details_tr(
        raw,
        country_tr=country_tr,
        city_tr=city_tr,
        program_type=program_type,
        age_label=age_label,
        education_levels=education_levels,
        language_req=language_req,
        turkey_eligible=turkey_eligible,
        funding_badges=funding_badges,
        travel_grant_eur=raw.travel_grant_eur,
        pocket_money_eur=raw.pocket_money_eur,
        pocket_money_period=raw.pocket_money_period,
        fx=fx,
        green_passport_friendly=green_passport_friendly,
        visa_cost_covered=visa_cost_covered,
        sending_org_required=sending_org_required,
        sending_org_note=sending_org_note,
    )

    tags = list(dict.fromkeys([
        *raw.tags,
        *(["Sağlık"] if category == "Sağlık" else []),
        *(["Mühendislik"] if category == "Mühendislik" else []),
        *(["Öğretmen & Okul"] if category == "Öğretmen & Okul" else []),
        location_scope,
        program_type,
        funding_status.split(" / ")[0],
        eligibility_scope,
    ]))

    now_iso = scraped_at_iso or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return Opportunity(
        id=_make_stable_id(title_tr, country_code, deadline_iso, raw.source_url),
        title_tr=title_tr,
        source_name=raw.source_name,
        source_url=raw.source_url.strip(),
        program_type=program_type,
        education_levels=education_levels,
        funding_status=funding_status,
        funding_badges=funding_badges,
        country_code=country_code,
        country_tr=country_tr,
        country_flag=country_flag,
        city=city_tr,
        deadline=deadline_iso,
        start_date=start_date_iso,
        duration_tr=duration_tr,
        age_min=age_min,
        age_max=age_max,
        age_label=age_label,
        turkey_eligible=turkey_eligible,
        eligibility_scope=eligibility_scope,
        visa_category=visa_category,
        green_passport_friendly=green_passport_friendly,
        visa_cost_covered=visa_cost_covered,
        language_requirement=language_req,
        sending_org_required=sending_org_required,
        sending_org_note=sending_org_note,
        travel_grant_eur=raw.travel_grant_eur,
        travel_grant_try_approx=eur_to_try_approx(raw.travel_grant_eur, fx),
        pocket_money_eur=raw.pocket_money_eur,
        pocket_money_period=raw.pocket_money_period,
        pocket_money_try_approx=eur_to_try_approx(raw.pocket_money_eur, fx),
        summary_tr=summary_tr,
        details_tr=details_tr,
        image_url=(raw.image_url or "").strip(),
        tags=tags,
        verified=raw.verified,
        scraped_at=now_iso,
        category=category,
        location_scope=location_scope,
        health_branches=health_branches,
        engineering_branches=engineering_branches,
        teacher_tracks=teacher_tracks,
        fee_note=(raw.fee_note or "").strip(),
        duration_min_days=duration_min_days,
        duration_max_days=duration_max_days,
        duration_estimated=duration_estimated,
    )
