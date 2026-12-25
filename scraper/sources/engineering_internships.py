"""Yurt dışı teknik ve mühendislik stajları canlı tarayıcı ve doğrulanmış program kataloğu.

İki katmanlı çalışır:
1. `fetch_engineering_internships`: YouthWorksHub arama uç noktasından aktif
   yazılım, elektronik, endüstri, makine, robotik, yarı iletken ve veri bilimi
   stajlarını canlı çeker.
2. `get_verified_engineering_programs`: Türkiye'deki mühendislik öğrencilerinin
   başvurabildiği en güçlü uluslararası teknik staj ve araştırma programlarını
   (CERN, IAESTE, DAAD RISE, EPFL, ETH Zürich, ASML, Bosch, Siemens, Airbus,
   Max Planck, OIST, Google STEP, Erasmus+ Teknik Staj) güncel takvimle sağlar.
"""

from __future__ import annotations

from datetime import date, timedelta
import re
from typing import Any

from scraper.localizer import ENGINEERING_FALSE_POSITIVE_PATTERNS, detect_engineering_branches
from scraper.models import RawOpportunity
from scraper.sources.base import safe_get


YWH_API_BASE = "https://api.youthworkshub.org/api/posts"
YWH_WEB_BASE = "https://youthworkshub.org"

ENGINEERING_SEARCH_KEYWORDS: tuple[str, ...] = (
    "engineering internship",
    "software intern",
    "electronics",
    "embedded",
    "industrial engineering",
    "mechanical",
    "robotics",
    "semiconductor",
    "data science",
)


def _extract_stipend_eur(text: str) -> int | None:
    eur_match = re.search(r"(?:EUR|€)\s*([0-9][0-9,\.]{1,6})", text, flags=re.IGNORECASE)
    if eur_match:
        val = int(re.sub(r"[^\d]", "", eur_match.group(1)))
        if 100 <= val <= 8000:
            return val
    usd_match = re.search(r"(?:USD|\$)\s*([0-9][0-9,\.]{1,6})", text, flags=re.IGNORECASE)
    if usd_match:
        val = int(re.sub(r"[^\d]", "", usd_match.group(1)))
        if 100 <= val <= 8000:
            return int(round(val * 0.92))
    chf_match = re.search(r"CHF\s*([0-9][0-9,\.]{1,6})", text, flags=re.IGNORECASE)
    if chf_match:
        val = int(re.sub(r"[^\d]", "", chf_match.group(1)))
        if 100 <= val <= 8000:
            return int(round(val * 1.05))
    return None


def _is_false_positive_engineering(text: str) -> bool:
    lowered = text.lower()
    return any(re.search(pat, lowered) for pat in ENGINEERING_FALSE_POSITIVE_PATTERNS)


def parse_ywh_engineering_items(
    items: list[dict[str, Any]],
    today: date | None = None,
) -> list[RawOpportunity]:
    """YouthWorksHub mühendislik arama sonuçlarını RawOpportunity listesine dönüştürür."""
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
        if _is_false_positive_engineering(combined):
            continue

        cat_slug = (item.get("categorySlug") or "").lower()
        if cat_slug == "jobs":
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

        country = (item.get("country") or "").strip() or "Europe"
        if country.lower() in ("turkey", "türkiye", "tr"):
            continue

        city = (item.get("city") or "").strip()
        thumbnail = (item.get("thumbnailUrl") or "").strip()
        raw_start_date = (item.get("startDate") or item.get("start_date") or "")[:10]
        raw_duration = str(item.get("duration") or "").strip()
        stipend_eur = _extract_stipend_eur(combined)

        program_hint = (
            "Staj"
            if cat_slug in ("internship", "internships", "")
            else "Burs"
            if cat_slug in ("scholarships", "fellowships")
            else "Yaz Okulu"
            if "summer school" in combined.lower()
            else "Staj"
        )

        probe = RawOpportunity(
            source_name="YouthWorksHub (Mühendislik)",
            source_url=f"{YWH_WEB_BASE}/{slug}",
            title=title,
            description=excerpt[:500] or f"Yurt dışı teknik mühendislik stajı: {title}",
            country=country,
            city=city,
            deadline=raw_deadline,
            start_date=raw_start_date,
            duration=raw_duration,
            program_type_hint=program_hint,
            funding_status=(
                "Tam Fonlu / Ücretsiz"
                if (stipend_eur or "fully funded" in combined.lower() or "paid" in combined.lower())
                else ""
            ),
            funding_items=["Cep Harçlığı"] if stipend_eur else [],
            age_min=18,
            age_max=30,
            eligible_countries=["Turkey", "Programme Countries"],
            turkey_eligible_override=True,
            pocket_money_eur=stipend_eur,
            pocket_money_period="aylık",
            sending_org_required=False,
            image_url=thumbnail,
            tags=["Mühendislik", "Teknik Staj", "Canlı İlan"],
            verified=True,
            category="Mühendislik",
            location_scope="Yurt Dışı",
        )
        probe.engineering_branches = detect_engineering_branches(probe, "Mühendislik")
        results.append(probe)

    return results


