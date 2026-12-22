"""Fırsat listesinde URL ve içerik imzasına göre tekilleştirme (deduplication) yapar."""

from __future__ import annotations

import re
from urllib.parse import urlparse, urlunparse

from scraper.models import Opportunity


def canonicalize_url(url: str) -> str:
    """URL'yi takip parametrelerinden ve sondaki eğik çizgiden arındırır."""
    parsed = urlparse(url.strip())
    scheme = (parsed.scheme or "https").lower()
    netloc = parsed.netloc.lower().removeprefix("www.")
    path = parsed.path.rstrip("/")
    return urlunparse((scheme, netloc, path, "", "", ""))


def _content_signature(opp: Opportunity) -> str:
    title_key = re.sub(r"[^a-z0-9ğüşöçı]+", "", opp.title_tr.lower())
    return f"{title_key}|{opp.country_code}|{opp.deadline}|{opp.program_type}"


def _richness_score(opp: Opportunity) -> int:
    """Daha eksiksiz ve zengin bilgi içeren kaydı seçmek için basit puanlama."""
    score = len(opp.funding_badges) * 2
    if opp.travel_grant_eur:
        score += 3
    if opp.pocket_money_eur:
        score += 3
    if opp.verified:
        score += 4
    if opp.image_url:
        score += 4
    if opp.city != "Çeşitli Şehirler":
        score += 2
    return score


def deduplicate_opportunities(opportunities: list[Opportunity]) -> list[Opportunity]:
    """Aynı URL veya aynı (başlık + ülke + son tarih + tür) imzalı kayıtları birleştirir."""
    by_url: dict[str, Opportunity] = {}
    by_sig: dict[str, str] = {}

    for opp in opportunities:
        url_key = canonicalize_url(opp.source_url)
        sig_key = _content_signature(opp)

        existing_key = url_key if url_key in by_url else by_sig.get(sig_key)
        if existing_key is None:
            by_url[url_key] = opp
            by_sig[sig_key] = url_key
            continue

        current = by_url[existing_key]
        if _richness_score(opp) > _richness_score(current):
            by_url[existing_key] = opp

    return list(by_url.values())
