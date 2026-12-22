"""Sıfır maliyetli kural tabanlı Türkçe yerelleştirme ve şablon sentezleyici.

Harici ücretli LLM API'si gerektirmez; ham İngilizce alanları ve etiketleri
doğal, genç dostu Türkçeye dönüştürür. İsteğe bağlı ücretsiz LLM kancası
ortam değişkeni ile açılabilir (varsayılan: kapalı).
"""

from __future__ import annotations

import os
import re
from typing import Callable

from scraper.fx import eur_to_try_approx
from scraper.models import FxRates, OpportunityDetailsTR, RawOpportunity


# Ülke eşleme tablosu: (kod, Türkçe ad, bayrak, Schengen mi?)
COUNTRY_MAP: dict[str, tuple[str, str, str, bool]] = {
    "germany": ("DE", "Almanya", "🇩🇪", True),
    "almanya": ("DE", "Almanya", "🇩🇪", True),
    "de": ("DE", "Almanya", "🇩🇪", True),
    "portugal": ("PT", "Portekiz", "🇵🇹", True),
    "portekiz": ("PT", "Portekiz", "🇵🇹", True),
    "pt": ("PT", "Portekiz", "🇵🇹", True),
    "italy": ("IT", "İtalya", "🇮🇹", True),
    "italya": ("IT", "İtalya", "🇮🇹", True),
    "it": ("IT", "İtalya", "🇮🇹", True),
    "spain": ("ES", "İspanya", "🇪🇸", True),
    "ispanya": ("ES", "İspanya", "🇪🇸", True),
    "es": ("ES", "İspanya", "🇪🇸", True),
    "france": ("FR", "Fransa", "🇫🇷", True),
    "fransa": ("FR", "Fransa", "🇫🇷", True),
    "fr": ("FR", "Fransa", "🇫🇷", True),
    "netherlands": ("NL", "Hollanda", "🇳🇱", True),
    "hollanda": ("NL", "Hollanda", "🇳🇱", True),
    "nl": ("NL", "Hollanda", "🇳🇱", True),
    "poland": ("PL", "Polonya", "🇵🇱", True),
    "polonya": ("PL", "Polonya", "🇵🇱", True),
    "pl": ("PL", "Polonya", "🇵🇱", True),
    "austria": ("AT", "Avusturya", "🇦🇹", True),
    "avusturya": ("AT", "Avusturya", "🇦🇹", True),
    "at": ("AT", "Avusturya", "🇦🇹", True),
    "sweden": ("SE", "İsveç", "🇸🇪", True),
    "isveç": ("SE", "İsveç", "🇸🇪", True),
    "se": ("SE", "İsveç", "🇸🇪", True),
    "finland": ("FI", "Finlandiya", "🇫🇮", True),
    "finlandiya": ("FI", "Finlandiya", "🇫🇮", True),
    "fi": ("FI", "Finlandiya", "🇫🇮", True),
    "denmark": ("DK", "Danimarka", "🇩🇰", True),
    "danimarka": ("DK", "Danimarka", "🇩🇰", True),
    "dk": ("DK", "Danimarka", "🇩🇰", True),
    "belgium": ("BE", "Belçika", "🇧🇪", True),
    "belçika": ("BE", "Belçika", "🇧🇪", True),
    "be": ("BE", "Belçika", "🇧🇪", True),
    "czechia": ("CZ", "Çekya", "🇨🇿", True),
    "czech republic": ("CZ", "Çekya", "🇨🇿", True),
    "çekya": ("CZ", "Çekya", "🇨🇿", True),
    "cz": ("CZ", "Çekya", "🇨🇿", True),
    "hungary": ("HU", "Macaristan", "🇭🇺", True),
    "macaristan": ("HU", "Macaristan", "🇭🇺", True),
    "hu": ("HU", "Macaristan", "🇭🇺", True),
    "greece": ("GR", "Yunanistan", "🇬🇷", True),
    "yunanistan": ("GR", "Yunanistan", "🇬🇷", True),
    "gr": ("GR", "Yunanistan", "🇬🇷", True),
    "romania": ("RO", "Romanya", "🇷🇴", True),
    "romanya": ("RO", "Romanya", "🇷🇴", True),
    "ro": ("RO", "Romanya", "🇷🇴", True),
    "bulgaria": ("BG", "Bulgaristan", "🇧🇬", True),
    "bulgaristan": ("BG", "Bulgaristan", "🇧🇬", True),
    "bg": ("BG", "Bulgaristan", "🇧🇬", True),
    "croatia": ("HR", "Hırvatistan", "🇭🇷", True),
    "hırvatistan": ("HR", "Hırvatistan", "🇭🇷", True),
    "hr": ("HR", "Hırvatistan", "🇭🇷", True),
    "estonia": ("EE", "Estonya", "🇪🇪", True),
    "estonya": ("EE", "Estonya", "🇪🇪", True),
    "ee": ("EE", "Estonya", "🇪🇪", True),
    "latvia": ("LV", "Letonya", "🇱🇻", True),
    "letonya": ("LV", "Letonya", "🇱🇻", True),
    "lv": ("LV", "Letonya", "🇱🇻", True),
    "lithuania": ("LT", "Litvanya", "🇱🇹", True),
    "litvanya": ("LT", "Litvanya", "🇱🇹", True),
    "lt": ("LT", "Litvanya", "🇱🇹", True),
    "slovakia": ("SK", "Slovakya", "🇸🇰", True),
    "slovakya": ("SK", "Slovakya", "🇸🇰", True),
    "sk": ("SK", "Slovakya", "🇸🇰", True),
    "slovenia": ("SI", "Slovenya", "🇸🇮", True),
    "slovenya": ("SI", "Slovenya", "🇸🇮", True),
    "si": ("SI", "Slovenya", "🇸🇮", True),
    "norway": ("NO", "Norveç", "🇳🇴", True),
    "norveç": ("NO", "Norveç", "🇳🇴", True),
    "no": ("NO", "Norveç", "🇳🇴", True),
    "switzerland": ("CH", "İsviçre", "🇨🇭", True),
    "isviçre": ("CH", "İsviçre", "🇨🇭", True),
    "ch": ("CH", "İsviçre", "🇨🇭", True),
    "united kingdom": ("GB", "Birleşik Krallık", "🇬🇧", False),
    "uk": ("GB", "Birleşik Krallık", "🇬🇧", False),
    "birleşik krallık": ("GB", "Birleşik Krallık", "🇬🇧", False),
    "ireland": ("IE", "İrlanda", "🇮🇪", False),
    "irlanda": ("IE", "İrlanda", "🇮🇪", False),
    "south korea": ("KR", "Güney Kore", "🇰🇷", False),
    "güney kore": ("KR", "Güney Kore", "🇰🇷", False),
    "japan": ("JP", "Japonya", "🇯🇵", False),
    "japonya": ("JP", "Japonya", "🇯🇵", False),
    "usa": ("US", "ABD", "🇺🇸", False),
    "united states": ("US", "ABD", "🇺🇸", False),
    "abd": ("US", "ABD", "🇺🇸", False),
    "europe": ("EU", "Avrupa (Çoklu Ülke)", "🇪🇺", True),
    "avrupa": ("EU", "Avrupa (Çoklu Ülke)", "🇪🇺", True),
}

