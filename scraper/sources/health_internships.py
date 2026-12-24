"""Sağlık bilimleri yurt içi / yurt dışı canlı tarayıcı ve doğrulanmış program kataloğu.

İki katmanlı çalışır:
1. `fetch_health_internships`: YouthWorksHub arama uç noktasından aktif tıp, eczacılık,
   klinik araştırma, biyomedikal ve halk sağlığı stajlarını canlı çeker.
2. `get_verified_health_programs`: RSS/API'ye düşmeyen ama Türkiye'deki sağlık
   öğrencilerinin en çok başvurduğu yurt içi (Kariyer Kapısı, TÜBİTAK STAR, TÜSEB,
   Koç/Acıbadem) ve yurt dışı (WHO, TurkMSIC SCOPE/SCORE, AMO, Work the World)
   ücretsiz, burslu ve ücretli programları güncel takvimle sağlar.
"""

from __future__ import annotations

from datetime import date, timedelta
import re
from typing import Any

from scraper.localizer import HEALTH_FALSE_POSITIVE_PATTERNS
from scraper.models import RawOpportunity
from scraper.sources.base import safe_get


YWH_API_BASE = "https://api.youthworkshub.org/api/posts"
YWH_WEB_BASE = "https://youthworkshub.org"

HEALTH_SEARCH_KEYWORDS: tuple[str, ...] = (
    "medical",
    "pharma",
    "clinical",
    "biomedical",
    "nursing",
    "public health",
)


def _extract_stipend_eur(text: str) -> int | None:
    eur_match = re.search(r"(?:EUR|€)\s*([0-9][0-9,\.]{1,6})", text, flags=re.IGNORECASE)
    if eur_match:
        val = int(re.sub(r"[^\d]", "", eur_match.group(1)))
        if 50 <= val <= 6000:
            return val
    usd_match = re.search(r"(?:USD|\$)\s*([0-9][0-9,\.]{1,6})", text, flags=re.IGNORECASE)
    if usd_match:
        val = int(re.sub(r"[^\d]", "", usd_match.group(1)))
        if 50 <= val <= 6000:
            return int(round(val * 0.92))
    return None


def _is_false_positive_health(text: str) -> bool:
    lowered = text.lower()
    return any(re.search(pat, lowered) for pat in HEALTH_FALSE_POSITIVE_PATTERNS)


def parse_ywh_health_items(
    items: list[dict[str, Any]],
    today: date | None = None,
) -> list[RawOpportunity]:
    """YouthWorksHub sağlık arama sonuçlarını RawOpportunity listesine dönüştürür."""
    ref_today = today or date.today()
    results: list[RawOpportunity] = []

    for item in items:
        if item.get("layout") and item.get("layout") != "opportunity":
            continue

        title = (item.get("title") or "").strip()
        slug = str(item.get("slug") or item.get("id") or "").strip()
        excerpt = (item.get("excerpt") or "").strip()
        if not title or not slug:
            continue

        combined = f"{title} {excerpt}"
        if _is_false_positive_health(combined):
            continue

        raw_deadline = (item.get("deadline") or "")[:10]
        if not raw_deadline:
            post_date = (item.get("postDate") or "")[:10]
            try:
                published = date.fromisoformat(post_date)
                if (ref_today - published).days > 45:
                    continue
                raw_deadline = (ref_today + timedelta(days=30)).isoformat()
            except ValueError:
                continue

        cat_slug = (item.get("categorySlug") or "").lower()
        if cat_slug == "jobs":
            continue

        program_hint = (
            "Staj"
            if cat_slug == "internship"
            else "Burs"
            if cat_slug in ("scholarships", "fellowships")
            else "ESC Gönüllülük"
            if cat_slug == "esc-projects"
            else "Gençlik Değişimi"
            if cat_slug == "erasmus-projects"
            else "Staj"
        )
        country = (item.get("country") or "").strip() or "Europe"
        city = (item.get("city") or "").strip()
        thumbnail = (item.get("thumbnailUrl") or "").strip()
        raw_start_date = (item.get("startDate") or item.get("start_date") or "")[:10]
        raw_duration = str(item.get("duration") or "").strip()
        stipend_eur = _extract_stipend_eur(combined)

        results.append(
            RawOpportunity(
                source_name="YouthWorksHub (Sağlık)",
                source_url=f"{YWH_WEB_BASE}/{slug}",
                title=title,
                description=excerpt[:500] or f"Sağlık bilimleri uluslararası ilan: {title}",
                country=country,
                city=city,
                deadline=raw_deadline,
                start_date=raw_start_date,
                duration=raw_duration,
                program_type_hint=program_hint,
                funding_status="Tam Fonlu / Ücretsiz" if (stipend_eur or "fully funded" in combined.lower() or "paid" in combined.lower()) else "",
                funding_items=["Cep Harçlığı"] if stipend_eur else [],
                age_min=18,
                age_max=30,
                eligible_countries=["Turkey", "Programme Countries"],
                turkey_eligible_override=True,
                pocket_money_eur=stipend_eur,
                pocket_money_period="aylık",
                sending_org_required=program_hint == "ESC Gönüllülük",
                image_url=thumbnail,
                tags=["Sağlık", "Canlı İlan"],
                verified=True,
                category="Sağlık",
            )
        )

    return results


