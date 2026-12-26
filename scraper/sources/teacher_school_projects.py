"""Öğretmen ve okul projeleri (Yurt İçi & Yurt Dışı) canlı tarayıcı ve doğrulanmış katalog.

İki katmanlı çalışır:
1. `fetch_teacher_school_projects`: Türkiye Ulusal Ajansı (ua.gov.tr) okul eğitimi / TCA
   duyuruları ve YouthWorksHub arama uç noktasından öğretmen/eğitimci çağrılarını canlı çeker.
2. `get_verified_teacher_school_programs`: Türkiye'deki öğretmenlerin ve okulların en çok
   başvurduğu yurt dışı (Erasmus+ KA122-SCH, KA210-SCH, KA122-VET, eTwinning/ESEP, TCA,
   Fulbright TEA, CERN Türk Öğretmen Programı) ve yurt içi (TÜBİTAK 4006, 4004/4005,
   2204-A/B, TEKNOFEST Okul Takımları) programları güncel takvimle sağlar.
"""

from __future__ import annotations

from datetime import date, timedelta
import re
from typing import Any

from bs4 import BeautifulSoup

from scraper.localizer import TEACHER_FALSE_POSITIVE_PATTERNS, detect_teacher_tracks
from scraper.models import RawOpportunity
from scraper.sources.base import extract_deadline_from_text, safe_get


YWH_API_BASE = "https://api.youthworkshub.org/api/posts"
YWH_WEB_BASE = "https://youthworkshub.org"
UA_ANNOUNCEMENTS_URL = "https://www.ua.gov.tr/haberler/"

TEACHER_SEARCH_KEYWORDS: tuple[str, ...] = (
    "teacher",
    "school education",
    "educator",
    "job shadowing",
)

UA_TEACHER_KEYWORDS: tuple[str, ...] = (
    "okul eğitimi",
    "öğretmen",
    "ka121",
    "ka122",
    "ka210",
    "ka220",
    "etwinning",
    "tca",
    "mesleki eğitim",
    "okul ortak",
)


def _is_false_positive_teacher(text: str) -> bool:
    lowered = text.lower()
    return any(re.search(pat, lowered) for pat in TEACHER_FALSE_POSITIVE_PATTERNS)


def parse_ywh_teacher_items(
    items: list[dict[str, Any]],
    today: date | None = None,
) -> list[RawOpportunity]:
    """YouthWorksHub öğretmen/eğitimci arama sonuçlarını RawOpportunity listesine çevirir."""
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
        if _is_false_positive_teacher(combined):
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
        city = (item.get("city") or "").strip()
        thumbnail = (item.get("thumbnailUrl") or "").strip()
        raw_start_date = (item.get("startDate") or item.get("start_date") or "")[:10]
        raw_duration = str(item.get("duration") or "").strip()

        raw_item = RawOpportunity(
            source_name="YouthWorksHub (Öğretmen & Okul)",
            source_url=f"{YWH_WEB_BASE}/{slug}",
            title=title,
            description=excerpt[:500] or f"Öğretmen ve eğitimcilere yönelik uluslararası program: {title}",
            country=country,
            city=city,
            deadline=raw_deadline,
            start_date=raw_start_date,
            duration=raw_duration,
            program_type_hint="Okul Projesi",
            education_levels=["Öğretmen / Eğitimci"],
            funding_status="Tam Fonlu / Ücretsiz" if "fully funded" in combined.lower() else "",
            age_min=22,
            age_max=65,
            eligible_countries=["Turkey", "Programme Countries"],
            turkey_eligible_override=True,
            sending_org_required=False,
            image_url=thumbnail,
            tags=["Öğretmen & Okul", "Canlı İlan"],
            verified=True,
            category="Öğretmen & Okul",
        )
        raw_item.teacher_tracks = detect_teacher_tracks(raw_item, "Öğretmen & Okul")
        results.append(raw_item)

    return results


