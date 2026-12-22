"""Fırsatlardan paylaşıma hazır Türkçe Instagram, Telegram ve WhatsApp içerikleri üretir."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from scraper.models import Opportunity


def _format_deadline_tr(iso_date: str) -> str:
    parts = iso_date.split("-")
    if len(parts) != 3:
        return iso_date
    return f"{parts[2]}.{parts[1]}.{parts[0]}"


def _budget_line(opp: Opportunity) -> str:
    parts: list[str] = []
    if opp.travel_grant_eur:
        tl = f" (~{opp.travel_grant_try_approx:,} TL)".replace(",", ".") if opp.travel_grant_try_approx else ""
        parts.append(f"Ulaşım: {opp.travel_grant_eur}€{tl}")
    if opp.pocket_money_eur:
        tl = f" (~{opp.pocket_money_try_approx:,} TL)".replace(",", ".") if opp.pocket_money_try_approx else ""
        parts.append(f"Harçlık: {opp.pocket_money_period} {opp.pocket_money_eur}€{tl}")
    return " | ".join(parts)


def format_instagram_caption(opp: Opportunity, site_url: str = "https://firsatradari.github.io") -> str:
    """Instagram gönderi/hikaye açıklaması üretir."""
    badges = " • ".join(opp.funding_badges)
    budget = _budget_line(opp)
    budget_block = f"\n💶 {budget}" if budget else ""
    return (
        f"{opp.country_flag} {opp.title_tr}\n\n"
        f"📍 {opp.city}, {opp.country_tr} | ⏳ Süre: {opp.duration_tr}\n"
        f"🎯 Yaş / Düzey: {opp.age_label} ({', '.join(opp.education_levels)})\n"
        f"✅ Neler Ücretsiz: {badges}{budget_block}\n"
        f"🛂 Vize Notu: {opp.visa_category}\n"
        f"📅 Son Başvuru: {_format_deadline_tr(opp.deadline)}\n\n"
        f"👉 Ücretsiz başvuru detayları ve Türkiye rehberi biyografideki linkte: {site_url}\n\n"
        f"#FırsatRadarı #ErasmusPlus #ESCGönüllülük #YurtDışıFırsatları #ÜcretsizBurs #GençlikDeğişimi"
    )


def format_telegram_message(opp: Opportunity, site_url: str = "https://firsatradari.github.io") -> str:
    """Telegram kanalı için temiz Markdown/metin gönderisi üretir."""
    badges = ", ".join(opp.funding_badges)
    budget = _budget_line(opp)
    budget_line = f"\n💶 Destek: {budget}" if budget else ""
    return (
        f"{opp.country_flag} *{opp.title_tr}*\n"
        f"📌 Tür: {opp.program_type} | {opp.funding_status}\n"
        f"📍 Yer: {opp.city}, {opp.country_tr} ({opp.duration_tr})\n"
        f"🎓 Uygunluk: {opp.age_label} • {', '.join(opp.education_levels)} • {opp.eligibility_scope}\n"
        f"🎁 Kapsam: {badges}{budget_line}\n"
        f"🛂 Vize/Pasaport: {opp.visa_category}\n"
        f"⏰ Son Başvuru: {_format_deadline_tr(opp.deadline)}\n\n"
        f"🔗 Resmi Kaynak: {opp.source_url}\n"
        f"🧭 Tüm Türkiye'ye açık fırsatlar: {site_url}"
    )


def format_whatsapp_message(opp: Opportunity, site_url: str = "https://firsatradari.github.io") -> str:
    """WhatsApp gruplarında paylaşılacak kısa, okunaklı mesaj üretir."""
    return (
        f"{opp.country_flag} *{opp.title_tr}*\n"
        f"📍 {opp.city}, {opp.country_tr} ({opp.duration_tr})\n"
        f"✅ {opp.funding_status}: {', '.join(opp.funding_badges)}\n"
        f"🛂 {opp.visa_category} | 📅 Son başvuru: {_format_deadline_tr(opp.deadline)}\n"
        f"🔗 Detay ve ücretsiz başvuru: {opp.source_url}\n"
        f"(FırsatRadarı: {site_url})"
    )


def build_social_feed(
    opportunities: list[Opportunity],
    *,
    generated_at_utc: str | None = None,
    generated_at_tsi: str = "",
    limit: int = 10,
    site_url: str = "https://firsatradari.github.io",
) -> dict[str, Any]:
    """Yalnızca Türkiye'ye açık ve en yakın tarihli fırsatlardan sosyal paylaşım akışı üretir."""
    eligible = [o for o in opportunities if o.turkey_eligible][:limit]
    utc_str = generated_at_utc or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    posts = [
        {
            "opportunity_id": opp.id,
            "title_tr": opp.title_tr,
            "country_tr": opp.country_tr,
            "deadline": opp.deadline,
            "instagram_caption": format_instagram_caption(opp, site_url=site_url),
            "telegram_message": format_telegram_message(opp, site_url=site_url),
            "whatsapp_message": format_whatsapp_message(opp, site_url=site_url),
        }
        for opp in eligible
    ]

    return {
        "generated_at_utc": utc_str,
        "generated_at_tsi": generated_at_tsi,
        "post_count": len(posts),
        "posts": posts,
    }