CITY_TR_MAP: dict[str, str] = {
    "lisbon": "Lizbon",
    "rome": "Roma",
    "milan": "Milano",
    "venice": "Venedik",
    "florence": "Floransa",
    "vienna": "Viyana",
    "brussels": "Brüksel",
    "warsaw": "Varşova",
    "prague": "Prag",
    "athens": "Atina",
    "munich": "Münih",
    "cologne": "Köln",
    "geneva": "Cenevre",
    "zurich": "Zürih",
    "seoul": "Seul",
    "tokyo": "Tokyo",
    "london": "Londra",
    "bucharest": "Bükreş",
    "sofia": "Sofya",
    "budapest": "Budapeşte",
    "copenhagen": "Kopenhag",
    "stockholm": "Stokholm",
    "amsterdam": "Amsterdam",
    "barcelona": "Barselona",
    "madrid": "Madrid",
    "berlin": "Berlin",
    "paris": "Paris",
}

TOPIC_KEYWORDS_TR: list[tuple[str, str]] = [
    ("environment", "çevre ve sürdürülebilirlik"),
    ("climate", "iklim eylemi ve doğa koruma"),
    ("sustainability", "sürdürülebilirlik"),
    ("digital", "dijital beceriler ve medya"),
    ("media", "medya okuryazarlığı ve iletişim"),
    ("culture", "kültür-sanat ve topluluk etkinlikleri"),
    ("art", "sanat ve yaratıcı atölyeler"),
    ("youth", "gençlik çalışmaları ve sosyal kapsayıcılık"),
    ("inclusion", "sosyal kapsayıcılık ve eşitlik"),
    ("sport", "spor ve sağlıklı yaşam"),
    ("education", "yaygın eğitim ve atölye kolaylaştırıcılığı"),
    ("entrepreneurship", "girişimcilik ve kariyer becerileri"),
    ("ai", "yapay zeka ve teknoloji"),
    ("robotics", "robotik ve mühendislik"),
    ("research", "akademik araştırma ve laboratuvar çalışmaları"),
    ("human rights", "insan hakları ve aktif vatandaşlık"),
    ("volunteer", "toplumsal dayanışma ve gönüllülük"),
]