def parse_ua_teacher_html(html: str, limit: int = 8) -> list[RawOpportunity]:
    """Türkiye Ulusal Ajansı haberlerinden okul eğitimi ve öğretmen çağrılarını süzer."""
    soup = BeautifulSoup(html, "lxml")
    results: list[RawOpportunity] = []
    seen_urls: set[str] = set()

    for link_el in soup.select("a[href]")[:160]:
        title = link_el.get_text(" ", strip=True)
        href = (link_el.get("href") or "").strip()
        if len(title) < 18 or not href:
            continue

        lowered = title.lower()
        if not any(kw in lowered for kw in UA_TEACHER_KEYWORDS):
            continue

        full_url = href if href.startswith("http") else f"https://www.ua.gov.tr{href}"
        if full_url in seen_urls:
            continue
        seen_urls.add(full_url)

        raw_item = RawOpportunity(
            source_name="Türkiye Ulusal Ajansı (Okul Eğitimi)",
            source_url=full_url,
            title=title,
            description=f"Türkiye Ulusal Ajansı resmi okul eğitimi ve öğretmen duyurusu: {title}.",
            country="Europe",
            city="Avrupa (Çoklu Şehir)",
            deadline=extract_deadline_from_text(title, default_days_ahead=35),
            program_type_hint="Okul Projesi",
            education_levels=["Öğretmen / Eğitimci"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["AB Hibesi", "Ulaşım", "Konaklama"],
            age_min=22,
            age_max=65,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            sending_org_required=False,
            already_localized=True,
            category="Öğretmen & Okul",
            location_scope="Yurt Dışı",
            tags=["Öğretmen & Okul", "Ulusal Ajans", "Canlı İlan"],
            verified=True,
        )
        raw_item.teacher_tracks = detect_teacher_tracks(raw_item, "Öğretmen & Okul")
        results.append(raw_item)
        if len(results) >= limit:
            break

    return results


def fetch_teacher_school_projects(timeout: int = 15) -> list[RawOpportunity]:
    """Ulusal Ajans ve YouthWorksHub üzerinden öğretmen & okul projelerini canlı toplar."""
    collected: list[RawOpportunity] = []
    seen_urls: set[str] = set()

    try:
        ua_resp = safe_get(UA_ANNOUNCEMENTS_URL, timeout=timeout)
        for opp in parse_ua_teacher_html(ua_resp.text):
            if opp.source_url in seen_urls:
                continue
            seen_urls.add(opp.source_url)
            collected.append(opp)
    except Exception:  # noqa: BLE001
        pass

    for keyword in TEACHER_SEARCH_KEYWORDS:
        query = keyword.replace(" ", "%20")
        url = f"{YWH_API_BASE}?search={query}&pageSize=20&page=1"
        try:
            resp = safe_get(url, timeout=timeout)
            payload = resp.json()
        except Exception:  # noqa: BLE001
            continue

        items = payload.get("items") or []
        for opp in parse_ywh_teacher_items(items):
            if opp.source_url in seen_urls:
                continue
            seen_urls.add(opp.source_url)
            collected.append(opp)

    return collected


def get_verified_teacher_school_programs() -> list[RawOpportunity]:
    """Yurt dışı ve yurt içi doğrulanmış öğretmen & okul proje programları kataloğu."""
    return [
        # --- YURT DIŞI ERASMUS+ & ULUSLARARASI ÖĞRETMEN / OKUL PROJELERİ ---
        RawOpportunity(
            source_name="Türkiye Ulusal Ajansı (Erasmus+)",
            source_url="https://www.ua.gov.tr/programlar/erasmus-programi/okul-egitimi/",
            title="Erasmus+ KA122-SCH — Öğretmen Yurt Dışı Kurs, İşbaşı Gözlem & Okul Hareketliliği",
            description=(
                "Okul öncesi, ilkokul, ortaokul ve lise öğretmenlerinin Avrupa'da yapılandırılmış "
                "eğitim kurslarına katılması, ortak okullarda işbaşı gözlem (job shadowing) yapması "
                "ve öğrencilerini yurt dışı okul hareketliliğine götürmesi için tam fonlu AB hibesi."
            ),
            country="Avrupa",
            city="AB & Program Ülkeleri",
            deadline="2027-02-19",
            start_date="2027-09-01",
            duration="1–2 Hafta (Proje: 6–18 Ay)",
            program_type_hint="Okul Projesi",
            education_levels=["Öğretmen / Eğitimci"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Ulaşım Hibesi", "Konaklama & Harcırah", "Kurs Ücreti"],
            age_min=22,
            age_max=65,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            visa_support="Yeşil Pasaport Avantajlı",
            green_passport_friendly=True,
            visa_cost_covered=False,
            language_requirement="Temel–Orta İngilizce (A2–B1) kurs/gözlem için yeterlidir",
            sending_org_required=False,
            already_localized=True,
            category="Öğretmen & Okul",
            location_scope="Yurt Dışı",
            teacher_tracks=["Erasmus+ KA1/KA2"],
            image_url="https://images.unsplash.com/photo-1509062522246-3755977927d7?auto=format&fit=crop&w=800&q=75",
            tags=["Öğretmen & Okul", "Kurumsal Başvuru", "Erasmus+ KA122"],
            details_override={
                "who_can_apply": (
                    "MEB'e bağlı resmi ve özel okul öncesi, ilkokul, ortaokul ve liselerde görev yapan "
                    "öğretmenler ile okul yöneticileri (başvuru bireysel değil, okul/kurum adına OID koduyla yapılır)."
                ),
                "whats_free": (
                    "Avrupa Komisyonu Erasmus+ hibesi kapsamında gidiş-dönüş uçak bileti (mesafe bandına göre), "
                    "günlük bireysel destek (konaklama + yemek harcırahı), kurs katılım ücreti (günlük €80'e kadar) "
                    "ve kurumsal destek bütçesi karşılanır."
                ),
                "visa_and_turkey_terms": (
                    "Türkiye Erasmus+ Program Ülkesidir. Yeşil (Hususi) Pasaport sahibi devlet okulu öğretmenleri "
                    "Schengen ülkelerine vizesiz gidebilir; Bordo pasaportlular için Ulusal Ajans destek yazısı verilir."
                ),
                "how_to_apply": (
                    "Okulun OID (Kuruluş Kimliği) ile Avrupa Komisyonu Erasmus+ Başvuru Portalı üzerinden "
                    "KA122-SCH kısa dönemli hareketlilik formu doldurulur ve Türkiye Ulusal Ajansı'na sunulur."
                ),
            },
        ),
        RawOpportunity(
            source_name="Türkiye Ulusal Ajansı (Erasmus+)",
            source_url="https://www.ua.gov.tr/programlar/erasmus-programi/isbirligi-ortakliklari/",
            title="Erasmus+ KA210-SCH — Küçük Ölçekli Avrupa Okul Ortaklıkları (€30.000–€60.000)",
            description=(
                "En az iki farklı ülkeden okulların STEM, yeşil okul, dijital dönüşüm veya kapsayıcı "
                "eğitim temasında birlikte proje geliştirip €30.000 veya €60.000 sabit hibe aldığı "
                "uluslararası okul ortaklığı programı."
            ),
            country="Avrupa",
            city="En Az 2 Avrupa Ülkesi",
            deadline="2027-03-05",
            start_date="2027-09-01",
            duration="6–24 Ay",
            program_type_hint="Okul Projesi",
            education_levels=["Öğretmen / Eğitimci"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["€30.000–€60.000 Hibe", "Öğretmen & Öğrenci Hareketliliği", "Proje Bütçesi"],
            age_min=22,
            age_max=65,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            visa_support="Yeşil Pasaport Avantajlı",
            green_passport_friendly=True,
            visa_cost_covered=False,
            language_requirement="Orta İngilizce (B1) — ortak okullarla iletişim ve raporlama için",
            sending_org_required=False,
            already_localized=True,
            category="Öğretmen & Okul",
            location_scope="Yurt Dışı",
            teacher_tracks=["Erasmus+ KA1/KA2", "eTwinning & Ortaklık"],
            image_url="https://images.unsplash.com/photo-1524178232363-1fb2b075b655?auto=format&fit=crop&w=800&q=75",
            tags=["Öğretmen & Okul", "Kurumsal Başvuru", "Erasmus+ KA210"],
            details_override={
                "who_can_apply": (
                    "Türkiye'deki tüm resmi ve özel okullar, İl/İlçe Milli Eğitim Müdürlükleri ve "
                    "eğitim odaklı STK'lar (proje ekibi öğretmenler tarafından yürütülür)."
                ),
                "whats_free": (
                    "Proje büyüklüğüne göre €30.000 veya €60.000 götürü (lump-sum) AB hibesi verilir. "
                    "Ulusötesi toplantılar, öğrenci-öğretmen hareketlilikleri ve eğitim materyalleri bu bütçeden karşılanır."
                ),
                "visa_and_turkey_terms": (
                    "Başvuru tamamen ücretsizdir. Türkiye koordinatör veya ortak ülke olabilir; Yeşil Pasaportlu "
                    "öğretmenler kısa dönemli proje toplantılarına Schengen vizesiz katılabilir."
                ),
                "how_to_apply": (
                    "eTwinning/ESEP üzerinden Avrupa'dan en az 1 ortak okul bulunarak Erasmus+ web formundan "
                    "KA210-SCH başvurusu Türkiye Ulusal Ajansı'na (ua.gov.tr) gönderilir."
                ),
            },
        ),
        RawOpportunity(
            source_name="Türkiye Ulusal Ajansı (Erasmus+ VET)",
            source_url="https://www.ua.gov.tr/programlar/erasmus-programi/mesleki-egitim/",
            title="Erasmus+ KA122-VET — Meslek Liseleri Öğretmen Gözlem & Öğrenci Yurt Dışı Staj Projesi",
            description=(
                "Mesleki ve Teknik Anadolu Liseleri öğretmenlerinin Avrupa'daki işletme ve okullarda "
                "işbaşı gözlem yapması, meslek lisesi öğrencilerinin ise 2–4 hafta yurt dışı beceri "
                "stajı yapması için tam fonlu AB projesi."
            ),
            country="Avrupa",
            city="Almanya, İtalya, İspanya, Çekya & AB",
            deadline="2027-02-19",
            start_date="2027-09-15",
            duration="2–4 Hafta",
            program_type_hint="Okul Projesi",
            education_levels=["Öğretmen / Eğitimci", "Lise"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Ulaşım", "Konaklama & Yemek", "Refakatçi Öğretmen Desteği"],
            age_min=22,
            age_max=65,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            visa_support="Yeşil Pasaport Avantajlı",
            green_passport_friendly=True,
            visa_cost_covered=False,
            language_requirement="Temel İngilizce yeterlidir; mesleki uygulama ağırlıklıdır",
            sending_org_required=False,
            already_localized=True,
            category="Öğretmen & Okul",
            location_scope="Yurt Dışı",
            teacher_tracks=["Erasmus+ KA1/KA2"],
            image_url="https://images.unsplash.com/photo-1581092160607-ee22621dd758?auto=format&fit=crop&w=800&q=75",
            tags=["Öğretmen & Okul", "Meslek Lisesi", "Kurumsal Başvuru"],
            details_override={
                "who_can_apply": (
                    "Mesleki ve Teknik Anadolu Liseleri (MTAL), MESEM ve mesleki eğitim kurumlarında görev yapan "
                    "alan öğretmenleri, koordinatörler ve refakatçi öğretmenler."
                ),
                "whats_free": (
                    "Öğretmen işbaşı gözlem, refakatçi öğretmen ve öğrenci staj hareketliliklerinin uçak bileti, "
                    "konaklama, yemek ve yerel ulaşım giderleri Erasmus+ hibesiyle %100 karşılanır."
                ),
                "visa_and_turkey_terms": (
                    "Türkiye Ulusal Ajansı (ua.gov.tr) üzerinden yürütülür. Yeşil Pasaportlu öğretmenler "
                    "vizesiz katılabilir; öğrenciler için ev sahibi kurum davet mektubuyla hizmet/eğitim vizesi alınır."
                ),
                "how_to_apply": (
                    "Meslek lisesinin OID numarasıyla Erasmus+ başvuru portalından KA122-VET proje teklifi hazırlanır."
                ),
            },
        ),
        RawOpportunity(
            source_name="European School Education Platform (ESEP)",
            source_url="https://school-education.ec.europa.eu/en/etwinning",
            title="eTwinning & ESEP — Avrupa Okul Ortaklıkları, Çevrimiçi Projeler & Mesleki Gelişim",
            description=(
                "Avrupa Komisyonu'nun resmi okul platformu ESEP üzerinden 40+ ülkeden öğretmenlerle "
                "ücretsiz çevrimiçi okul projeleri kurma, ortak bulma, sertifikalı kurslara katılma ve "
                "Ulusal/Avrupa Kalite Etiketi kazanma fırsatı."
            ),
            country="Çevrimiçi",
            city="Avrupa Geneli (40+ Ülke)",
            deadline="2027-06-30",
            start_date="2027-01-15",
            duration="2–9 Ay",
            program_type_hint="Okul Projesi",
            education_levels=["Öğretmen / Eğitimci"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["%100 Ücretsiz", "AB Sertifikası", "Erasmus+ Ortak Bulma"],
            age_min=22,
            age_max=65,
            eligible_countries=["Turkey", "Programme Countries"],
            turkey_eligible_override=True,
            visa_support="Belirtilmemiş",
            green_passport_friendly=True,
            visa_cost_covered=False,
            language_requirement="Temel İngilizce (A2–B1); Türkçe ortaklı projeler de açılabilir",
            sending_org_required=False,
            already_localized=True,
            category="Öğretmen & Okul",
            location_scope="Yurt Dışı",
            teacher_tracks=["eTwinning & Ortaklık"],
            image_url="https://images.unsplash.com/photo-1588072432836-e10032774350?auto=format&fit=crop&w=800&q=75",
            tags=["Öğretmen & Okul", "Bireysel & Okul", "eTwinning"],
            details_override={
                "who_can_apply": (
                    "Türkiye'deki tüm resmi ve özel okullarda (okul öncesi, ilkokul, ortaokul, lise) "
                    "görev yapan branş ve sınıf öğretmenleri ile okul yöneticileri."
                ),
                "whats_free": (
                    "Platform üyeliği, proje kurma, Avrupa Okul Ağı (European Schoolnet) çevrimiçi kursları "
                    "ve MEB/eTwinning Kalite Etiketi başvuruları tamamen ücretsizdir."
                ),
                "visa_and_turkey_terms": (
                    "Çevrimiçi yürütüldüğü için vize gerektirmez; başarı gösteren öğretmenler MEB YEĞİTEK "
                    "tarafından düzenlenen yüz yüze Avrupa çalıştaylarına fonlu davet edilebilir."
                ),
                "how_to_apply": (
                    "school-education.ec.europa.eu adresinde EU Login hesabı oluşturup okulunu seçerek "
                    "eTwinning kaydını tamamlaman yeterlidir (MEB il koordinatörlüğü onaylar)."
                ),
            },
        ),
        RawOpportunity(
            source_name="Türkiye Ulusal Ajansı (TCA)",
            source_url="https://www.ua.gov.tr/programlar/erasmus-programi/tca/",
            title="Erasmus+ TCA — Öğretmenler İçin Avrupa Temas Seminerleri & Ortak Bulma Çalıştayları",
            description=(
                "Türkiye Ulusal Ajansı ve Avrupa Ulusal Ajansları tarafından düzenlenen; öğretmenlerin "
                "yeni Erasmus+ okul projeleri yazmak üzere Avrupa'da 3–5 günlük temas seminerlerine "
                "tam fonlu katıldığı özel eğitim çağrıları."
            ),
            country="Avrupa",
            city="Çeşitli Avrupa Başkentleri",
            deadline="2027-04-30",
            start_date="2027-06-15",
            duration="3–5 Gün",
            program_type_hint="Okul Projesi",
            education_levels=["Öğretmen / Eğitimci"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Ulaşım", "Konaklama", "Yemek & Seminer"],
            age_min=22,
            age_max=65,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            visa_support="Yeşil Pasaport Avantajlı",
            green_passport_friendly=True,
            visa_cost_covered=False,
            language_requirement="İyi Düzey İngilizce (B1–B2) seminer dili olarak gereklidir",
            sending_org_required=False,
            already_localized=True,
            category="Öğretmen & Okul",
            location_scope="Yurt Dışı",
            teacher_tracks=["Erasmus+ KA1/KA2", "Yurt Dışı Kurs / Burs"],
            image_url="https://images.unsplash.com/photo-1517245386807-bb43f82c33c4?auto=format&fit=crop&w=800&q=75",
            tags=["Öğretmen & Okul", "Bireysel Başvuru", "TCA Semineri"],
            details_override={
                "who_can_apply": (
                    "Erasmus+ okul eğitimi projesi geliştirmek isteyen öğretmenler, okul müdürleri, "
                    "proje koordinatörleri ve İl/İlçe MEM Ar-Ge uzmanları."
                ),
                "whats_free": (
                    "Seminer katılım ücreti, otel konaklaması, yemekler ve Türkiye'den gidiş-dönüş "
                    "uçak bileti masrafları Ulusal Ajans TCA bütçesinden karşılanır."
                ),
                "visa_and_turkey_terms": (
                    "Başvurular doğrudan Türkiye Ulusal Ajansı (ua.gov.tr) ve SALTO Eğitim/TCA portalı "
                    "üzerinden alınır. Yeşil Pasaportlular vizesiz katılabilir."
                ),
                "how_to_apply": (
                    "ua.gov.tr/haberler sayfasındaki açık TCA (Ulusötesi İşbirliği Faaliyetleri) "
                    "çağrılarını takip ederek çevrimiçi başvuru formunu doldur."
                ),
            },
        ),
        RawOpportunity(
            source_name="Türkiye Fulbright Eğitim Komisyonu",
            source_url="https://fulbright.org.tr/",
            title="Fulbright TEA — Türk Öğretmenler İçin ABD'de 6 Haftalık Tam Fonlu Mesleki Gelişim",
            description=(
                "Türkiye'de ortaokul ve liselerde görev yapan İngilizce, Matematik, Fen, Sosyal Bilgiler "
                "ve Özel Eğitim öğretmenlerine ABD'deki bir üniversitede 6 haftalık tam burslu akademik "
                "seminer ve Amerikan okullarında gözlem programı."
            ),
            country="ABD",
            city="ABD Partner Üniversiteleri",
            deadline="2027-03-15",
            start_date="2027-09-10",
            duration="6 Hafta",
            program_type_hint="Burs",
            education_levels=["Öğretmen / Eğitimci"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Uçak Bileti", "Konaklama & Yemek", "Vize & Sağlık Sigortası"],
            age_min=24,
            age_max=60,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            visa_support="Vize Desteği Var",
            green_passport_friendly=False,
            visa_cost_covered=True,
            language_requirement="İyi Düzey İngilizce (TOEFL / IELTS veya Fulbright dil değerlendirmesi)",
            sending_org_required=False,
            already_localized=True,
            category="Öğretmen & Okul",
            location_scope="Yurt Dışı",
            teacher_tracks=["Yurt Dışı Kurs / Burs"],
            image_url="https://images.unsplash.com/photo-1523050854058-8df90110c9f1?auto=format&fit=crop&w=800&q=75",
            tags=["Öğretmen & Okul", "Bireysel Başvuru", "Fulbright"],
            details_override={
                "who_can_apply": (
                    "Türkiye'de tam zamanlı görev yapan, en az 3 yıl deneyimli ortaokul veya lise "
                    "öğretmenleri (İngilizce, Fen, Matematik, Sosyal Bilimler, Özel Eğitim branşları)."
                ),
                "whats_free": (
                    "J-1 vize ücreti, gidiş-dönüş uluslararası uçak bileti, ABD'de konaklama, yemek, "
                    "sağlık sigortası, eğitim materyalleri ve cep harçlığı Fulbright tarafından %100 karşılanır."
                ),
                "visa_and_turkey_terms": (
                    "ABD J-1 değişim vizesi süreç ve ücretleri Fulbright Komisyonu tarafından yürütülür; "
                    "MEB öğretmenleri izinli/görevli sayılma prosedürüyle katılabilir."
                ),
                "how_to_apply": (
                    "fulbright.org.tr adresindeki 'Fulbright TEA Programı' sayfasından çevrimiçi "
                    "başvuru formu, referans mektupları ve okul müdürü izin formu ile başvurulur."
                ),
            },
        ),
        RawOpportunity(
            source_name="CERN Teacher Programmes",
            source_url="https://teacher-programmes.web.cern.ch/national-teacher-programmes",
            title="CERN Türk Öğretmen Programı — İsviçre'de Tam Fonlu Fizik & STEM Eğitimi",
            description=(
                "Türkiye'deki lise fizik, fen bilimleri, matematik ve bilişim öğretmenlerinin Cenevre'deki "
                "CERN laboratuvarlarında 1 haftalık Türkçe/İngilizce parçacık fiziği seminerlerine ve "
                "deney ziyaretlerine tam fonlu katılım programı."
            ),
            country="İsviçre",
            city="Cenevre (CERN)",
            deadline="2027-04-15",
            start_date="2027-08-25",
            duration="1 Hafta",
            program_type_hint="Okul Projesi",
            education_levels=["Öğretmen / Eğitimci"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["CERN Eğitimi", "Konaklama", "Ulaşım & Yemek Desteği"],
            age_min=22,
            age_max=65,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            visa_support="Yeşil Pasaport Avantajlı",
            green_passport_friendly=True,
            visa_cost_covered=False,
            language_requirement="Türkçe (Ulusal Program) / Uluslararası programda B2 İngilizce",
            sending_org_required=False,
            already_localized=True,
            category="Öğretmen & Okul",
            location_scope="Yurt Dışı",
            teacher_tracks=["Yurt Dışı Kurs / Burs"],
            image_url="https://images.unsplash.com/photo-1532094349884-543bc11b234d?auto=format&fit=crop&w=800&q=75",
            tags=["Öğretmen & Okul", "Bireysel Başvuru", "STEM / CERN"],
            details_override={
                "who_can_apply": (
                    "Türkiye'deki resmi ve özel liselerde aktif görev yapan Fizik, Fen Bilimleri, "
                    "Kimya, Matematik ve Bilişim Teknolojileri öğretmenleri."
                ),
                "whats_free": (
                    "CERN eğitim programı, laboratuvar ziyaretleri, CERN kampüsü konaklama ve yemek "
                    "giderleri desteklenir; uluslararası programda ek ulaşım bursu başvurusu yapılabilir."
                ),
                "visa_and_turkey_terms": (
                    "Türkiye CERN ortak üyesi olduğu için her yıl Türk Öğretmen Çalıştayı düzenlenir. "
                    "Yeşil Pasaportlular İsviçre'ye vizesiz girebilir; Bordo pasaportlulara CERN davet mektubu verilir."
                ),
                "how_to_apply": (
                    "teacher-programmes.web.cern.ch üzerinden Ulusal Türk Öğretmen Programı veya "
                    "International High School Teacher (HST) çağrısına çevrimiçi başvurulur."
                ),
            },
        ),
        # --- YURT İÇİ RESMİ OKUL PROJELERİ (TÜBİTAK & TEKNOFEST) ---
        RawOpportunity(
            source_name="TÜBİTAK Bilim ve Toplum (4006)",
            source_url="https://bilimiz.tubitak.gov.tr/",
            title="TÜBİTAK 4006 Bilim Fuarları — Öğretmen Yürütücülüğünde Okul Proje Hibesi",
            description=(
                "5–12. sınıf öğrencilerinin öğretmen danışmanlığında hazırladığı araştırma, inceleme ve "
                "tasarım projelerini okulda sergilemesi için TÜBİTAK tarafından verilen resmi malzeme "
                "ve hazırlık hibesi."
            ),
            country="Türkiye",
            city="81 İl (Tüm Okullar)",
            deadline="2027-03-10",
            start_date="2027-05-15",
            duration="1 Eğitim Dönemi",
            program_type_hint="Okul Projesi",
            education_levels=["Öğretmen / Eğitimci"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Proje Hibesi", "Ücretsiz Başvuru", "TÜBİTAK Resmi"],
            age_min=22,
            age_max=65,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            language_requirement="Türkçe",
            sending_org_required=False,
            already_localized=True,
            category="Öğretmen & Okul",
            location_scope="Yurt İçi",
            teacher_tracks=["TÜBİTAK & Yurt İçi"],
            image_url="https://images.unsplash.com/photo-1503676260728-1c00da094a0b?auto=format&fit=crop&w=800&q=75",
            tags=["Öğretmen & Okul", "Yurt İçi", "TÜBİTAK 4006"],
            details_override={
                "who_can_apply": (
                    "MEB'e bağlı resmi ortaokullar, imam hatip ortaokulları, liseler ve BİLSEM'lerde "
                    "görev yapan kadrolu/sözleşmeli öğretmenler (proje yürütücüsü olarak)."
                ),
                "whats_free": (
                    "Başvuru tamamen ücretsizdir. Onaylanan her okulun proje sayısına göre sarf malzeme, "
                    "poster/afiş ve sergileme giderleri için doğrudan TÜBİTAK proje bütçesi aktarılır."
                ),
                "visa_and_turkey_terms": (
                    "Yurt içi resmi MEB–TÜBİTAK programıdır (vize gerekmez). Proje yürütücüsü öğretmenlere "
                    "MEB mevzuatı kapsamında ek hizmet puanı ve katılım belgesi sağlanır."
                ),
                "how_to_apply": (
                    "bilimiz.tubitak.gov.tr portalından ARBİS kaydı olan yürütücü öğretmen tarafından "
                    "alt projeler girilir ve okul müdürlüğü/il temsilcisi onayıyla gönderilir."
                ),
            },
        ),
        RawOpportunity(
            source_name="TÜBİTAK Bilim ve Toplum (4004 / 4005)",
            source_url="https://www.tubitak.gov.tr/tr/destekler/bilim-ve-toplum/ulusal-destek-programlari",
            title="TÜBİTAK 4004 & 4005 — Doğa Eğitimi ve Yenilikçi Öğretmen Uygulamaları Hibesi",
            description=(
                "Öğretmenlere yenilikçi öğretim yöntemleri, STEM, yapay zeka ve doğa eğitimi atölyeleri "
                "sunan (4005) veya öğrencilere bilim okulu düzenleyen (4004) tam fonlu ulusal proje destekleri."
            ),
            country="Türkiye",
            city="81 İl (Okul & Üniversite)",
            deadline="2027-02-25",
            start_date="2027-06-20",
            duration="1–2 Hafta",
            program_type_hint="Okul Projesi",
            education_levels=["Öğretmen / Eğitimci"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Proje Bütçesi", "Konaklama & Yemek", "Ücretsiz Katılım"],
            age_min=22,
            age_max=65,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            language_requirement="Türkçe",
            sending_org_required=False,
            already_localized=True,
            category="Öğretmen & Okul",
            location_scope="Yurt İçi",
            teacher_tracks=["TÜBİTAK & Yurt İçi"],
            image_url="https://images.unsplash.com/photo-1577896851231-70ef18881754?auto=format&fit=crop&w=800&q=75",
            tags=["Öğretmen & Okul", "Yurt İçi", "TÜBİTAK 4004/4005"],
            details_override={
                "who_can_apply": (
                    "Proje yürütücüsü olarak en az tezli yüksek lisans mezunu öğretmenler/akademisyenler; "
                    "katılımcı olarak ise Türkiye genelindeki tüm branş öğretmenleri başvurabilir."
                ),
                "whats_free": (
                    "TÜBİTAK 4005 projelerine katılımcı olarak seçilen öğretmenlerin konaklama, yemek, "
                    "atölye materyali ve şehirlerarası ulaşım giderleri proje bütçesinden karşılanır."
                ),
                "visa_and_turkey_terms": (
                    "Yurt içi resmi programdır (vize gerekmez). Proje çağrıları ve katılımcı duyuruları "
                    "TÜBİTAK Bilim ve Toplum Başkanlığı üzerinden ilan edilir."
                ),
                "how_to_apply": (
                    "Proje yazmak için bilimiz.tubitak.gov.tr adresinden çağrı döneminde başvurulur; "
                    "katılımcı olmak için onaylanan 4005 projelerinin duyuru formları doldurulur."
                ),
            },
        ),
        RawOpportunity(
            source_name="TÜBİTAK BİDEB (2204-A / 2204-B)",
            source_url="https://www.tubitak.gov.tr/tr/yarismalar/icerik-lise-ogrencileri-arastirma-projeleri-yarismasi",
            title="TÜBİTAK 2204-A & 2204-B — Lise & Ortaokul Araştırma Projeleri (Danışman Öğretmen)",
            description=(
                "Ortaokul (2204-B) ve lise (2204-A) öğrencilerinin bir öğretmen danışmanlığında 12 farklı "
                "alanda bilimsel araştırma projesi hazırlayıp bölge ve Türkiye finallerinde ödül kazandığı "
                "resmi proje yarışması."
            ),
            country="Türkiye",
            city="81 İl & Bölge Finalleri",
            deadline="2027-02-15",
            start_date="2027-04-01",
            duration="3–5 Ay",
            program_type_hint="Okul Projesi",
            education_levels=["Öğretmen / Eğitimci", "Lise"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Ücretsiz Başvuru", "Para Ödülü", "Final Ulaşım & Konaklama"],
            age_min=22,
            age_max=65,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            language_requirement="Türkçe",
            sending_org_required=False,
            already_localized=True,
            category="Öğretmen & Okul",
            location_scope="Yurt İçi",
            teacher_tracks=["TÜBİTAK & Yurt İçi"],
            image_url="https://images.unsplash.com/photo-1580582932707-520aed937b7b?auto=format&fit=crop&w=800&q=75",
            tags=["Öğretmen & Okul", "Yurt İçi", "TÜBİTAK 2204"],
            details_override={
                "who_can_apply": (
                    "Türkiye'deki tüm resmi ve özel ortaokul/liselerde görev yapan öğretmenler "
                    "(danışman öğretmen olarak) ve 5–12. sınıf öğrencileri."
                ),
                "whats_free": (
                    "Başvuru ücretsizdir. Bölge ve Türkiye finaline kalan danışman öğretmen ve öğrencilerin "
                    "ulaşım/konaklama masrafları TÜBİTAK tarafından karşılanır; dereceye giren danışmanlara para ödülü verilir."
                ),
                "visa_and_turkey_terms": (
                    "Yurt içi resmi programdır (vize gerekmez). Türkiye finalinde derece alan projeler "
                    "ISEF (ABD) ve EUCYS (Avrupa) gibi uluslararası yarışmalara fonlu gönderilir."
                ),
                "how_to_apply": (
                    "ebideb.tubitak.gov.tr portalından danışman öğretmen ve öğrenci bilgileriyle proje raporu yüklenir."
                ),
            },
        ),
        RawOpportunity(
            source_name="TEKNOFEST & T3 Vakfı",
            source_url="https://www.teknofest.org/tr/yarismalar/",
            title="TEKNOFEST Eğitim Teknolojileri & Okul Takımları — Danışman Öğretmen Desteği",
            description=(
                "İlkokul, ortaokul ve lise öğretmenlerinin danışmanlığında kurulan okul takımlarının "
                "Eğitim Teknolojileri, İnsanlık Yararına Teknoloji ve Çevre/Enerji kategorilerinde "
                "malzeme desteği ve final ulaşım/konaklama hibesiyle yarışması."
            ),
            country="Türkiye",
            city="Türkiye Geneli (Final Şehri)",
            deadline="2027-02-28",
            start_date="2027-08-15",
            duration="4–6 Ay",
            program_type_hint="Okul Projesi",
            education_levels=["Öğretmen / Eğitimci", "Lise"],
            funding_status="Tam Fonlu / Ücretsiz",
            funding_items=["Malzeme Desteği", "Final Ulaşım & Konaklama", "Ücretsiz Başvuru"],
            age_min=22,
            age_max=65,
            eligible_countries=["Turkey"],
            turkey_eligible_override=True,
            language_requirement="Türkçe",
            sending_org_required=False,
            already_localized=True,
            category="Öğretmen & Okul",
            location_scope="Yurt İçi",
            teacher_tracks=["TÜBİTAK & Yurt İçi"],
            image_url="https://images.unsplash.com/photo-1531482615713-2afd69097998?auto=format&fit=crop&w=800&q=75",
            tags=["Öğretmen & Okul", "Yurt İçi", "TEKNOFEST"],
            details_override={
                "who_can_apply": (
                    "Türkiye'deki tüm ilkokul, ortaokul, lise ve BİLSEM öğretmenleri (takım danışmanı olarak) "
                    "ile kurdukları öğrenci takımları."
                ),
                "whats_free": (
                    "Başvuru ücretsizdir. Ön değerlendirmeyi geçen okul takımlarına teknik malzeme desteği, "
                    "finale kalan takım ve danışman öğretmene ulaşım, konaklama ve yemek desteği sağlanır."
                ),
                "visa_and_turkey_terms": (
                    "Yurt içi programdır (vize gerekmez). Danışman öğretmenlere TEKNOFEST katılım sertifikası "
                    "ve derece ödülleri verilir."
                ),
                "how_to_apply": (
                    "teknofest.org üzerinden KYS (Kurumsal Yönetim Sistemi) hesabı açarak takım ve "
                    "danışman öğretmen kaydı oluşturulur."
                ),
            },
        ),
    ]
