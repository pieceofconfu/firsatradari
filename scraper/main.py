"""FırsatRadarı otomasyon hattı giriş noktası.

Kullanım:
  python -m scraper.main                # Canlı kaynaklar + mevcut veri koruma
  python -m scraper.main --offline      # Ağ çağrısı yapmadan başlangıç verisi üretir
"""

from __future__ import annotations

import argparse
from datetime import date, datetime, timedelta, timezone
import json
import logging
from pathlib import Path
from typing import Callable

from scraper.deduplicator import deduplicate_opportunities
from scraper.fx import fetch_fx_rates
from scraper.localizer import (
    detect_category,
    detect_engineering_branches,
    detect_health_branches,
    detect_teacher_tracks,
)
from scraper.models import Opportunity, OpportunityDetailsTR, RawOpportunity, SourceStatus
from scraper.normalizer import is_expired, normalize_opportunity
from scraper.social_formatter import build_social_feed
from scraper.sources import (
    fetch_ab_ilan,
    fetch_engineering_internships,
    fetch_european_youth_portal,
    fetch_health_internships,
    fetch_salto_youth,
    fetch_teacher_school_projects,
    fetch_ulusal_ajans,
    fetch_wp_opportunity_feeds,
    fetch_youth_work_hub,
    get_seed_opportunities,
    get_verified_engineering_programs,
    get_verified_health_programs,
    get_verified_teacher_school_programs,
)
from scraper.telegram_notifier import push_telegram_digest


logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
LOGGER = logging.getLogger("firsatradari")

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = REPO_ROOT / "public" / "data"
TSI_OFFSET = timezone(timedelta(hours=3))


def format_tsi_timestamp(now_utc: datetime) -> str:
    """UTC zamanını Türkiye saati (TSİ) biçimine çevirir."""
    tsi = now_utc.astimezone(TSI_OFFSET)
    return tsi.strftime("%d.%m.%Y %H:%M TSİ")


def load_existing_opportunities(path: Path, today: date) -> list[Opportunity]:
    """Önceki geçerli ve süresi dolmamış fırsatları korur (hata anında veri kaybını önler)."""
    if not path.exists():
        return []
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        LOGGER.warning("Mevcut veri dosyası okunamadı (%s): %s", path, exc)
        return []

    kept: list[Opportunity] = []
    for item in payload.get("opportunities", []):
        if is_expired(item.get("deadline", ""), today=today):
            continue
        details = item.get("details_tr", {})
        fields = {k: v for k, v in item.items() if k != "details_tr"}
        if "category" not in fields or "engineering_branches" not in fields or "teacher_tracks" not in fields:
            probe = RawOpportunity(
                source_name=fields.get("source_name", ""),
                source_url=fields.get("source_url", ""),
                title=fields.get("title_tr", ""),
                description=fields.get("summary_tr", ""),
                tags=fields.get("tags", []),
                category=fields.get("category", "") if fields.get("category") in ("Sağlık", "Mühendislik", "Öğretmen & Okul") else "",
            )
            inferred_cat = detect_category(probe)
            fields["category"] = inferred_cat
            if "health_branches" not in fields:
                fields["health_branches"] = detect_health_branches(probe, inferred_cat)
            if "engineering_branches" not in fields:
                fields["engineering_branches"] = detect_engineering_branches(probe, inferred_cat)
            fields["teacher_tracks"] = detect_teacher_tracks(probe, inferred_cat)
        if "location_scope" not in fields:
            fields["location_scope"] = "Yurt İçi" if fields.get("country_code") == "TR" else "Yurt Dışı"
        try:
            kept.append(
                Opportunity(
                    **fields,
                    details_tr=OpportunityDetailsTR(**details),
                )
            )
        except TypeError:
            continue
    return kept


def run_source_safely(
    name: str,
    fetcher: Callable[[], list[RawOpportunity]],
) -> tuple[list[RawOpportunity], SourceStatus]:
    """Tek bir kaynağı izole biçimde çalıştırır; hata halinde süreci durdurmaz."""
    try:
        items = fetcher()
        LOGGER.info("Kaynak '%s' başarıyla tarandı: %d ham kayıt.", name, len(items))
        return items, SourceStatus(source=name, status="ok", fetched_count=len(items))
    except Exception as exc:  # noqa: BLE001
        LOGGER.warning("Kaynak '%s' atlandı (hata): %s", name, exc)
        return [], SourceStatus(source=name, status="error", fetched_count=0, error=str(exc)[:180])