def resolve_country(country_raw: str) -> tuple[str, str, str, bool]:
    """Ham ülke adını (kod, Türkçe ad, bayrak, Schengen) dörtlüsüne eşler."""
    cleaned = (country_raw or "").strip().lower()
    if cleaned in COUNTRY_MAP:
        return COUNTRY_MAP[cleaned]

    for key, info in COUNTRY_MAP.items():
        if len(key) >= 4 and key in cleaned:
            return info

    return ("EU", "Avrupa (Çeşitli Ülkeler)", "🇪🇺", True)


def localize_city(city_raw: str) -> str:
    """Bilinen şehir adlarını Türkçeleştirir, boşsa 'Çeşitli Şehirler' döner."""
    cleaned = (city_raw or "").strip()
    if not cleaned:
        return "Çeşitli Şehirler"
    return CITY_TR_MAP.get(cleaned.lower(), cleaned)


def detect_program_type(raw: RawOpportunity) -> str:
    """Program türünü 5 standart Türkçe kategoriden birine eşler."""
    combined = f"{raw.program_type_hint} {raw.title} {raw.description}".lower()
    if any(k in combined for k in ("esc", "solidarity corps", "gönüllülük", "volunteering")):
        return "ESC Gönüllülük"
    if any(k in combined for k in ("youth exchange", "gençlik değişimi", "training course", "eğitim kursu")):
        return "Gençlik Değişimi"
    if any(k in combined for k in ("summer school", "yaz okulu", "winter school", "kamp")):
        return "Yaz Okulu"
    if any(k in combined for k in ("internship", "traineeship", "staj")):
        return "Staj"
    if any(k in combined for k in ("scholarship", "fellowship", "burs", "master", "phd", "erasmus mundus")):
        return "Burs"
    return "Gençlik Değişimi"


def detect_education_levels(raw: RawOpportunity, age_min: int, age_max: int, program_type: str) -> list[str]:
    """Uygun eğitim seviyelerini (Lise, Üniversite, Yeni Mezun) çıkarır."""
    if raw.education_levels:
        return raw.education_levels

    combined = f"{raw.title} {raw.description}".lower()
    levels: list[str] = []

    if age_min <= 17 or any(k in combined for k in ("high school", "lise", "16-", "15-", "14-")):
        levels.append("Lise")
    if any(k in combined for k in ("undergraduate", "university", "üniversite", "student", "bachelor")) or age_min <= 22:
        levels.append("Üniversite")
    if any(k in combined for k in ("graduate", "yeni mezun", "master", "young professional")) or age_max >= 24:
        levels.append("Yeni Mezun")

    if program_type == "ESC Gönüllülük" and not levels:
        return ["Üniversite", "Yeni Mezun"]
    return levels or ["Üniversite", "Yeni Mezun"]