def fetch_health_internships(timeout: int = 15) -> list[RawOpportunity]:
    """Canlı API üzerinden sağlık/tıp/pharma/biyomedikal fırsatlarını toplar."""
    collected: list[RawOpportunity] = []
    seen_urls: set[str] = set()

    for keyword in HEALTH_SEARCH_KEYWORDS:
        query = keyword.replace(" ", "%20")
        url = f"{YWH_API_BASE}?search={query}&pageSize=24&page=1"
        try:
            resp = safe_get(url, timeout=timeout)
            payload = resp.json()
        except Exception:  # noqa: BLE001
            continue

        items = payload.get("items") or []
        for opp in parse_ywh_health_items(items):
            if opp.source_url in seen_urls:
                continue
            seen_urls.add(opp.source_url)
            collected.append(opp)

    return collected


def get_verified_health_programs() -> list[RawOpportunity]:
    """Yurt içi ve yurt dışı doğrulanmış sağlık staj ve klinik rotasyon programları."""
    return [
        # --- YURT İÇİ SAĞLIK STAJLARI ---
        RawOpportunity(
            source_name="Kariyer Kapısı (CBİKO)",
            source_url="https://kariyerkapisi.gov.tr/",
            title="Ulusal Staj Programı — Sağlık Bakanlığı & Şehir Hastaneleri Stajı",
            description=(
                "Cumhurbaşkanlığı Kariyer Kapısı üzerinden 81 ildeki Şehir Hastaneleri, "
                "Eğitim Araştırma Hastaneleri ve İl Sağlık Müdürlüklerinde resmi yaz stajı."
            ),
            country="Türkiye",
            city="81 İl (Kamu Hastaneleri)",
            deadline="2027-02-28",
            start_date="2027-06-15",
            duration="20–30 İş Günü",
            program_type_hint="Staj",
            education_levels=["Üniversite"],
            funding_status="Ücretsiz Resmi Staj",
            funding_items=["Ücretsiz Başvuru", "Yasal Stajyer Ücreti", "81 İl Kamu"],
            age_min=18,
            age_max=28,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            language_requirement="Türkçe — yabancı dil şartı aranmaz",
            sending_org_required=False,
            already_localized=True,
            category="Sağlık",
            location_scope="Yurt İçi",
            health_branches=["Tıp", "Hemşirelik / Ebelik", "Eczacılık", "Diş / FTR", "Halk Sağlığı"],
            image_url="https://images.unsplash.com/photo-1519494026892-80bbd2d6fd0d?auto=format&fit=crop&w=800&q=75",
            tags=["Sağlık", "Yurt İçi", "Zorunlu Staj"],
            details_override={
                "who_can_apply": (
                    "Türkiye'deki üniversitelerin Tıp, Hemşirelik, Ebelik, Eczacılık, Diş Hekimliği, "
                    "FTR, Beslenme ve Diyetetik ile Sağlık Yönetimi bölümlerinde okuyan öğrenciler."
                ),
                "whats_free": (
                    "Başvuru tamamen ücretsizdir. Kamu hastanelerindeki zorunlu stajlarda 3308 sayılı "
                    "kanun kapsamında yasal stajyer ücreti ödenir."
                ),
                "visa_and_turkey_terms": (
                    "Yurt içi programdır (vize veya pasaport gerekmez). Üniversitenin SGK İş Kazası ve "
                    "Meslek Hastalıkları sigorta belgesi istenir."
                ),
                "how_to_apply": (
                    "kariyerkapisi.gov.tr adresinden e-Devlet ile giriş yaparak Ulusal Staj Programı "
                    "başvuru formunu doldurman yeterlidir."
                ),
            },
        ),
        RawOpportunity(
            source_name="TÜBİTAK BİDEB (2247-C)",
            source_url="https://ebideb.tubitak.gov.tr/",
            title="TÜBİTAK STAR — Sağlık & Biyoteknoloji Stajyer Araştırmacı Bursu",
            description=(
                "Üniversite laboratuvarları ve TÜBİTAK destekli tıp, ilaç geliştirme ile biyoteknoloji "
                "Ar-Ge projelerinde aylık düzenli burslu stajyer araştırmacı olma fırsatı."
            ),
            country="Türkiye",
            city="Ankara, İstanbul, İzmir & Tüm İller",
            deadline="2027-01-30",
            start_date="2027-03-01",
            duration="6 Ay",
            program_type_hint="Burs",
            education_levels=["Üniversite"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Aylık Burs", "Ücretsiz Başvuru", "Ar-Ge Laboratuvar"],
            age_min=18,
            age_max=27,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            language_requirement="Türkçe / Proje diline göre temel İngilizce okuma",
            sending_org_required=False,
            already_localized=True,
            category="Sağlık",
            location_scope="Yurt İçi",
            health_branches=["Tıp", "Biyomedikal / Ar-Ge", "Eczacılık", "Halk Sağlığı"],
            image_url="https://images.unsplash.com/photo-1582719471384-894fbb16e074?auto=format&fit=crop&w=800&q=75",
            tags=["Sağlık", "Yurt İçi", "Aylık Burslu"],
            details_override={
                "who_can_apply": (
                    "Tıp, Eczacılık, Biyomedikal, Moleküler Biyoloji, Genetik ve Sağlık Bilimleri "
                    "lisans öğrencileri başvurabilir."
                ),
                "whats_free": (
                    "Başvuru ücretsizdir; kabul edilen öğrencilere proje süresince TÜBİTAK tarafından "
                    "aylık düzenli lisans araştırma bursu ödenir."
                ),
                "visa_and_turkey_terms": (
                    "Yurt içi programdır (vize gerekmez). Proje yürütücüsü onayı ve e-BİDEP sözleşmesiyle yürütülür."
                ),
                "how_to_apply": (
                    "ebideb.tubitak.gov.tr üzerinden açık STAR çağrısında sağlık/biyoteknoloji projelerini "
                    "seçerek doğrudan başvurabilirsin."
                ),
            },
        ),
        RawOpportunity(
            source_name="TÜSEB (Sağlık Enstitüleri)",
            source_url="https://tbys.tuseb.gov.tr/",
            title="TÜSEB A1 — Sağlık Bilimleri & Teknolojileri Lisans Araştırma Desteği",
            description=(
                "Sağlık alanında kendi araştırma projesini yürütmek isteyen lisans öğrencilerine "
                "yönelik resmi TÜSEB Ar-Ge bütçesi ve akademik mentörlük programı."
            ),
            country="Türkiye",
            city="Türkiye Geneli",
            deadline="2027-03-10",
            start_date="2027-05-01",
            duration="6–12 Ay",
            program_type_hint="Burs",
            education_levels=["Üniversite"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Proje Hibesi", "Ücretsiz Başvuru", "TÜSEB Resmi"],
            age_min=18,
            age_max=27,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            language_requirement="Türkçe — akademik danışman eşliğinde yürütülür",
            sending_org_required=False,
            already_localized=True,
            category="Sağlık",
            location_scope="Yurt İçi",
            health_branches=["Tıp", "Biyomedikal / Ar-Ge", "Eczacılık", "Diş / FTR"],
            image_url="https://images.unsplash.com/photo-1579154204601-01588f351e67?auto=format&fit=crop&w=800&q=75",
            tags=["Sağlık", "Yurt İçi", "Ar-Ge Hibe"],
            details_override={
                "who_can_apply": (
                    "Tıp, Diş Hekimliği, Eczacılık, Hemşirelik ve Biyomedikal lisans öğrencileri "
                    "(üniversiteden bir akademisyen danışmanla birlikte)."
                ),
                "whats_free": (
                    "Başvuru ücretsizdir; kabul edilen projelere sarf malzeme ve laboratuvar analiz bütçesi sağlanır."
                ),
                "visa_and_turkey_terms": (
                    "Yurt içi programdır (vize gerekmez). Tüm süreç TÜSEB Bilgi Yönetim Sistemi (TBYS) üzerinden ilerler."
                ),
                "how_to_apply": (
                    "tbys.tuseb.gov.tr portalına kayıt olup açık A1 Lisans Öğrenci Projesi çağrısına başvur."
                ),
            },
        ),
        RawOpportunity(
            source_name="Koç Üniversitesi Hastanesi",
            source_url="https://www.kuh.ku.edu.tr/",
            title="Koç Üniversitesi Hastanesi — Gözlemci Öğrenci & Zorunlu Yaz Stajı",
            description=(
                "Tıp fakültesi öğrencileri için klinik gözlemcilik (observership) ve hemşirelik / "
                "sağlık bilimleri öğrencileri için hastane içi zorunlu yaz stajı kontenjanları."
            ),
            country="Türkiye",
            city="İstanbul",
            deadline="2027-03-20",
            start_date="2027-06-20",
            duration="2–6 Hafta",
            program_type_hint="Staj",
            education_levels=["Üniversite"],
            funding_status="Ücretsiz Resmi Staj",
            funding_items=["Ücretsiz Başvuru", "Klinik Gözlem", "Zorunlu Staj"],
            age_min=18,
            age_max=27,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            language_requirement="Türkçe / Tıp gözlemci programında iyi düzey İngilizce avantajdır",
            sending_org_required=False,
            already_localized=True,
            category="Sağlık",
            location_scope="Yurt İçi",
            health_branches=["Tıp", "Hemşirelik / Ebelik", "Halk Sağlığı"],
            image_url="https://images.unsplash.com/photo-1586773860418-d37222d8fce3?auto=format&fit=crop&w=800&q=75",
            tags=["Sağlık", "Yurt İçi", "Hastane Stajı"],
            details_override={
                "who_can_apply": (
                    "Tıp Fakültesi öğrencileri (gözlemci öğrenci programı) ile Hemşirelik, FTR, "
                    "Sağlık Yönetimi ve SHMYO öğrencileri."
                ),
                "whats_free": (
                    "Başvuru ve klinik gözlem katılımı ücretsizdir; ulaşım ve konaklama öğrenciye aittir."
                ),
                "visa_and_turkey_terms": (
                    "Yurt içi programdır. Zorunlu stajlarda üniversiteden onaylı SGK iş kazası sigortası "
                    "ve hastane sağlık/aşı tarama belgeleri istenir."
                ),
                "how_to_apply": (
                    "Koç Üniversitesi Hastanesi resmi web sitesi ve Koç Healthcare kariyer duyuruları üzerinden başvurulur."
                ),
            },
        ),
        RawOpportunity(
            source_name="Acıbadem Sağlık Grubu",
            source_url="https://www.acibadem.com.tr/",
            title="Acıbadem Hastaneleri — Hemşirelik & Sağlık Bilimleri Yaz Stajı",
            description=(
                "Acıbadem Sağlık Grubu hastanelerinde hemşirelik, fizyoterapi, tıbbi görüntüleme, "
                "beslenme ve sağlık yönetimi öğrencilerine yönelik dönemsel yaz stajı."
            ),
            country="Türkiye",
            city="İstanbul, Ankara, Bursa, İzmir",
            deadline="2027-04-15",
            start_date="2027-07-01",
            duration="4–6 Hafta",
            program_type_hint="Staj",
            education_levels=["Üniversite"],
            funding_status="Ücretsiz Resmi Staj",
            funding_items=["Ücretsiz Başvuru", "Özel Hastane", "Çoklu Şehir"],
            age_min=18,
            age_max=27,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            language_requirement="Türkçe",
            sending_org_required=False,
            already_localized=True,
            category="Sağlık",
            location_scope="Yurt İçi",
            health_branches=["Hemşirelik / Ebelik", "Tıp", "Diş / FTR", "Halk Sağlığı"],
            image_url="https://images.unsplash.com/photo-1538108149393-fbbd81895907?auto=format&fit=crop&w=800&q=75",
            tags=["Sağlık", "Yurt İçi", "Özel Hastane"],
            details_override={
                "who_can_apply": (
                    "Hemşirelik, FTR, Beslenme ve Diyetetik, Tıbbi Görüntüleme, Anestezi ve Sağlık Yönetimi öğrencileri."
                ),
                "whats_free": (
                    "Başvuru tamamen ücretsizdir; zorunlu staj mevzuatına göre hastane stajı yapılır."
                ),
                "visa_and_turkey_terms": (
                    "Yurt içi programdır (vize gerekmez). Üniversitenin zorunlu staj formu ve SGK giriş belgesi gerekir."
                ),
                "how_to_apply": (
                    "Acıbadem Sağlık Grubu İnsan Kaynakları / Kariyer portalı ve üniversite kariyer merkezleri üzerinden."
                ),
            },
        ),
        RawOpportunity(
            source_name="TurkMSIC Yurt İçi Değişim",
            source_url="https://www.turkmsic.org/",
            title="TurkMSIC — Yurt İçi Klinik & Araştırma Staj Değişimi",
            description=(
                "Türkiye'deki farklı bir tıp fakültesi hastanesinde 2–4 hafta klinik veya araştırma "
                "stajı yapma ve konaklama destekli öğrenci değişim deneyimi."
            ),
            country="Türkiye",
            city="25+ Tıp Fakültesi Şehri",
            deadline="2027-03-05",
            start_date="2027-07-10",
            duration="2–4 Hafta",
            program_type_hint="Staj",
            education_levels=["Üniversite"],
            funding_status="Ücretli Program",
            funding_items=["Katılım Bedelli", "Konaklama Destekli", "Tıp Fakültesi"],
            age_min=18,
            age_max=26,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            language_requirement="Türkçe",
            sending_org_required=False,
            already_localized=True,
            category="Sağlık",
            location_scope="Yurt İçi",
            health_branches=["Tıp"],
            fee_note=(
                "Öğrenci birliği organizasyon ve konaklama koordinasyonu için dönemsel sembolik "
                "katılım bedeli alınır; güncel tutar turkmsic.org üzerinden duyurulur."
            ),
            image_url="https://images.unsplash.com/photo-1551076805-e1869033e561?auto=format&fit=crop&w=800&q=75",
            tags=["Sağlık", "Yurt İçi", "Ücretli Program"],
            details_override={
                "who_can_apply": "Türkiye'deki tıp fakültelerinde aktif öğrenim gören öğrenciler.",
                "whats_free": (
                    "Katılım bedelli öğrenci değişim programıdır; seçilen şehirde konaklama yerel "
                    "TurkMSIC birliği tarafından organize edilir."
                ),
                "visa_and_turkey_terms": (
                    "Yurt içi programdır (vize gerekmez). Fakülte yerel birliği üzerinden başvuru alınır."
                ),
                "how_to_apply": "turkmsic.org ve fakültendeki TurkMSIC yerel birliği duyuruları üzerinden.",
            },
        ),
        # --- YURT DIŞI SAĞLIK STAJLARI (BURSLU + ÜCRETLİ KLİNİK ROTASYONLAR) ---
        RawOpportunity(
            source_name="WHO Careers (Stellis)",
            source_url="https://www.who.int/careers/internships",
            title="Dünya Sağlık Örgütü (WHO) — Küresel Halk Sağlığı Staj Programı",
            description=(
                "Türkiye'nin üye ülke olduğu WHO Cenevre merkez ve bölge ofislerinde halk sağlığı, "
                "epidemiyoloji ve sağlık politikaları alanında yaşam destekli uluslararası staj."
            ),
            country="İsviçre",
            city="Cenevre & Bölge Ofisleri",
            deadline="2027-03-15",
            start_date="2027-06-01",
            duration="6–24 Hafta",
            program_type_hint="Staj",
            education_levels=["Üniversite", "Yeni Mezun"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Cep Harçlığı", "Sağlık Sigortası", "Ücretsiz Başvuru"],
            age_min=20,
            age_max=32,
            eligible_countries=["Turkey", "Worldwide"],
            turkey_eligible_override=True,
            visa_support="Vize Desteği Var",
            green_passport_friendly=True,
            visa_cost_covered=False,
            language_requirement="İyi Düzey İngilizce (B2–C1) gereklidir",
            sending_org_required=False,
            already_localized=True,
            category="Sağlık",
            location_scope="Yurt Dışı",
            health_branches=["Tıp", "Halk Sağlığı", "Hemşirelik / Ebelik"],
            image_url="https://images.unsplash.com/photo-1576091160550-2173dba999ef?auto=format&fit=crop&w=800&q=75",
            tags=["Sağlık", "Yurt Dışı", "BM / WHO"],
            details_override={
                "who_can_apply": (
                    "En az 20 yaşında; Tıp, Halk Sağlığı, Hemşirelik veya Sağlık Yönetimi lisans/yüksek lisans "
                    "öğrencileri ile son 6 ay içinde mezun olan adaylar."
                ),
                "whats_free": (
                    "Başvuru ücretsizdir. WHO tüm stajyerlere görev lokasyonuna göre yaşam ödeneği ve "
                    "kaza/sağlık sigortası sağlar."
                ),
                "visa_and_turkey_terms": (
                    "Türkiye WHO üyesi olduğu için Türk pasaportlu öğrenciler doğrudan başvurabilir. "
                    "Kabul sonrası resmi WHO davet mektubuyla vize başvurusu yapılır."
                ),
                "how_to_apply": (
                    "WHO resmi Stellis kariyer portalında (who.int/careers/internships) açık "
                    "'Internship' çağrıları üzerinden çevrimiçi başvuru yapılır."
                ),
            },
        ),
        RawOpportunity(
            source_name="TurkMSIC / IFMSA",
            source_url="https://www.turkmsic.org/",
            title="TurkMSIC SCOPE & SCORE — Yurt Dışı 1 Aylık Klinik / Araştırma Değişimi",
            description=(
                "IFMSA küresel tıp ağıyla 40+ ülkedeki üniversite hastanelerinde 4 haftalık klinik "
                "staj (SCOPE) veya tıbbi araştırma (SCORE) değişim programı; konaklama ve yemek dahil."
            ),
            country="Avrupa",
            city="40+ Ülke (IFMSA Ağı)",
            deadline="2027-02-20",
            start_date="2027-07-01",
            duration="4 Hafta",
            program_type_hint="Staj",
            education_levels=["Üniversite"],
            funding_status="Ücretli Program",
            funding_items=["Katılım Bedelli", "Konaklama", "Yemek"],
            age_min=18,
            age_max=27,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            visa_support="Yeşil Pasaport Avantajlı",
            green_passport_friendly=True,
            visa_cost_covered=False,
            language_requirement="İyi Düzey İngilizce (B1–B2); bazı ülkelerde yerel dil istenebilir",
            sending_org_required=False,
            already_localized=True,
            category="Sağlık",
            location_scope="Yurt Dışı",
            health_branches=["Tıp"],
            fee_note=(
                "Merkezi değişim sınavı ve ülke kontenjanına göre öğrenci birliği katılım/değişim "
                "bedeli (yaklaşık €300–€450 bandı) ödenir; gidilen ülkede 1 aylık konaklama ve günlük yemek karşılanır."
            ),
            image_url="https://images.unsplash.com/photo-1579684385127-1ef15d508118?auto=format&fit=crop&w=800&q=75",
            tags=["Sağlık", "Yurt Dışı", "Ücretli Program", "IFMSA"],
            details_override={
                "who_can_apply": (
                    "Türkiye'deki tıp fakültelerinde okuyan ve fakültesindeki TurkMSIC yerel birliğine "
                    "bağlı aktif tıp öğrencileri."
                ),
                "whats_free": (
                    "Ücretli / Katılım Bedelli programdır: Değişim bedeli öğrenci tarafından ödenir; "
                    "karşılığında gidilen ülkede 1 aylık konaklama ve günde en az 1 öğün yemek sağlanır."
                ),
                "visa_and_turkey_terms": (
                    "Ev sahibi ülke IFMSA birliği vize için resmi davet mektubu düzenler. Yeşil Pasaport "
                    "sahipleri Avrupa ülkelerine vizesiz gidebilir."
                ),
                "how_to_apply": (
                    "Her yıl düzenlenen TurkMSIC merkezi değişim sınavına fakültendeki yerel birlik "
                    "üzerinden kayıt olarak katılabilirsin."
                ),
            },
        ),
        RawOpportunity(
            source_name="AMO Opportunities",
            source_url="https://www.amopportunities.org/",
            title="ABD Klinik Gözlemcilik (Observership) & USMLE Referans Rotasyonları",
            description=(
                "USMLE hedefleyen tıp ve sağlık öğrencileri için ABD hastanelerinde 4 haftalık "
                "dahiliye, cerrahi, nöroloji ve pediatri klinik rotasyonları (Referans Mektubu/LoR)."
            ),
            country="ABD",
            city="Chicago, New York, Miami",
            deadline="2027-05-01",
            start_date="2027-07-01",
            duration="4 Hafta",
            program_type_hint="Staj",
            education_levels=["Üniversite", "Yeni Mezun"],
            funding_status="Ücretli Program",
            funding_items=["Ücretli Program", "Vize Davet Mektubu", "LoR (Referans)"],
            age_min=20,
            age_max=32,
            eligible_countries=["Turkey", "Worldwide"],
            turkey_eligible_override=True,
            visa_support="Vize Desteği Var",
            green_passport_friendly=False,
            visa_cost_covered=False,
            language_requirement="İyi Düzey İngilizce (B2–C1)",
            sending_org_required=False,
            already_localized=True,
            category="Sağlık",
            location_scope="Yurt Dışı",
            health_branches=["Tıp", "Hemşirelik / Ebelik", "Diş / FTR"],
            fee_note=(
                "Ücretli klinik yerleştirme programıdır. Program bedeli seçilen hastane ve branşa "
                "göre ortalama $1.600 – $3.200 arasındadır; uçak ve konaklama hariçtir."
            ),
            image_url="https://images.unsplash.com/photo-1516549655169-df83a0774514?auto=format&fit=crop&w=800&q=75",
            tags=["Sağlık", "Yurt Dışı", "Ücretli Program", "ABD Klinik"],
            details_override={
                "who_can_apply": (
                    "Tıp fakültesi 4–6. sınıf öğrencileri, yeni mezun hekimler ve klinik rotasyon "
                    "arayan sağlık bilimleri öğrencileri."
                ),
                "whats_free": (
                    "Ücretli programdır. Hastane yerleşimi, malpraktis sigortası ve B1/B2 vize davet "
                    "mektubu program paketine dahildir."
                ),
                "visa_and_turkey_terms": (
                    "ABD B1/B2 ziyaretçi vizesi için resmi hastane davet mektubu düzenlenir; vize ücreti "
                    "ve randevu süreci öğrenciye aittir."
                ),
                "how_to_apply": (
                    "amopportunities.org üzerinden ücretsiz hesap açarak hastane, branş ve tarih seçimiyle başvurulur."
                ),
            },
        ),
        RawOpportunity(
            source_name="Work the World",
            source_url="https://www.worktheworld.com/",
            title="Hemşirelik, Ebelik, Fizyoterapi & Tıp Yurt Dışı Hastane Elektif Stajı",
            description=(
                "Hemşirelik, ebelik, diş hekimliği, fizyoterapi, eczacılık ve tıp öğrencileri için "
                "anlaşmalı hastanelerde 2–8 haftalık klinik gözlem ve konaklama dahil staj paketleri."
            ),
            country="Uluslararası",
            city="Çoklu Hastane (Avrupa & Asya & Afrika)",
            deadline="2027-06-01",
            start_date="2027-07-15",
            duration="2–8 Hafta",
            program_type_hint="Staj",
            education_levels=["Üniversite", "Yeni Mezun"],
            funding_status="Ücretli Program",
            funding_items=["Ücretli Program", "Konaklama", "Yemek"],
            age_min=18,
            age_max=32,
            eligible_countries=["Turkey", "Worldwide"],
            turkey_eligible_override=True,
            visa_support="Belirtilmemiş",
            green_passport_friendly=False,
            visa_cost_covered=False,
            language_requirement="Orta–İyi İngilizce (B1–B2)",
            sending_org_required=False,
            already_localized=True,
            category="Sağlık",
            location_scope="Yurt Dışı",
            health_branches=["Hemşirelik / Ebelik", "Tıp", "Diş / FTR", "Eczacılık"],
            fee_note=(
                "Ücretli yurt dışı klinik staj organizasyonudur. Hafta sayısına göre değişen program "
                "ücretine hastane yerleşimi, öğrenci evi konaklaması ve yemek dahildir."
            ),
            image_url="https://images.unsplash.com/photo-1584982751601-97dcc096659c?auto=format&fit=crop&w=800&q=75",
            tags=["Sağlık", "Yurt Dışı", "Ücretli Program", "Hemşirelik & FTR"],
            details_override={
                "who_can_apply": (
                    "Hemşirelik, Ebelik, Fizyoterapi, Diş Hekimliği, Eczacılık ve Tıp öğrencileri."
                ),
                "whats_free": (
                    "Ücretli programdır; ücret karşılığında hastane klinik koordinasyonu, güvenli öğrenci "
                    "konaklaması ve yemek sağlanır."
                ),
                "visa_and_turkey_terms": (
                    "Seçilen ülkeye göre vize rehberliği ve üniversite staj onay evrakları sağlanır."
                ),
                "how_to_apply": (
                    "worktheworld.com üzerinden bölüm, ülke ve staj süresini seçerek çevrimiçi başvuru yapılır."
                ),
            },
        ),
    ]