def run_pipeline(
    *,
    data_dir: Path = DEFAULT_DATA_DIR,
    offline: bool = False,
    include_seed: bool = True,
    notify_telegram: bool = False,
    today_override: date | None = None,
) -> dict[str, object]:
    """Tüm veri toplama, yerelleştirme, tekilleştirme ve yazma adımlarını yürütür."""
    now_utc = datetime.now(timezone.utc)
    today = today_override or now_utc.astimezone(TSI_OFFSET).date()
    now_utc_iso = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    now_tsi = format_tsi_timestamp(now_utc)

    fx = fetch_fx_rates(offline=offline)
    opp_path = data_dir / "opportunities.json"
    social_path = data_dir / "social_feed.json"

    preserved = load_existing_opportunities(opp_path, today=today)
    raw_items: list[RawOpportunity] = []
    sources_status: list[SourceStatus] = []

    if include_seed:
        seed_items = get_seed_opportunities()
        raw_items.extend(seed_items)
        sources_status.append(SourceStatus(source="verified_seed_catalog", status="ok", fetched_count=len(seed_items)))
        health_catalog = get_verified_health_programs()
        raw_items.extend(health_catalog)
        sources_status.append(SourceStatus(source="verified_health_catalog", status="ok", fetched_count=len(health_catalog)))
        eng_catalog = get_verified_engineering_programs()
        raw_items.extend(eng_catalog)
        sources_status.append(SourceStatus(source="verified_engineering_catalog", status="ok", fetched_count=len(eng_catalog)))
        teacher_catalog = get_verified_teacher_school_programs()
        raw_items.extend(teacher_catalog)
        sources_status.append(SourceStatus(source="verified_teacher_school_catalog", status="ok", fetched_count=len(teacher_catalog)))

    live_sources: list[tuple[str, Callable[[], list[RawOpportunity]]]] = [
        ("youthworkshub", fetch_youth_work_hub),
        ("health_internships", fetch_health_internships),
        ("engineering_internships", fetch_engineering_internships),
        ("teacher_school_projects", fetch_teacher_school_projects),
        ("ab_ilan_tr", fetch_ab_ilan),
        ("salto_youth", fetch_salto_youth),
        ("global_wp_portals", fetch_wp_opportunity_feeds),
        ("european_youth_portal", fetch_european_youth_portal),
        ("ulusal_ajans", fetch_ulusal_ajans),
    ]

    for source_name, fetcher in live_sources:
        if offline:
            sources_status.append(SourceStatus(source=source_name, status="skipped", fetched_count=0))
            continue
        fetched, status = run_source_safely(source_name, fetcher)
        raw_items.extend(fetched)
        sources_status.append(status)

    normalized: list[Opportunity] = list(preserved)
    for raw in raw_items:
        opp = normalize_opportunity(raw, fx=fx, today=today, scraped_at_iso=now_utc_iso)
        if opp is not None:
            normalized.append(opp)

    deduped = deduplicate_opportunities(normalized)
    deduped.sort(key=lambda o: (not o.turkey_eligible, o.deadline, o.title_tr))

    turkey_count = sum(1 for o in deduped if o.turkey_eligible)
    eu_only_count = len(deduped) - turkey_count

    output_payload = {
        "meta": {
            "last_updated_utc": now_utc_iso,
            "last_updated_tsi": now_tsi,
            "total_active": len(deduped),
            "turkey_eligible_count": turkey_count,
            "eu_only_count": eu_only_count,
            "fx_rates": fx.to_dict(),
            "sources_status": [s.to_dict() for s in sources_status],
        },
        "opportunities": [o.to_dict() for o in deduped],
    }

    social_payload = build_social_feed(
        deduped,
        generated_at_utc=now_utc_iso,
        generated_at_tsi=now_tsi,
    )

    data_dir.mkdir(parents=True, exist_ok=True)
    opp_path.write_text(json.dumps(output_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    social_path.write_text(json.dumps(social_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if notify_telegram and not offline:
        push_telegram_digest(social_payload["posts"])

    LOGGER.info(
        "Tamamlandı: %d aktif fırsat (%d Türkiye'ye açık, %d sadece AB).",
        len(deduped),
        turkey_count,
        eu_only_count,
    )
    return output_payload


def main() -> None:
    parser = argparse.ArgumentParser(description="FırsatRadarı 0-maliyetli fırsat tarayıcı")
    parser.add_argument("--offline", action="store_true", help="Canlı HTTP istekleri yapmadan yerel veri üret")
    parser.add_argument("--no-seed", action="store_true", help="Başlangıç örnek kataloğunu dahil etme")
    parser.add_argument("--notify-telegram", action="store_true", help="Telegram kanalına özet gönder")
    args = parser.parse_args()

    run_pipeline(
        offline=args.offline,
        include_seed=not args.no_seed,
        notify_telegram=args.notify_telegram,
    )


if __name__ == "__main__":
    main()