def localize_funding_badges(raw: RawOpportunity, program_type: str) -> list[str]:
    """Karşılanan kalemleri standart Türkçe rozetlere çevirir."""
    combined = " ".join(raw.funding_items).lower() + " " + raw.description.lower()
    badges: list[str] = []

    rules = [
        ("Konaklama", ("accommodation", "housing", "lodging", "konaklama", "dorm", "yurt")),
        ("Ulaşım", ("travel", "flight", "ulaşım", "uçak", "bilet")),
        ("Yemek", ("food", "meal", "board", "yemek")),
        ("Cep Harçlığı", ("pocket money", "allowance", "stipend", "harçl", "maaş", "bursu")),
    ]
    for label, keywords in rules:
        if any(k in combined for k in keywords):
            badges.append(label)

    if badges:
        return badges
    if program_type == "ESC Gönüllülük":
        return ["Konaklama", "Ulaşım", "Yemek", "Cep Harçlığı"]
    if program_type == "Gençlik Değişimi":
        return ["Konaklama", "Ulaşım", "Yemek"]
    return ["Konaklama", "Ulaşım"]


def detect_funding_status(raw: RawOpportunity, badges: list[str]) -> str:
    """Fon durumunu 'Tam Fonlu / Ücretsiz' veya 'Kısmi Destekli' olarak belirler."""
    if raw.funding_status in ("Tam Fonlu / Ücretsiz", "Kısmi Destekli"):
        return raw.funding_status

    combined = f"{raw.funding_status} {raw.title} {raw.description}".lower()
    if any(k in combined for k in ("partial", "kısmi", "co-funded", "participation fee", "katılım ücreti")):
        return "Kısmi Destekli"
    if len(badges) >= 3 or any(k in combined for k in ("fully funded", "tam fonlu", "100%", "ücretsiz", "esc", "erasmus+")):
        return "Tam Fonlu / Ücretsiz"
    return "Kısmi Destekli"


