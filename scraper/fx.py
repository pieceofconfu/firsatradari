"""Ücretsiz frankfurter.app API'si üzerinden EUR/TRY ve USD/TRY kuru çeker."""

from __future__ import annotations

from datetime import datetime, timezone
import logging

import requests

from scraper.models import FxRates

LOGGER = logging.getLogger(__name__)
FRANKFURTER_URL = "https://api.frankfurter.app/latest?from=EUR&to=TRY,USD"
DEFAULT_TRY_PER_EUR = 37.50
DEFAULT_TRY_PER_USD = 35.20


def fetch_fx_rates(offline: bool = False, timeout: int = 8) -> FxRates:
    """Güncel kuru alır; çevrimdışı veya ağ hatasında güvenli varsayılan döner."""
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    fallback = FxRates(
        try_per_eur=DEFAULT_TRY_PER_EUR,
        try_per_usd=DEFAULT_TRY_PER_USD,
        source="varsayılan referans",
        fetched_at=today,
    )
    if offline:
        return fallback

    try:
        response = requests.get(FRANKFURTER_URL, timeout=timeout)
        response.raise_for_status()
        payload = response.json()
    except Exception as exc:  # noqa: BLE001 - ağ hatalarında akışı kırmadan yedeğe düş
        LOGGER.warning("Döviz kuru alınamadı, varsayılan kullanılıyor: %s", exc)
        return fallback

    rates = payload.get("rates", {})
    try_per_eur = rates.get("TRY")
    usd_per_eur = rates.get("USD")
    if not try_per_eur or try_per_eur <= 0:
        return fallback

    try_per_usd = round(try_per_eur / usd_per_eur, 2) if usd_per_eur else DEFAULT_TRY_PER_USD
    return FxRates(
        base="EUR",
        try_per_eur=round(float(try_per_eur), 2),
        try_per_usd=try_per_usd,
        source="frankfurter.app",
        fetched_at=payload.get("date", today),
    )


def eur_to_try_approx(amount_eur: int | None, fx: FxRates) -> int | None:
    """EUR tutarını 10 TL katına yuvarlanmış yaklaşık TL karşılığına çevirir."""
    if amount_eur is None or amount_eur <= 0:
        return None
    raw_try = amount_eur * fx.try_per_eur
    return int(round(raw_try / 10.0) * 10)