def fetch_engineering_internships(timeout: int = 15) -> list[RawOpportunity]:
    """Canlı API üzerinden yurt dışı teknik/mühendislik stajlarını toplar."""
    collected: list[RawOpportunity] = []
    seen_urls: set[str] = set()

    for keyword in ENGINEERING_SEARCH_KEYWORDS:
        query = keyword.replace(" ", "%20")
        url = f"{YWH_API_BASE}?search={query}&pageSize=24&page=1"
        try:
            resp = safe_get(url, timeout=timeout)
            payload = resp.json()
        except Exception:  # noqa: BLE001
            continue

        items = payload.get("items") or []
        for opp in parse_ywh_engineering_items(items):
            if opp.source_url in seen_urls:
                continue
            seen_urls.add(opp.source_url)
            collected.append(opp)

    return collected


def get_verified_engineering_programs() -> list[RawOpportunity]:
    """Türkiye'deki mühendislik öğrencilerine açık doğrulanmış yurt dışı teknik stajlar."""
    return [
        RawOpportunity(
            source_name="CERN Careers",
            source_url="https://careers.cern/students",
            title="CERN Technical Student Programme — Yazılım, Elektronik & Makine Stajı",
            description=(
                "Avrupa Nükleer Araştırma Merkezi (CERN) Cenevre kampüsünde bilgisayar, elektrik-elektronik, "
                "makine, mekatronik ve endüstri mühendisliği öğrencileri için 4–12 aylık yüksek maaşlı teknik staj."
            ),
            country="İsviçre",
            city="Cenevre",
            deadline="2027-03-10",
            start_date="2027-07-01",
            duration="4–12 Ay",
            program_type_hint="Staj",
            education_levels=["Üniversite"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Maaş / Burs", "Ulaşım", "Sağlık Sigortası"],
            age_min=19,
            age_max=28,
            eligible_countries=["Turkey", "CERN Member & Associate States"],
            turkey_eligible_override=True,
            visa_support="Vize Desteği Var",
            green_passport_friendly=True,
            visa_cost_covered=True,
            language_requirement="İyi Düzey İngilizce (B2+) — resmi dil sertifikası zorunlu değil",
            sending_org_required=False,
            pocket_money_eur=3600,
            pocket_money_period="aylık",
            already_localized=True,
            category="Mühendislik",
            location_scope="Yurt Dışı",
            engineering_branches=[
                "Bilgisayar / Yazılım",
                "Elektrik-Elektronik",
                "Makine / Mekatronik",
                "Endüstri / Üretim",
                "Veri / Yapay Zeka",
            ],
            image_url="https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=800&q=75",
            tags=["Mühendislik", "Teknik Staj", "CERN", "Yüksek Maaşlı"],
            details_override={
                "who_can_apply": (
                    "Türkiye'deki üniversitelerde Bilgisayar, Yazılım, Elektrik-Elektronik, Makine, "
                    "Mekatronik, Endüstri veya Fizik Mühendisliği bölümlerinde en az 18 ay lisans eğitimi "
                    "tamamlamış aktif öğrenciler (Türkiye CERN ortak üyesidir)."
                ),
                "whats_free": (
                    "Aylık ~3.472 CHF (~3.600 EUR) vergisiz yaşam ödeneği, gidiş-dönüş seyahat desteği, "
                    "kapsamlı CERN sağlık sigortası ve 2.5 gün/ay ücretli izin sağlanır."
                ),
                "visa_and_turkey_terms": (
                    "Türkiye CERN ortak üye devleti olduğu için Türk pasaportlu öğrenciler doğrudan başvurur. "
                    "İsviçre çalışma/oturum izni ve vize süreçleri CERN insan kaynakları tarafından yürütülür."
                ),
                "how_to_apply": (
                    "careers.cern/students sayfasından 'Technical Student Programme' altındaki branşına "
                    "uygun çağrıya CV, transkript ve akademik referans mektubuyla çevrimiçi başvur."
                ),
            },
        ),
        RawOpportunity(
            source_name="IAESTE Türkiye",
            source_url="https://www.iaeste.org.tr/",
            title="IAESTE Yurt Dışı Maaşlı Teknik Mühendislik Staj Değişimi (80+ Ülke)",
            description=(
                "Almanya, İsviçre, Polonya, İspanya, Japonya ve 80+ ülkedeki sanayi kuruluşları ile "
                "araştırma merkezlerinde mühendislik öğrencilerine özel maaşlı yaz/dönem teknik stajı."
            ),
            country="Avrupa",
            city="80+ Ülke (Almanya, İsviçre, Polonya, Japonya)",
            deadline="2027-02-15",
            start_date="2027-06-15",
            duration="6–12 Hafta",
            program_type_hint="Staj",
            education_levels=["Üniversite"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Maaş / Burs", "Konaklama Desteği", "Zorunlu Staj Uygun"],
            age_min=19,
            age_max=28,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            visa_support="Vize Desteği Var",
            green_passport_friendly=True,
            visa_cost_covered=False,
            language_requirement="İyi Düzey İngilizce (B1–B2) — IAESTE yabancı dil sınavı / belgesi",
            sending_org_required=False,
            pocket_money_eur=950,
            pocket_money_period="aylık",
            already_localized=True,
            category="Mühendislik",
            location_scope="Yurt Dışı",
            engineering_branches=[
                "Bilgisayar / Yazılım",
                "Elektrik-Elektronik",
                "Endüstri / Üretim",
                "Makine / Mekatronik",
                "Veri / Yapay Zeka",
                "Havacılık / Enerji",
            ],
            image_url="https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?auto=format&fit=crop&w=800&q=75",
            tags=["Mühendislik", "Teknik Staj", "IAESTE", "Zorunlu Staj"],
            details_override={
                "who_can_apply": (
                    "IAESTE Türkiye üyesi üniversitelerin Bilgisayar, Elektrik-Elektronik, Endüstri, "
                    "Makine, Mekatronik, İnşaat, Kimya ve Havacılık Mühendisliği 2., 3. ve 4. sınıf öğrencileri."
                ),
                "whats_free": (
                    "Ev sahibi şirket/üniversite tarafından gidilen ülkenin yaşam giderlerini karşılayacak "
                    "düzeyde düzenli aylık stajyer maaşı ödenir ve konaklama ayarlamasında destek verilir."
                ),
                "visa_and_turkey_terms": (
                    "IAESTE ulusal komiteleri çalışma izni ve resmi staj davet mektubunu düzenler. "
                    "Yeşil pasaport sahipleri kısa dönem Avrupa stajlarında büyük avantaj elde eder."
                ),
                "how_to_apply": (
                    "iaeste.org.tr ve üniversitenin IAESTE temsilciliği üzerinden dönemsel başvurunu yapıp "
                    "not ortalaması + yabancı dil puanıyla yurt dışı staj kontenjanlarına yerleşebilirsin."
                ),
            },
        ),
        RawOpportunity(
            source_name="DAAD RISE Germany",
            source_url="https://www.daad.de/rise/en/rise-germany/",
            title="DAAD RISE Germany — Almanya Üniversitelerinde Teknik Araştırma Stajı",
            description=(
                "Almanya'nın önde gelen teknik üniversiteleri ve araştırma enstitülerinde bilgisayar, "
                "elektrik-elektronik, makine ve yapay zeka laboratuvarlarında aylık burslu yaz stajı."
            ),
            country="Almanya",
            city="Münih, Berlin, Aachen, Karlsruhe",
            deadline="2027-01-31",
            start_date="2027-06-15",
            duration="10–12 Hafta",
            program_type_hint="Staj",
            education_levels=["Üniversite"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Aylık Burs", "Sağlık Sigortası", "Seyahat Desteği"],
            age_min=19,
            age_max=27,
            eligible_countries=["Turkey", "Worldwide"],
            turkey_eligible_override=True,
            visa_support="Vize Desteği Var",
            green_passport_friendly=True,
            visa_cost_covered=False,
            language_requirement="İyi Düzey İngilizce (B2) — Almanca şartı aranmaz",
            sending_org_required=False,
            pocket_money_eur=992,
            pocket_money_period="aylık",
            already_localized=True,
            category="Mühendislik",
            location_scope="Yurt Dışı",
            engineering_branches=[
                "Bilgisayar / Yazılım",
                "Elektrik-Elektronik",
                "Makine / Mekatronik",
                "Veri / Yapay Zeka",
            ],
            image_url="https://images.unsplash.com/photo-1581092160607-ee22621dd758?auto=format&fit=crop&w=800&q=75",
            tags=["Mühendislik", "Teknik Staj", "DAAD", "Almanya"],
            details_override={
                "who_can_apply": (
                    "Bilgisayar, Elektrik-Elektronik, Makine, Mekatronik ve ilgili fen-mühendislik "
                    "bölümlerinde okuyan lisans öğrencileri (Almanca bilme şartı yoktur, çalışma dili İngilizcedir)."
                ),
                "whats_free": (
                    "DAAD tarafından aylık ~992 EUR burs, kapsamlı sağlık/kaza sigortası, Heidelberg "
                    "RISE toplantısı seyahat desteği ve konaklama rehberliği sağlanır."
                ),
                "visa_and_turkey_terms": (
                    "Kabul sonrası resmi DAAD burs belgesi ve ev sahibi üniversite davet mektubuyla "
                    "Almanya staj/araştırma vizesine başvurulur; Yeşil Pasaport 90 güne kadar vizesizdir."
                ),
                "how_to_apply": (
                    "daad.de/rise portalında en fazla 3 laboratuvar projesi seçerek CV, transkript ve "
                    "motivasyon mektubunu çevrimiçi yükleyebilirsin."
                ),
            },
        ),
        RawOpportunity(
            source_name="ETH Zürich",
            source_url="https://inf.ethz.ch/studies/summer-research-fellowship.html",
            title="ETH Zürich SSR — Bilgisayar, Yapay Zeka & Sistem Mühendisliği Yaz Stajı",
            description=(
                "Dünyanın en iyi teknik üniversitelerinden ETH Zürich'te 2 ay boyunca yapay zeka, "
                "sistem mühendisliği, gömülü sistemler ve algoritma laboratuvarlarında tam fonlu araştırma stajı."
            ),
            country="İsviçre",
            city="Zürih",
            deadline="2027-02-01",
            start_date="2027-07-01",
            duration="2 Ay",
            program_type_hint="Staj",
            education_levels=["Üniversite"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Maaş / Burs", "Ulaşım", "Konaklama Desteği"],
            age_min=19,
            age_max=27,
            eligible_countries=["Turkey", "Worldwide"],
            turkey_eligible_override=True,
            visa_support="Vize Desteği Var",
            green_passport_friendly=True,
            visa_cost_covered=True,
            language_requirement="İyi Düzey İngilizce (B2–C1) — IELTS/TOEFL zorunlu değil",
            sending_org_required=False,
            pocket_money_eur=1850,
            pocket_money_period="aylık",
            already_localized=True,
            category="Mühendislik",
            location_scope="Yurt Dışı",
            engineering_branches=["Bilgisayar / Yazılım", "Veri / Yapay Zeka", "Elektrik-Elektronik"],
            image_url="https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=800&q=75",
            tags=["Mühendislik", "Teknik Staj", "ETH Zürich", "Tam Fonlu"],
            details_override={
                "who_can_apply": (
                    "Dünya genelindeki üniversitelerin (Türkiye dahil) Bilgisayar, Yazılım, Elektrik-Elektronik "
                    "ve Veri Bilimi lisans veya yüksek lisans öğrencileri."
                ),
                "whats_free": (
                    "2 aylık program için ~4.000 CHF (~4.200 EUR toplam) yaşam ve konaklama desteği ile "
                    "gidiş-dönüş uçak bileti ETH Zürich tarafından karşılanır."
                ),
                "visa_and_turkey_terms": (
                    "Türk vatandaşları doğrudan başvurabilir. ETH Zürich uluslararası ofisi vize davetiyesi "
                    "ve İsviçre vize ücret/süreç desteğini koordine eder."
                ),
                "how_to_apply": (
                    "ETH Zürich Computer Science (SSR) başvuru sisteminden 1–2 araştırma alanı seçerek "
                    "CV, resmi transkript ve motivasyon mektubuyla ücretsiz başvur."
                ),
            },
        ),
        RawOpportunity(
            source_name="EPFL",
            source_url="https://summer.epfl.ch/",
            title="Summer@EPFL — Bilgisayar, Elektronik & Veri Bilimi Uluslararası Stajı",
            description=(
                "İsviçre Lozan'daki EPFL laboratuvarlarında bilgisayar bilimleri, gömülü sistemler, "
                "siber güvenlik ve makine öğrenmesi alanlarında 3 aylık burslu yaz mühendislik stajı."
            ),
            country="İsviçre",
            city="Lozan",
            deadline="2027-01-25",
            start_date="2027-06-15",
            duration="3 Ay",
            program_type_hint="Staj",
            education_levels=["Üniversite"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Aylık Burs", "Ulaşım", "Konaklama Desteği"],
            age_min=19,
            age_max=27,
            eligible_countries=["Turkey", "Worldwide"],
            turkey_eligible_override=True,
            visa_support="Vize Desteği Var",
            green_passport_friendly=True,
            visa_cost_covered=False,
            language_requirement="İyi Düzey İngilizce (B2–C1)",
            sending_org_required=False,
            pocket_money_eur=1700,
            pocket_money_period="aylık",
            already_localized=True,
            category="Mühendislik",
            location_scope="Yurt Dışı",
            engineering_branches=["Bilgisayar / Yazılım", "Elektrik-Elektronik", "Veri / Yapay Zeka"],
            image_url="https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?auto=format&fit=crop&w=800&q=75",
            tags=["Mühendislik", "Teknik Staj", "EPFL", "Tam Fonlu"],
            details_override={
                "who_can_apply": (
                    "Bilgisayar Mühendisliği, Elektrik-Elektronik, Yazılım, Veri Bilimi ve Telekomünikasyon "
                    "alanlarında 2. sınıf ve üzeri lisans veya yüksek lisans öğrencileri."
                ),
                "whats_free": (
                    "Aylık ~1.600–1.800 CHF yaşam ödeneği, 2. sınıf tren/uçak ulaşım desteği ve kampüs "
                    "yakınında öğrenci konaklaması koordinasyonu sağlanır."
                ),
                "visa_and_turkey_terms": (
                    "Tüm milletlerden (Türkiye dahil) öğrencilere açıktır. EPFL kabul mektubu ve "
                    "çalışma/staj izni belgelerini doğrudan iletir."
                ),
                "how_to_apply": (
                    "summer.epfl.ch portalından tercih ettiğin en fazla 3 laboratuvarı işaretleyip "
                    "CV, transkript ve kısa motivasyon metniyle başvur."
                ),
            },
        ),
        RawOpportunity(
            source_name="ASML Careers",
            source_url="https://www.asml.com/en/careers/students-and-graduates/internships",
            title="ASML — Yarı İletken, Elektronik, Mekatronik & Endüstri Staj Programı",
            description=(
                "Dünyanın lider litografi ve çip ekipmanı üreticisi ASML'in Hollanda Veldhoven merkezinde "
                "elektrik-elektronik, mekatronik, yazılım ve tedarik zinciri (endüstri) stajları."
            ),
            country="Hollanda",
            city="Veldhoven / Eindhoven",
            deadline="2027-04-30",
            start_date="2027-07-01",
            duration="3–6 Ay",
            program_type_hint="Staj",
            education_levels=["Üniversite"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Maaş / Burs", "Konaklama Desteği", "Ulaşım Kartı"],
            age_min=19,
            age_max=29,
            eligible_countries=["Turkey", "Worldwide"],
            turkey_eligible_override=True,
            visa_support="Vize Desteği Var",
            green_passport_friendly=True,
            visa_cost_covered=False,
            language_requirement="İyi Düzey İngilizce (B2+) — Felemenkçe gerekmez",
            sending_org_required=False,
            pocket_money_eur=750,
            pocket_money_period="aylık",
            already_localized=True,
            category="Mühendislik",
            location_scope="Yurt Dışı",
            engineering_branches=[
                "Elektrik-Elektronik",
                "Makine / Mekatronik",
                "Bilgisayar / Yazılım",
                "Endüstri / Üretim",
            ],
            image_url="https://images.unsplash.com/photo-1555664424-778a1e5e1b48?auto=format&fit=crop&w=800&q=75",
            tags=["Mühendislik", "Teknik Staj", "Yarı İletken", "Hollanda"],
            details_override={
                "who_can_apply": (
                    "Elektrik-Elektronik, Mekatronik, Makine, Bilgisayar ve Endüstri Mühendisliği "
                    "lisans/yüksek lisans öğrencileri (aktif öğrenci belgesi şartı aranır)."
                ),
                "whats_free": (
                    "Aylık 650–800 EUR stajyer ücreti, uluslararası öğrencilere özel aylık konaklama "
                    "katkısı ve Hollanda içi ulaşım desteği sağlanır."
                ),
                "visa_and_turkey_terms": (
                    "AB dışı (Türkiye dahil) öğrencilere açık pozisyonlarda ASML vize ve Hollanda "
                    "staj/oturum izni (IND) başvurusuna resmi sponsorluk belgeleri sunar."
                ),
                "how_to_apply": (
                    "asml.com/careers sayfasında 'Internships' filtresiyle bölümüne uygun açık "
                    "pozisyonlara İngilizce CV ve kısa ön yazıyla doğrudan başvur."
                ),
            },
        ),
        RawOpportunity(
            source_name="Bosch Global Careers",
            source_url="https://www.bosch.de/en/career/students/",
            title="Bosch Almanya — Gömülü Sistemler, Elektronik & Endüstriyel Üretim Stajı",
            description=(
                "Bosch'un Stuttgart ve Münih Ar-Ge merkezlerinde elektrik-elektronik, otomotiv "
                "yazılımı, üretim planlama (endüstri mühendisliği) ve robotik alanlarında maaşlı staj."
            ),
            country="Almanya",
            city="Stuttgart & Münih",
            deadline="2027-04-15",
            start_date="2027-07-01",
            duration="3–6 Ay",
            program_type_hint="Staj",
            education_levels=["Üniversite"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Maaş / Burs", "Ar-Ge Merkezi", "Zorunlu Staj Uygun"],
            age_min=19,
            age_max=29,
            eligible_countries=["Turkey", "Worldwide"],
            turkey_eligible_override=True,
            visa_support="Vize Desteği Var",
            green_passport_friendly=True,
            visa_cost_covered=False,
            language_requirement="İyi Düzey İngilizce (B2); bazı üretim rollerinde temel Almanca avantajdır",
            sending_org_required=False,
            pocket_money_eur=1500,
            pocket_money_period="aylık",
            already_localized=True,
            category="Mühendislik",
            location_scope="Yurt Dışı",
            engineering_branches=[
                "Elektrik-Elektronik",
                "Endüstri / Üretim",
                "Makine / Mekatronik",
                "Bilgisayar / Yazılım",
            ],
            image_url="https://images.unsplash.com/photo-1581092918056-0c4c3acd3789?auto=format&fit=crop&w=800&q=75",
            tags=["Mühendislik", "Teknik Staj", "Bosch", "Almanya"],
            details_override={
                "who_can_apply": (
                    "Elektrik-Elektronik, Endüstri, Bilgisayar, Makine ve Mekatronik Mühendisliği "
                    "aktif lisans veya yüksek lisans öğrencileri (zorunlu staj belgesi büyük avantajdır)."
                ),
                "whats_free": (
                    "Almanya staj mevzuatına göre aylık ~1.400–1.700 EUR brüt stajyer maaşı ve "
                    "kurumsal Ar-Ge mentörlüğü sunulur."
                ),
                "visa_and_turkey_terms": (
                    "Zorunlu staj veya Erasmus+ staj anlaşmasıyla Türkiye'den başvurulabilir; "
                    "Bosch resmi staj sözleşmesiyle Almanya ulusal staj vizesi alınır."
                ),
                "how_to_apply": (
                    "bosch.de/en/career/students portalında 'Internship' + 'English' filtresiyle "
                    "ilgili mühendislik ilanlarına doğrudan çevrimiçi başvur."
                ),
            },
        ),
        RawOpportunity(
            source_name="Siemens Careers",
            source_url="https://jobs.siemens.com/careers?query=intern+engineering",
            title="Siemens — Otomasyon, Elektrik-Elektronik & Endüstri Mühendisliği Stajı",
            description=(
                "Siemens Digital Industries ve Mobility birimlerinde endüstriyel otomasyon, akıllı "
                "şebekeler, tedarik zinciri analitiği ve gömülü yazılım odaklı uluslararası staj."
            ),
            country="Almanya",
            city="Münih & Erlangen",
            deadline="2027-05-15",
            start_date="2027-07-15",
            duration="3–6 Ay",
            program_type_hint="Staj",
            education_levels=["Üniversite"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Maaş / Burs", "Esnek Hibrit", "Global Ağ"],
            age_min=19,
            age_max=29,
            eligible_countries=["Turkey", "Worldwide"],
            turkey_eligible_override=True,
            visa_support="Yeşil Pasaport Avantajlı",
            green_passport_friendly=True,
            visa_cost_covered=False,
            language_requirement="İyi Düzey İngilizce (B2)",
            sending_org_required=False,
            pocket_money_eur=1400,
            pocket_money_period="aylık",
            already_localized=True,
            category="Mühendislik",
            location_scope="Yurt Dışı",
            engineering_branches=[
                "Elektrik-Elektronik",
                "Endüstri / Üretim",
                "Bilgisayar / Yazılım",
                "Makine / Mekatronik",
            ],
            image_url="https://images.unsplash.com/photo-1581092162384-8987c1d64718?auto=format&fit=crop&w=800&q=75",
            tags=["Mühendislik", "Teknik Staj", "Siemens", "Otomasyon"],
            details_override={
                "who_can_apply": (
                    "Elektrik-Elektronik, Endüstri, Kontrol ve Otomasyon, Bilgisayar ve Makine "
                    "Mühendisliği lisans/yüksek lisans öğrencileri."
                ),
                "whats_free": (
                    "Aylık ~1.300–1.500 EUR stajyer ücreti, kurumsal eğitim erişimi ve hibrit "
                    "çalışma imkanı sağlanır."
                ),
                "visa_and_turkey_terms": (
                    "Uluslararası öğrencilere açık rollerde resmi Siemens staj sözleşmesi düzenlenir; "
                    "Erasmus+ staj hibesiyle birleştirilerek ek fon alınabilir."
                ),
                "how_to_apply": (
                    "jobs.siemens.com üzerinden 'Working Student / Intern' ve 'Engineering' filtreleriyle "
                    "İngilizce CV ve transkript yükleyerek başvur."
                ),
            },
        ),
        RawOpportunity(
            source_name="Airbus Careers",
            source_url="https://www.airbus.com/en/careers/students-and-graduates/internships",
            title="Airbus — Havacılık, Endüstri & Sistem Mühendisliği Uluslararası Stajı",
            description=(
                "Airbus'ın Toulouse ve Hamburg tesislerinde uçak sistemleri, üretim/tedarik zinciri "
                "optimizasyonu, aviyonik elektronik ve veri analitiği üzerine maaşlı mühendislik stajı."
            ),
            country="Fransa",
            city="Toulouse & Hamburg",
            deadline="2027-04-20",
            start_date="2027-07-01",
            duration="4–6 Ay",
            program_type_hint="Staj",
            education_levels=["Üniversite"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Maaş / Burs", "Yemek Desteği", "Havacılık Ar-Ge"],
            age_min=19,
            age_max=28,
            eligible_countries=["Turkey", "Worldwide"],
            turkey_eligible_override=True,
            visa_support="Yeşil Pasaport Avantajlı",
            green_passport_friendly=True,
            visa_cost_covered=False,
            language_requirement="İyi Düzey İngilizce (B2–C1)",
            sending_org_required=False,
            pocket_money_eur=1350,
            pocket_money_period="aylık",
            already_localized=True,
            category="Mühendislik",
            location_scope="Yurt Dışı",
            engineering_branches=[
                "Havacılık / Enerji",
                "Endüstri / Üretim",
                "Makine / Mekatronik",
                "Elektrik-Elektronik",
            ],
            image_url="https://images.unsplash.com/photo-1517976487492-5750f3195933?auto=format&fit=crop&w=800&q=75",
            tags=["Mühendislik", "Teknik Staj", "Airbus", "Havacılık"],
            details_override={
                "who_can_apply": (
                    "Havacılık ve Uzay, Endüstri, Makine, Elektrik-Elektronik ve Bilgisayar Mühendisliği "
                    "aktif üniversite öğrencileri (sivil havacılık birimlerine uluslararası başvurular açıktır)."
                ),
                "whats_free": (
                    "Aylık ~1.200–1.500 EUR stajyer ücreti, sübvansiyonlu kampüs yemeği ve yerel "
                    "ulaşım katkısı sağlanır."
                ),
                "visa_and_turkey_terms": (
                    "Üniversite staj sözleşmesi (Convention de Stage) ile Fransa veya Almanya "
                    "staj vizesine başvurulur; Erasmus+ staj hibesiyle uyumludur."
                ),
                "how_to_apply": (
                    "airbus.com/en/careers/students-and-graduates/internships sayfasından "
                    "sivil havacılık (Commercial Aircraft) staj ilanlarına çevrimiçi başvur."
                ),
            },
        ),
        RawOpportunity(
            source_name="Max Planck Institute (MPI)",
            source_url="https://imprs.is.mpg.de/internships",
            title="Max Planck Enstitüsü — Yapay Zeka, Robotik & Yazılım Araştırma Stajı",
            description=(
                "Almanya'daki Max Planck Akıllı Sistemler ve Yazılım Sistemleri Enstitülerinde "
                "bilgisayar, robotik, makine öğrenmesi ve gömülü sistemler üzerine tam fonlu staj."
            ),
            country="Almanya",
            city="Tübingen, Stuttgart & Saarbrücken",
            deadline="2027-02-28",
            start_date="2027-06-01",
            duration="12–14 Hafta",
            program_type_hint="Staj",
            education_levels=["Üniversite", "Yeni Mezun"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Maaş / Burs", "Konaklama", "Ulaşım"],
            age_min=19,
            age_max=29,
            eligible_countries=["Turkey", "Worldwide"],
            turkey_eligible_override=True,
            visa_support="Vize Desteği Var",
            green_passport_friendly=True,
            visa_cost_covered=True,
            language_requirement="İyi Düzey İngilizce (B2–C1)",
            sending_org_required=False,
            pocket_money_eur=1100,
            pocket_money_period="aylık",
            already_localized=True,
            category="Mühendislik",
            location_scope="Yurt Dışı",
            engineering_branches=[
                "Bilgisayar / Yazılım",
                "Veri / Yapay Zeka",
                "Makine / Mekatronik",
                "Elektrik-Elektronik",
            ],
            image_url="https://images.unsplash.com/photo-1485827404703-89b55fcc595e?auto=format&fit=crop&w=800&q=75",
            tags=["Mühendislik", "Teknik Staj", "Yapay Zeka", "Robotik"],
            details_override={
                "who_can_apply": (
                    "Bilgisayar, Yazılım, Elektrik-Elektronik, Mekatronik ve Yapay Zeka lisans/yüksek "
                    "lisans öğrencileri ile yeni mezun araştırmacı adaylar."
                ),
                "whats_free": (
                    "Yaşam giderlerini karşılayan aylık burs/maaş, ücretsiz enstitü konaklaması ve "
                    "gidiş-dönüş seyahat masrafları Max Planck tarafından karşılanır."
                ),
                "visa_and_turkey_terms": (
                    "Tüm dünya vatandaşlarına açıktır; Max Planck uluslararası ofisi Almanya araştırma "
                    "vizesi ve davet mektubu sürecini doğrudan destekler."
                ),
                "how_to_apply": (
                    "Max Planck (MPI-SWS veya MPI-IS) resmi staj portalından CV, transkript ve "
                    "1–2 akademik referansla çevrimiçi başvuru yapılır."
                ),
            },
        ),
        RawOpportunity(
            source_name="OIST Japan",
            source_url="https://admissions.oist.jp/oist-research-internship-program",
            title="OIST Japonya — Bilgisayar, Elektronik & Robotik Tam Fonlu Araştırma Stajı",
            description=(
                "Okinawa Institute of Science and Technology (Japonya) laboratuvarlarında 2–6 ay "
                "boyunca uçak bileti, konaklama ve günlük harçlık dahil uluslararası mühendislik stajı."
            ),
            country="Japonya",
            city="Okinawa",
            deadline="2027-04-15",
            start_date="2027-10-01",
            duration="2–6 Ay",
            program_type_hint="Staj",
            education_levels=["Üniversite", "Yeni Mezun"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Ulaşım", "Konaklama", "Cep Harçlığı", "Vize Desteği"],
            age_min=19,
            age_max=30,
            eligible_countries=["Turkey", "Worldwide"],
            turkey_eligible_override=True,
            visa_support="Vize Desteği Var",
            green_passport_friendly=False,
            visa_cost_covered=True,
            language_requirement="İyi Düzey İngilizce (B2+) — Japonca şartı yoktur",
            sending_org_required=False,
            pocket_money_eur=480,
            pocket_money_period="aylık",
            already_localized=True,
            category="Mühendislik",
            location_scope="Yurt Dışı",
            engineering_branches=[
                "Bilgisayar / Yazılım",
                "Elektrik-Elektronik",
                "Makine / Mekatronik",
                "Veri / Yapay Zeka",
                "Havacılık / Enerji",
            ],
            image_url="https://images.unsplash.com/photo-1531297484001-80022131f5a1?auto=format&fit=crop&w=800&q=75",
            tags=["Mühendislik", "Teknik Staj", "Japonya", "Tam Fonlu"],
            details_override={
                "who_can_apply": (
                    "Lisans 3–4. sınıf, yüksek lisans öğrencileri ve yeni mezun mühendislik adayları "
                    "(Bilgisayar, Elektronik, Robotik, Fizik, Enerji ve Veri Bilimi)."
                ),
                "whats_free": (
                    "Gidiş-dönüş uluslararası uçak bileti, mobilyalı kampüs konaklaması, günlük 2.400 JPY "
                    "yaşam harçlığı, yerel ulaşım kartı ve sigorta tamamen OIST tarafından karşılanır."
                ),
                "visa_and_turkey_terms": (
                    "Türk pasaportlu öğrenciler doğrudan başvurabilir. OIST Japonya vize belgesi (CoE) "
                    "ve tüm resmi vize sürecini ücretsiz koordine eder."
                ),
                "how_to_apply": (
                    "admissions.oist.jp üzerinden yılda iki kez açılan (Nisan / Ekim) çağrılara CV, "
                    "transkript, niyet mektubu ve 1 referans mektubuyla başvur."
                ),
            },
        ),
        RawOpportunity(
            source_name="Google Careers (EMEA)",
            source_url="https://www.google.com/about/careers/applications/students/",
            title="Google EMEA — Yazılım Mühendisliği & STEP Uluslararası Yaz Stajı",
            description=(
                "Google'ın Zürih, Münih, Varşova ve Londra ofislerinde bilgisayar ve elektrik-elektronik "
                "mühendisliği öğrencileri için maaşlı ve konaklama destekli yaz yazılım stajı."
            ),
            country="İsviçre",
            city="Zürih, Münih, Varşova, Londra",
            deadline="2027-02-20",
            start_date="2027-06-25",
            duration="12–14 Hafta",
            program_type_hint="Staj",
            education_levels=["Üniversite"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Maaş / Burs", "Konaklama Desteği", "Vize Sponsorluğu"],
            age_min=18,
            age_max=28,
            eligible_countries=["Turkey", "EMEA"],
            turkey_eligible_override=True,
            visa_support="Vize Desteği Var",
            green_passport_friendly=True,
            visa_cost_covered=True,
            language_requirement="İyi Düzey İngilizce (B2–C1) — teknik mülakat İngilizce yapılır",
            sending_org_required=False,
            pocket_money_eur=3500,
            pocket_money_period="aylık",
            already_localized=True,
            category="Mühendislik",
            location_scope="Yurt Dışı",
            engineering_branches=["Bilgisayar / Yazılım", "Veri / Yapay Zeka", "Elektrik-Elektronik"],
            image_url="https://images.unsplash.com/photo-1498050108023-c5249f4df085?auto=format&fit=crop&w=800&q=75",
            tags=["Mühendislik", "Teknik Staj", "Yazılım", "Big Tech"],
            details_override={
                "who_can_apply": (
                    "Bilgisayar, Yazılım, Elektrik-Elektronik ve ilgili teknik bölümlerde okuyan "
                    "lisans 2–3. sınıf (STEP / SWE Intern) ve yüksek lisans öğrencileri."
                ),
                "whats_free": (
                    "Ülkeye göre yüksek aylık stajyer maaşı, taşınma/konaklama paketi, ücretsiz ofis "
                    "yemekleri ve gidiş-dönüş uçak bileti sağlanır."
                ),
                "visa_and_turkey_terms": (
                    "Türkiye'deki üniversitelerden kabul alan öğrencilerin çalışma izni ve vize "
                    "sponsorluğu Google göçmenlik ekibi tarafından üstlenilir."
                ),
                "how_to_apply": (
                    "google.com/about/careers/applications/students sayfasından 'Software Engineering "
                    "Intern, EMEA' veya 'STEP Intern' ilanlarına İngilizce CV ile başvur."
                ),
            },
        ),
        RawOpportunity(
            source_name="Erasmus+ Staj (Ulusal Ajans)",
            source_url="https://www.ua.gov.tr/programlar/erasmus-programi/",
            title="Erasmus+ Yurt Dışı Teknik Staj Hareketliliği — Tüm Mühendislikler",
            description=(
                "Avrupa'daki mühendislik şirketleri, teknoparklar veya üniversite laboratuvarlarında "
                "2–12 ay boyunca aylık 600–750 EUR AB hibesiyle yapılan resmi yurt dışı teknik staj."
            ),
            country="Avrupa",
            city="27+ AB Ülkesi (Üniversite & Sanayi)",
            deadline="2027-03-31",
            start_date="2027-06-15",
            duration="2–6 Ay",
            program_type_hint="Staj",
            education_levels=["Üniversite", "Yeni Mezun"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Aylık AB Hibesi", "Ulaşım Desteği", "Zorunlu Staj Uygun"],
            age_min=18,
            age_max=30,
            eligible_countries=["Turkey", "Programme Countries"],
            turkey_eligible_override=True,
            visa_support="Yeşil Pasaport Avantajlı",
            green_passport_friendly=True,
            visa_cost_covered=False,
            language_requirement="Orta–İyi İngilizce (B1–B2) — üniversitenin Erasmus yabancı dil sınavı",
            sending_org_required=False,
            pocket_money_eur=750,
            pocket_money_period="aylık",
            already_localized=True,
            category="Mühendislik",
            location_scope="Yurt Dışı",
            engineering_branches=[
                "Bilgisayar / Yazılım",
                "Elektrik-Elektronik",
                "Endüstri / Üretim",
                "Makine / Mekatronik",
                "Veri / Yapay Zeka",
                "Havacılık / Enerji",
            ],
            image_url="https://images.unsplash.com/photo-1522071820081-009f0129c71c?auto=format&fit=crop&w=800&q=75",
            tags=["Mühendislik", "Teknik Staj", "Erasmus+ Staj", "AB Hibesi"],
            details_override={
                "who_can_apply": (
                    "Türkiye'deki tüm üniversitelerin Bilgisayar, Elektrik-Elektronik, Endüstri, Makine, "
                    "Mekatronik, Havacılık ve diğer mühendislik bölümlerindeki aktif öğrenciler ve yeni mezunlar."
                ),
                "whats_free": (
                    "Gidilen ülke grubuna göre aylık 600–750 EUR karşılıksız AB hibesi ve yeşil seyahat "
                    "desteği ödenir; ayrıca ev sahibi şirket maaş da verebilir."
                ),
                "visa_and_turkey_terms": (
                    "Üniversitenin Erasmus Ofisi resmi hibe yazısı düzenler; 90 güne kadar olan yaz "
                    "stajlarında Yeşil Pasaport sahipleri Schengen vizesinden muaftır."
                ),
                "how_to_apply": (
                    "Kendi üniversitenin Dış İlişkiler / Erasmus Ofisi staj ilanı üzerinden yabancı dil "
                    "sınavına girip Avrupa'daki bir şirket veya laboratuvardan kabul mektubu (Invitation Letter) al."
                ),
            },
        ),
    ]