def localize_duration(duration_raw: str, program_type: str) -> str:
    """İngilizce süre metinlerini doğal Türkçeye çevirir."""
    cleaned = (duration_raw or "").strip()
    if not cleaned:
        defaults = {
            "ESC Gönüllülük": "2–12 Ay",
            "Gençlik Değişimi": "7–10 Gün",
            "Yaz Okulu": "2–4 Hafta",
            "Staj": "3–6 Ay",
            "Burs": "1–2 Yıl",
        }
        return defaults.get(program_type, "Belirtilmemiş")

    tr = cleaned
    replacements = [
        (r"\bmonths?\b", "Ay"),
        (r"\bweeks?\b", "Hafta"),
        (r"\bdays?\b", "Gün"),
        (r"\byears?\b", "Yıl"),
        (r"\bto\b", "–"),
    ]
    for pattern, repl in replacements:
        tr = re.sub(pattern, repl, tr, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", tr).strip()


def detect_topic_tr(text: str) -> str:
    """İngilizce veya Türkçe açıklamadan ana tema başlığını çıkarır."""
    lowered = (text or "").lower()
    for key, tr_topic in TOPIC_KEYWORDS_TR:
        if key in lowered:
            return tr_topic
    return "uluslararası gençlik ve gelişim çalışmaları"


def localize_title(raw: RawOpportunity, country_tr: str, city_tr: str, program_type: str) -> str:
    """Başlık zaten Türkçeyse korur; İngilizceyse temiz, doğal Türkçe başlık üretir."""
    if raw.already_localized:
        return raw.title.strip()

    topic_tr = detect_topic_tr(f"{raw.title} {raw.description}")
    place = city_tr if city_tr != "Çeşitli Şehirler" else country_tr
    templates = {
        "ESC Gönüllülük": f"{place} ({country_tr}) — {topic_tr.capitalize()} ESC Gönüllülük Programı",
        "Gençlik Değişimi": f"{place} ({country_tr}) — {topic_tr.capitalize()} Erasmus+ Gençlik Değişimi",
        "Yaz Okulu": f"{country_tr} — {topic_tr.capitalize()} Uluslararası Yaz Okulu",
        "Staj": f"{place} ({country_tr}) — {topic_tr.capitalize()} Fonlu Staj Fırsatı",
        "Burs": f"{country_tr} — {topic_tr.capitalize()} Uluslararası Burs Programı",
    }
    return templates.get(program_type, f"{country_tr} — {program_type} ({topic_tr.capitalize()})")


def localize_language_requirement(raw: RawOpportunity, program_type: str) -> str:
    """Dil şartını Türkiye öğrencisinin anlayacağı netlikte yazar."""
    if raw.language_requirement and raw.already_localized:
        return raw.language_requirement

    combined = f"{raw.language_requirement} {raw.description}".lower()
    if any(k in combined for k in ("ielts", "toefl", "c1", "advanced english")):
        return "İleri İngilizce (B2–C1) — IELTS/TOEFL veya üniversite dil belgesi istenebilir"
    if any(k in combined for k in ("b2", "upper-intermediate", "fluent")):
        return "İyi Düzey İngilizce (B2) — mülakat veya beyan ile değerlendirilir"
    if program_type in ("ESC Gönüllülük", "Gençlik Değişimi"):
        return "Temel–Orta İngilizce (A2–B1) yeterli; resmi IELTS/TOEFL belgesi aranmaz"
    return "Orta Düzey İngilizce (B1–B2) iletişim becerisi beklenir"


def resolve_visa_category(
    raw: RawOpportunity,
    is_schengen: bool,
    program_type: str,
) -> tuple[str, bool, bool]:
    """Vize kategorisi, Yeşil Pasaport uyumu ve vize masrafı desteğini belirler."""
    if raw.visa_support in ("Vize Desteği Var", "Yeşil Pasaport Avantajlı", "Belirtilmemiş"):
        gp = raw.green_passport_friendly if raw.green_passport_friendly is not None else is_schengen
        vc = raw.visa_cost_covered if raw.visa_cost_covered is not None else (raw.visa_support == "Vize Desteği Var")
        return raw.visa_support, gp, vc

    combined = f"{raw.visa_support} {raw.description}".lower()
    visa_covered = raw.visa_cost_covered
    if visa_covered is None:
        visa_covered = program_type == "ESC Gönüllülük" or any(
            k in combined for k in ("visa cost", "visa reimbursed", "vize masraf", "vize desteği", "visa support")
        )
    green_friendly = raw.green_passport_friendly if raw.green_passport_friendly is not None else is_schengen

    if visa_covered:
        return "Vize Desteği Var", green_friendly, True
    if green_friendly:
        return "Yeşil Pasaport Avantajlı", True, False
    return "Belirtilmemiş", False, False


def build_summary_tr(
    raw: RawOpportunity,
    country_tr: str,
    city_tr: str,
    program_type: str,
    funding_status: str,
    duration_tr: str,
) -> str:
    """Kart ön yüzü için kısa, akıcı Türkçe özet üretir."""
    if raw.already_localized and raw.description.strip():
        return raw.description.strip()

    topic = detect_topic_tr(f"{raw.title} {raw.description}")
    place = f"{city_tr}, {country_tr}" if city_tr != "Çeşitli Şehirler" else country_tr
    funding_phrase = "tamamen ücretsiz ve fonlu" if funding_status == "Tam Fonlu / Ücretsiz" else "kısmi hibe destekli"
    return (
        f"{place} konumunda {topic} odağında düzenlenen, {duration_tr.lower()} süreli "
        f"{funding_phrase} {program_type.lower()} fırsatı."
    )


def build_details_tr(
    raw: RawOpportunity,
    *,
    country_tr: str,
    city_tr: str,
    program_type: str,
    age_label: str,
    education_levels: list[str],
    language_req: str,
    turkey_eligible: bool,
    funding_badges: list[str],
    travel_grant_eur: int | None,
    pocket_money_eur: int | None,
    pocket_money_period: str,
    fx: FxRates,
    green_passport_friendly: bool,
    visa_cost_covered: bool,
    sending_org_required: bool,
    sending_org_note: str,
) -> OpportunityDetailsTR:
    """Detay çekmecesi için 4 standart Türkçe bölümü sentezler."""
    if raw.details_override and all(
        k in raw.details_override
        for k in ("who_can_apply", "whats_free", "visa_and_turkey_terms", "how_to_apply")
    ):
        return OpportunityDetailsTR(**raw.details_override)

    edu_text = ", ".join(education_levels)
    tr_text = (
        "Türkiye'de ikamet eden veya Türkiye vatandaşı gençler doğrudan başvurabilir."
        if turkey_eligible
        else "Bu çağrı yalnızca AB üye ülke vatandaşlarına/ikamet edenlerine açıktır (Türkiye kapsam dışıdır)."
    )
    who_can_apply = (
        f"{age_label} aralığındaki {edu_text} düzeyindeki adaylar başvurabilir. "
        f"Dil şartı: {language_req}. {tr_text}"
    )

    free_parts = [f"Karşılanan kalemler: {', '.join(funding_badges)}."]
    travel_try = eur_to_try_approx(travel_grant_eur, fx)
    if travel_grant_eur and travel_try:
        free_parts.append(
            f"Türkiye gidiş-dönüş ulaşım desteği üst limiti yaklaşık {travel_grant_eur} EUR (~{travel_try:,} TL).".replace(",", ".")
        )
    pocket_try = eur_to_try_approx(pocket_money_eur, fx)
    if pocket_money_eur and pocket_try:
        free_parts.append(
            f"Cep harçlığı: {pocket_money_period} {pocket_money_eur} EUR (~{pocket_try:,} TL).".replace(",", ".")
        )
    whats_free = " ".join(free_parts)

    visa_parts = []
    if visa_cost_covered:
        visa_parts.append("Vize başvuru masrafları ve oturum izni giderleri proje bütçesinden karşılanır veya iade edilir.")
    else:
        visa_parts.append("Vize masrafı iadesi çağrı rehberinde ayrıca teyit edilmelidir; davet mektubu ev sahibi kurumca sağlanır.")
    if green_passport_friendly:
        visa_parts.append("Yeşil (Hususi) Pasaport sahipleri 90 güne kadar kısa dönem programlarda Schengen vizesinden muaf olarak katılabilir.")
    else:
        visa_parts.append("Bordo ve Yeşil Pasaport sahipleri için ilgili ülke konsolosluğunun güncel vize şartları kontrol edilmelidir.")
    visa_parts.append(f"Gönderici kuruluş durumu: {sending_org_note}")
    visa_and_turkey_terms = " ".join(visa_parts)

    apply_steps = [
        f"1) '{raw.source_name}' resmi sayfasındaki başvuru formunu ücretsiz olarak incele.",
        "2) Europass formatında güncel CV ve programa özel kısa bir İngilizce motivasyon mektubu hazırla.",
    ]
    if sending_org_required:
        apply_steps.append(
            "3) Türkiye'den ücretsiz destek veren akredite bir Gönderici Kuruluş (ESC/Erasmus+ derneği) seçip bilgilerini forma ekle."
        )
    apply_steps.append(
        "Resmi AB ve kamu destekli programlarda hiçbir aracı kuruma danışmanlık ücreti ödemen gerekmez."
    )
    how_to_apply = " ".join(apply_steps)

    return OpportunityDetailsTR(
        who_can_apply=who_can_apply,
        whats_free=whats_free,
        visa_and_turkey_terms=visa_and_turkey_terms,
        how_to_apply=how_to_apply,
    )


def maybe_enrich_with_free_llm(
    text_tr: str,
    enricher: Callable[[str], str] | None = None,
) -> str:
    """İsteğe bağlı ücretsiz LLM kancası; FREE_LLM_API_KEY tanımlı değilse 0 maliyetle dokunmaz."""
    if enricher is None or not os.getenv("FREE_LLM_API_KEY"):
        return text_tr
    try:
        enriched = enricher(text_tr).strip()
        return enriched or text_tr
    except Exception:  # noqa: BLE001
        return text_tr
