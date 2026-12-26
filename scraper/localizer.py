"""Sıfır maliyetli kural tabanlı Türkçe yerelleştirme ve şablon sentezleyici.

Harici ücretli LLM API'si gerektirmez; ham İngilizce alanları ve başlıkları
program/kurum adını koruyarak doğal, genç dostu Türkçeye dönüştürür.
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
    "luxembourg": ("LU", "Lüksemburg", "🇱🇺", True),
    "lüksemburg": ("LU", "Lüksemburg", "🇱🇺", True),
    "iceland": ("IS", "İzlanda", "🇮🇸", True),
    "izlanda": ("IS", "İzlanda", "🇮🇸", True),
    "malta": ("MT", "Malta", "🇲🇹", True),
    "united kingdom": ("GB", "Birleşik Krallık", "🇬🇧", False),
    "uk": ("GB", "Birleşik Krallık", "🇬🇧", False),
    "england": ("GB", "Birleşik Krallık", "🇬🇧", False),
    "scotland": ("GB", "Birleşik Krallık", "🇬🇧", False),
    "birleşik krallık": ("GB", "Birleşik Krallık", "🇬🇧", False),
    "ingiltere": ("GB", "Birleşik Krallık", "🇬🇧", False),
    "ireland": ("IE", "İrlanda", "🇮🇪", False),
    "irlanda": ("IE", "İrlanda", "🇮🇪", False),
    "south korea": ("KR", "Güney Kore", "🇰🇷", False),
    "korea": ("KR", "Güney Kore", "🇰🇷", False),
    "güney kore": ("KR", "Güney Kore", "🇰🇷", False),
    "japan": ("JP", "Japonya", "🇯🇵", False),
    "japonya": ("JP", "Japonya", "🇯🇵", False),
    "usa": ("US", "ABD", "🇺🇸", False),
    "united states": ("US", "ABD", "🇺🇸", False),
    "america": ("US", "ABD", "🇺🇸", False),
    "abd": ("US", "ABD", "🇺🇸", False),
    "canada": ("CA", "Kanada", "🇨🇦", False),
    "kanada": ("CA", "Kanada", "🇨🇦", False),
    "australia": ("AU", "Avustralya", "🇦🇺", False),
    "avustralya": ("AU", "Avustralya", "🇦🇺", False),
    "new zealand": ("NZ", "Yeni Zelanda", "🇳🇿", False),
    "singapore": ("SG", "Singapur", "🇸🇬", False),
    "singapur": ("SG", "Singapur", "🇸🇬", False),
    "china": ("CN", "Çin", "🇨🇳", False),
    "çin": ("CN", "Çin", "🇨🇳", False),
    "taiwan": ("TW", "Tayvan", "🇹🇼", False),
    "tayvan": ("TW", "Tayvan", "🇹🇼", False),
    "malaysia": ("MY", "Malezya", "🇲🇾", False),
    "malezya": ("MY", "Malezya", "🇲🇾", False),
    "azerbaijan": ("AZ", "Azerbaycan", "🇦🇿", False),
    "azerbaycan": ("AZ", "Azerbaycan", "🇦🇿", False),
    "georgia": ("GE", "Gürcistan", "🇬🇪", False),
    "gürcistan": ("GE", "Gürcistan", "🇬🇪", False),
    "qatar": ("QA", "Katar", "🇶🇦", False),
    "katar": ("QA", "Katar", "🇶🇦", False),
    "saudi arabia": ("SA", "Suudi Arabistan", "🇸🇦", False),
    "suudi arabistan": ("SA", "Suudi Arabistan", "🇸🇦", False),
    "uae": ("AE", "BAE", "🇦🇪", False),
    "dubai": ("AE", "BAE", "🇦🇪", False),
    "thailand": ("TH", "Tayland", "🇹🇭", False),
    "serbia": ("RS", "Sırbistan", "🇷🇸", False),
    "bosnia": ("BA", "Bosna-Hersek", "🇧🇦", False),
    "turkey": ("TR", "Türkiye", "🇹🇷", False),
    "türkiye": ("TR", "Türkiye", "🇹🇷", False),
    "remote": ("GL", "Çevrimiçi / Uluslararası", "🌍", False),
    "online": ("GL", "Çevrimiçi / Uluslararası", "🌍", False),
    "worldwide": ("GL", "Uluslararası (Çoklu Ülke)", "🌍", False),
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
    "lausanne": "Lozan",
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
    "bonn": "Bonn",
    "baku": "Bakü",
    "dublin": "Dublin",
    "oslo": "Oslo",
    "helsinki": "Helsinki",
    "krakow": "Krakow",
    "oxford": "Oxford",
    "cambridge": "Cambridge",
    "toronto": "Toronto",
    "sydney": "Sidney",
    "melbourne": "Melbourne",
    "new york": "New York",
    "washington": "Washington",
    "doha": "Doha",
}

TOPIC_KEYWORDS_TR: list[tuple[str, str]] = [
    ("environment", "çevre ve sürdürülebilirlik"),
    ("climate", "iklim eylemi ve doğa koruma"),
    ("ocean", "iklim ve okyanus koruma"),
    ("sustainability", "sürdürülebilirlik"),
    ("digital", "dijital beceriler ve medya"),
    ("media", "medya okuryazarlığı ve iletişim"),
    ("culture", "kültür-sanat ve topluluk etkinlikleri"),
    ("art", "sanat ve yaratıcı atölyeler"),
    ("peace", "barış eğitimi ve arabuluculuk"),
    ("migration", "göç, kapsayıcılık ve topluluk"),
    ("youth", "gençlik çalışmaları ve sosyal kapsayıcılık"),
    ("inclusion", "sosyal kapsayıcılık ve eşitlik"),
    ("sport", "spor ve sağlıklı yaşam"),
    ("education", "eğitim ve akademik gelişim"),
    ("entrepreneurship", "girişimcilik ve kariyer becerileri"),
    ("leadership", "liderlik ve küresel gençlik"),
    ("ai", "yapay zeka ve teknoloji"),
    ("robotics", "robotik ve mühendislik"),
    ("research", "akademik araştırma ve laboratuvar çalışmaları"),
    ("human rights", "insan hakları ve aktif vatandaşlık"),
    ("health", "sağlık bilimleri ve kamu sağlığı"),
    ("policy", "kamu politikası ve uluslararası ilişkiler"),
    ("volunteer", "toplumsal dayanışma ve gönüllülük"),
]

# İngilizce başlıkları kurum/program adını koruyarak doğal Türkçeye çeviren kurallar
TITLE_PHRASE_MAP: list[tuple[str, str]] = [
    (r"\bfully[\s-]?funded\b", "Tam Fonlu"),
    (r"\bpartially[\s-]?funded\b", "Kısmi Destekli"),
    (r"\bpaid\b", "Ücretli"),
    (r"\bfree\b", "Ücretsiz"),
    (r"\bsummer\s+school\b", "Yaz Okulu"),
    (r"\bwinter\s+school\b", "Kış Okulu"),
    (r"\byouth\s+exchange\b", "Gençlik Değişimi"),
    (r"\btraining\s+course\b", "Eğitim Kursu"),
    (r"\btraining\s+for\s+trainers\b", "Eğitmen Eğitimi"),
    (r"\bvolunteer(?:ing)?\s+fellowship\b", "Gönüllülük Programı"),
    (r"\bvolunteering\b", "Gönüllülük"),
    (r"\bvolunteer\b", "Gönüllülük"),
    (r"\bscholarships?\b", "Bursu"),
    (r"\binternships?\b", "Stajı"),
    (r"\btraineeships?\b", "Stajı"),
    (r"\bfellowships?\b", "Araştırma / Burs Programı"),
    (r"\bexchange\s+program(?:me)?\b", "Değişim Programı"),
    (r"\bmaster(?:'s)?\s+degree\b", "Yüksek Lisans"),
    (r"\bundergraduate\b", "Lisans"),
    (r"\bpostgraduate\b", "Lisansüstü"),
    (r"\bgraduate\b", "Lisansüstü"),
    (r"\bdoctoral|phd\b", "Doktora"),
    (r"\bresearch\b", "Araştırma"),
    (r"\binternational\b", "Uluslararası"),
    (r"\bglobal\b", "Küresel"),
    (r"\beuropean\b", "Avrupa"),
    (r"\bgovernment\b", "Hükümet"),
    (r"\buniversity\b", "Üniversitesi"),
    (r"\byouth\s+workers?\b", "Gençlik Çalışanları"),
    (r"\byouth\s+camp\b", "Gençlik Kampı"),
    (r"\bcamp\b", "Kampı"),
    (r"\bsummit\b", "Zirvesi"),
    (r"\bconference\b", "Konferansı"),
    (r"\bprogram(?:me)?\b", "Programı"),
    (r"\bremote\b", "Uzaktan"),
    (r"\bworldwide\b", "Dünya Çapında"),
    (r"\bfor\s+international\s+students\b", "(Uluslararası Öğrenciler)"),
    (r"\bapply\s+now\b", ""),
    (r"\bapplications?\s+(?:are\s+)?open\b", ""),
    (r"\bapply\s+for\b", ""),
    (r"\bin\s+germany\b", "— Almanya"),
    (r"\bin\s+usa\b", "— ABD"),
    (r"\bin\s+the\s+usa\b", "— ABD"),
    (r"\bin\s+united\s+states\b", "— ABD"),
    (r"\bin\s+uk\b", "— Birleşik Krallık"),
    (r"\bin\s+the\s+uk\b", "— Birleşik Krallık"),
    (r"\bin\s+united\s+kingdom\b", "— Birleşik Krallık"),
    (r"\bin\s+italy\b", "— İtalya"),
    (r"\bin\s+france\b", "— Fransa"),
    (r"\bin\s+spain\b", "— İspanya"),
    (r"\bin\s+japan\b", "— Japonya"),
    (r"\bin\s+south\s+korea\b", "— Güney Kore"),
    (r"\bin\s+korea\b", "— Güney Kore"),
    (r"\bin\s+canada\b", "— Kanada"),
    (r"\bin\s+australia\b", "— Avustralya"),
    (r"\bin\s+switzerland\b", "— İsviçre"),
    (r"\bin\s+sweden\b", "— İsveç"),
    (r"\bin\s+netherlands\b", "— Hollanda"),
    (r"\bin\s+belgium\b", "— Belçika"),
    (r"\bin\s+austria\b", "— Avusturya"),
    (r"\bin\s+poland\b", "— Polonya"),
    (r"\bin\s+portugal\b", "— Portekiz"),
    (r"\bin\s+hungary\b", "— Macaristan"),
    (r"\bin\s+malaysia\b", "— Malezya"),
    (r"\bin\s+azerbaijan\b", "— Azerbaycan"),
    (r"\bin\s+china\b", "— Çin"),
    (r"\bin\s+singapore\b", "— Singapur"),
    (r"\bin\s+qatar\b", "— Katar"),
    (r"\bin\s+denmark\b", "— Danimarka"),
    (r"\bin\s+finland\b", "— Finlandiya"),
    (r"\bin\s+norway\b", "— Norveç"),
    (r"\bin\s+greece\b", "— Yunanistan"),
    (r"\bin\s+europe\b", "— Avrupa"),
]


def resolve_country(country_raw: str) -> tuple[str, str, str, bool]:
    """Ham ülke adını (kod, Türkçe ad, bayrak, Schengen) dörtlüsüne eşler."""
    cleaned = (country_raw or "").strip().lower()
    if cleaned in COUNTRY_MAP:
        return COUNTRY_MAP[cleaned]

    for key, info in COUNTRY_MAP.items():
        if len(key) >= 4 and re.search(rf"\b{re.escape(key)}\b", cleaned):
            return info

    return ("EU", "Avrupa (Çeşitli Ülkeler)", "🇪🇺", True)


def detect_country_from_text(text: str) -> str:
    """Başlık veya içerikten geçen ilk ülke adını çıkarır."""
    lowered = (text or "").lower()
    for key in COUNTRY_MAP:
        if len(key) < 4 or key in ("europe", "avrupa", "worldwide", "remote", "online", "turkey", "türkiye"):
            continue
        if re.search(rf"\b{re.escape(key)}\b", lowered):
            return key
    if re.search(r"\b(usa|u\.s\.a\.|u\.s\.)\b", lowered):
        return "usa"
    if re.search(r"\b(uk|u\.k\.)\b", lowered):
        return "uk"
    if re.search(r"\b(remote|online)\b", lowered):
        return "remote"
    return "europe"


def detect_city_from_text(text: str) -> str:
    """Metin içinde bilinen bir şehir adı geçiyorsa Türkçesini döner."""
    lowered = (text or "").lower()
    for en_city, tr_city in CITY_TR_MAP.items():
        if re.search(rf"\b{re.escape(en_city)}\b", lowered):
            return tr_city
    return ""


def localize_city(city_raw: str) -> str:
    """Bilinen şehir adlarını Türkçeleştirir, boşsa 'Çeşitli Şehirler' döner."""
    cleaned = (city_raw or "").strip()
    if not cleaned:
        return "Çeşitli Şehirler"
    return CITY_TR_MAP.get(cleaned.lower(), cleaned)


def detect_program_type(raw: RawOpportunity) -> str:
    """Program türünü 6 standart Türkçe kategoriden birine eşler."""
    if raw.program_type_hint == "Okul Projesi":
        return "Okul Projesi"
    combined = f"{raw.program_type_hint} {raw.title} {raw.description}".lower()
    if any(
        k in combined
        for k in (
            "okul projesi",
            "ka122-sch",
            "ka121-sch",
            "ka210-sch",
            "ka220-sch",
            "ka122-vet",
            "etwinning",
            "bilim fuarı",
            "tübitak 4006",
            "tübitak 4004",
            "tübitak 4005",
            "tübitak 2204",
            "job shadowing",
        )
    ):
        return "Okul Projesi"
    if re.search(r"\besc\b", combined) or any(
        k in combined for k in ("solidarity corps", "avrupa dayanışma", "gönüllülük", "volunteering", "volunteer")
    ):
        return "ESC Gönüllülük"
    if any(k in combined for k in ("summer school", "yaz okulu", "winter school", "kış okulu", "youth camp", "kamp")):
        return "Yaz Okulu"
    if any(k in combined for k in ("internship", "traineeship", "staj")):
        return "Staj"
    if any(k in combined for k in ("youth exchange", "gençlik değişimi", "training course", "eğitim kursu", "salto", "summit", "youth workers")):
        return "Gençlik Değişimi"
    if any(k in combined for k in ("scholarship", "fellowship", "burs", "master", "phd", "erasmus mundus", "grant", "ugrad")):
        return "Burs"
    return "Gençlik Değişimi"


def detect_education_levels(raw: RawOpportunity, age_min: int, age_max: int, program_type: str) -> list[str]:
    """Uygun eğitim seviyelerini (Lise, Üniversite, Yeni Mezun, Öğretmen / Eğitimci) çıkarır."""
    if raw.education_levels:
        return raw.education_levels

    combined = f"{raw.title} {raw.description} {' '.join(raw.tags)}".lower()
    levels: list[str] = []

    if program_type == "Okul Projesi" or raw.category == "Öğretmen & Okul" or any(
        k in combined for k in ("öğretmen", "teacher", "educator", "okul yöneticisi", "etwinning", "ka122-sch", "ka210-sch")
    ):
        levels.append("Öğretmen / Eğitimci")
        return levels

    if age_min <= 17 or any(k in combined for k in ("high school", "lise", "16-", "15-", "14-", "secondary school")):
        levels.append("Lise")
    if any(k in combined for k in ("undergraduate", "university", "üniversite", "student", "bachelor", "lisans")) or age_min <= 22:
        levels.append("Üniversite")
    if any(k in combined for k in ("graduate", "yeni mezun", "master", "phd", "fellowship", "young professional", "yüksek lisans")) or age_max >= 24:
        levels.append("Yeni Mezun")

    if program_type == "ESC Gönüllülük" and not levels:
        return ["Üniversite", "Yeni Mezun"]
    return levels or ["Üniversite", "Yeni Mezun"]


def localize_funding_badges(raw: RawOpportunity, program_type: str) -> list[str]:
    """Karşılanan kalemleri standart Türkçe rozetlere çevirir."""
    if raw.already_localized and raw.funding_items:
        return list(dict.fromkeys(raw.funding_items))

    combined = " ".join(raw.funding_items).lower() + " " + raw.description.lower()
    badges: list[str] = []

    rules = [
        ("Konaklama", ("accommodation", "housing", "lodging", "konaklama", "dorm", "yurt", "tuition")),
        ("Ulaşım", ("travel", "flight", "airfare", "ulaşım", "uçak", "bilet")),
        ("Yemek", ("food", "meal", "board", "yemek")),
        ("Cep Harçlığı", ("pocket money", "allowance", "stipend", "harçl", "maaş", "bursu", "grant", "salary", "eur ", "usd ", "$")),
    ]
    for label, keywords in rules:
        if any(k in combined for k in keywords):
            badges.append(label)

    if badges:
        return badges
    if raw.funding_status == "Ücretsiz Resmi Staj":
        return ["Ücretsiz Başvuru", "Resmi Staj"]
    if raw.funding_status == "Ücretli Program":
        return ["Ücretli / Katılım Bedelli"]
    if program_type == "ESC Gönüllülük":
        return ["Konaklama", "Ulaşım", "Yemek", "Cep Harçlığı"]
    if program_type == "Gençlik Değişimi":
        return ["Konaklama", "Ulaşım", "Yemek"]
    return ["Konaklama", "Ulaşım"]


HEALTH_POSITIVE_PATTERNS: tuple[str, ...] = (
    r"\bmedical\b",
    r"\bmedicine\b",
    r"\bclinical\b",
    r"\bnursing\b",
    r"\bnurse\b",
    r"\bpharmacy\b",
    r"\bpharmaceutical\b",
    r"\bpharma\b",
    r"\bdental\b",
    r"\bdentistry\b",
    r"\bhospital\b",
    r"\bbiomedical\b",
    r"\bpublic\s+health\b",
    r"\bglobal\s+health\b",
    r"\bmental\s+health\b",
    r"\bhealthcare\b",
    r"\bhealth\s+sciences?\b",
    r"\bepidemiolog\w*\b",
    r"\bimmunolog\w*\b",
    r"\bdermatolog\w*\b",
    r"\bphysiotherap\w*\b",
    r"\bmidwifery\b",
    r"\bobservership\b",
    r"\bclerkship\b",
    r"\bastrazeneca\b",
    r"\bsanofi\b",
    r"\broche\b",
    r"\bnovartis\b",
    r"\bpfizer\b",
    r"\blonza\b",
    r"\bturk[\s-]?msic\b",
    r"\bifmsa\b",
    r"\btüseb\b",
    r"\btuseb\b",
    r"\bsağlık\b",
    r"\btıp\b",
    r"\bhemşire\w*\b",
    r"\bhastane\w*\b",
    r"\bklinik\b",
    r"\beczac\w*\b",
    r"\bdiş\s+hekim\w*\b",
    r"\bfizyoterapi\w*\b",
    r"\bbiyomedikal\b",
    r"\bdiyetetik\b",
    r"\bebelik\b",
)

HEALTH_FALSE_POSITIVE_PATTERNS: tuple[str, ...] = (
    r"equipment\s+health",
    r"machine\s+health",
    r"system\s+health",
    r"battery\s+health",
    r"soil\s+health",
    r"financial\s+health",
    r"dry\s+etch",
)

HEALTH_BRANCH_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Tıp", ("medical", "medicine", "clinical", "observership", "clerkship", "tıp", "klinik", "hastane", "turkmsic", "ifmsa", "usmle", "dermatolog", "immunolog")),
    ("Hemşirelik / Ebelik", ("nursing", "nurse", "midwifery", "hemşire", "ebelik", "öhder")),
    ("Eczacılık", ("pharmacy", "pharmaceutical", "pharma", "eczac", "astrazeneca", "sanofi", "roche", "novartis", "pfizer", "lonza", "gmp")),
    ("Biyomedikal / Ar-Ge", ("biomedical", "biotech", "diagnostics", "medical imaging", "molecular", "biyomedikal", "biyoteknoloji", "ar-ge", "amgen", "embl", "tüseb", "tuseb", "star")),
    ("Halk Sağlığı", ("public health", "global health", "mental health", "epidemiolog", "who", "halk sağlığı", "sağlık yönetimi", "humanitarian health")),
    ("Diş / FTR", ("dental", "dentistry", "physiotherap", "rehabilitation", "diş hekim", "fizyoterapi", "ftr", "beslenme", "diyetetik")),
)

ENGINEERING_POSITIVE_PATTERNS: tuple[str, ...] = (
    r"\bengineering\b",
    r"\bengineer\b",
    r"\bsoftware\b",
    r"\bcomputer\s+science\b",
    r"\belectrical\b",
    r"\belectronics?\b",
    r"\bembedded\b",
    r"\bfirmware\b",
    r"\bsemiconductor\b",
    r"\bhardware\b",
    r"\bmechanical\b",
    r"\bmechatronics?\b",
    r"\brobotics?\b",
    r"\bindustrial\s+engineering\b",
    r"\bsupply\s+chain\b",
    r"\bmanufacturing\b",
    r"\baerospace\b",
    r"\bavionics\b",
    r"\bdata\s+science\b",
    r"\bmachine\s+learning\b",
    r"\bartificial\s+intelligence\b",
    r"\bcyber\s?security\b",
    r"\bdevops\b",
    r"\bcloud\s+computing\b",
    r"\bcern\b",
    r"\biaeste\b",
    r"\basml\b",
    r"\bbosch\b",
    r"\bsiemens\b",
    r"\bairbus\b",
    r"\bmicron\b",
    r"\bintel\b",
    r"\bnvidia\b",
    r"\bmühendislik\b",
    r"\byazılım\b",
    r"\belektronik\b",
    r"\bendüstri\b",
    r"\bmekatronik\b",
    r"\bgömülü\b",
    r"\byarı\s+iletken\b",
    r"\bhavacılık\b",
)

ENGINEERING_FALSE_POSITIVE_PATTERNS: tuple[str, ...] = (
    r"social\s+engineering",
    r"prompt\s+engineering\s+for\s+youth\s+work",
)

ENGINEERING_BRANCH_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "Bilgisayar / Yazılım",
        (
            "software", "computer science", "developer", "backend", "frontend", "full stack",
            "full-stack", "devops", "cloud", "cybersecurity", "cyber security", "programming",
            "bilgisayar", "yazılım", "kodlama", "google step", "cern", "iaeste", "epfl", "eth",
        ),
    ),
    (
        "Elektrik-Elektronik",
        (
            "electrical", "electronic", "electronics", "embedded", "firmware", "fpga", "vlsi",
            "pcb", "circuit", "semiconductor", "hardware", "rf ", "power systems", "signal processing",
            "elektrik", "elektronik", "gömülü", "yarı iletken", "asml", "bosch", "siemens", "micron",
        ),
    ),
    (
        "Endüstri / Üretim",
        (
            "industrial", "supply chain", "operations", "manufacturing", "production", "logistics",
            "quality", "process", "lean", "optimization", "endüstri", "üretim", "tedarik zinciri",
            "lojistik", "kalite", "süreç", "airbus", "bosch", "siemens",
        ),
    ),
    (
        "Makine / Mekatronik",
        (
            "mechanical", "mechatronics", "robotics", "automotive", "cad", "thermal", "fluid",
            "materials", "automation", "makine", "mekatronik", "robotik", "otomotiv", "otomasyon",
            "dry etch", "cern",
        ),
    ),
    (
        "Veri / Yapay Zeka",
        (
            "data science", "data engineer", "machine learning", "deep learning", "artificial intelligence",
            "ai ", " ai", "nlp", "computer vision", "analytics", "veri", "yapay zeka", "makine öğrenmesi",
            "max planck", "oist",
        ),
    ),
    (
        "Havacılık / Enerji",
        (
            "aerospace", "aviation", "avionics", "space", "satellite", "propulsion", "renewable",
            "energy", "photovoltaic", "nuclear", "havacılık", "uzay", "enerji", "yenilenebilir",
            "airbus", "kaust",
        ),
    ),
)


TEACHER_POSITIVE_PATTERNS: tuple[str, ...] = (
    r"\bteachers?\b",
    r"\beducators?\b",
    r"\bschool\s+education\b",
    r"\bschool\s+staff\b",
    r"\bschool\s+projects?\b",
    r"\bjob\s+shadowing\b",
    r"\betwinning\b",
    r"\besep\b",
    r"\bka121-?sch\b",
    r"\bka122-?sch\b",
    r"\bka210-?sch\b",
    r"\bka220-?sch\b",
    r"\bka122-?vet\b",
    r"\bfulbright\s+tea\b",
    r"\bscientix\b",
    r"\böğretmen\w*\b",
    r"\bokul\s+eğitimi\b",
    r"\bokul\s+proj\w*\b",
    r"\bokul\s+ortak\w*\b",
    r"\bişbaşı\s+gözlem\b",
    r"\bbilim\s+fuar\w*\b",
    r"\btübitak\s+4006\b",
    r"\btübitak\s+4004\b",
    r"\btübitak\s+4005\b",
    r"\btübitak\s+2204\b",
)

TEACHER_FALSE_POSITIVE_PATTERNS: tuple[str, ...] = (
    r"teacher\s+assistant\s+intern",
    r"teaching\s+english\s+volunteer",
)

TEACHER_TRACK_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "Erasmus+ KA1/KA2",
        (
            "ka121", "ka122", "ka210", "ka220", "erasmus+", "erasmus",
            "işbaşı gözlem", "job shadowing", "okul eğitimi", "meslek lise",
            "tca", "temas semineri",
        ),
    ),
    (
        "eTwinning & Ortaklık",
        (
            "etwinning", "esep", "school education platform", "schoolnet",
            "ortaklık", "partner finding", "kalite etiketi", "çevrimiçi okul",
        ),
    ),
    (
        "Yurt Dışı Kurs / Burs",
        (
            "fulbright", "cern", "scientix", "course", "kurs", "seminar",
            "seminer", "fellowship", "burs", "mesleki gelişim", "teacher programme",
        ),
    ),
    (
        "TÜBİTAK & Yurt İçi",
        (
            "tübitak", "tubitak", "4006", "4004", "4005", "2204",
            "teknofest", "bilim fuar", "meb", "yurt içi", "danışman öğretmen",
        ),
    ),
)


def detect_category(raw: RawOpportunity) -> str:
    """Fırsatın 'Sağlık', 'Mühendislik', 'Öğretmen & Okul' veya 'Genel' kategorisini belirler."""
    if raw.category in ("Sağlık", "Mühendislik", "Öğretmen & Okul", "Genel"):
        return raw.category

    combined = f"{raw.title} {raw.description} {' '.join(raw.tags)} {raw.source_name}".lower()
    is_teacher_false_positive = any(re.search(pat, combined) for pat in TEACHER_FALSE_POSITIVE_PATTERNS)
    if not is_teacher_false_positive and any(re.search(pat, combined) for pat in TEACHER_POSITIVE_PATTERNS):
        return "Öğretmen & Okul"

    is_health_false_positive = any(re.search(pat, combined) for pat in HEALTH_FALSE_POSITIVE_PATTERNS)
    if not is_health_false_positive and any(re.search(pat, combined) for pat in HEALTH_POSITIVE_PATTERNS):
        return "Sağlık"

    is_eng_false_positive = any(re.search(pat, combined) for pat in ENGINEERING_FALSE_POSITIVE_PATTERNS)
    if not is_eng_false_positive and any(re.search(pat, combined) for pat in ENGINEERING_POSITIVE_PATTERNS):
        return "Mühendislik"

    return "Genel"


def detect_teacher_tracks(raw: RawOpportunity, category: str) -> list[str]:
    """Öğretmen & Okul kategorisindeki ilan için ilgili proje/program kulvarlarını çıkarır."""
    if category != "Öğretmen & Okul":
        return []
    if raw.teacher_tracks:
        return list(dict.fromkeys(raw.teacher_tracks))

    combined = f"{raw.title} {raw.description} {' '.join(raw.tags)}".lower()
    matched = [
        track
        for track, keywords in TEACHER_TRACK_RULES
        if any(kw in combined for kw in keywords)
    ]
    return matched or ["Erasmus+ KA1/KA2"]


def detect_health_branches(raw: RawOpportunity, category: str) -> list[str]:
    """Sağlık kategorisindeki ilan için ilgili sağlık branşlarını çıkarır."""
    if category != "Sağlık":
        return []
    if raw.health_branches:
        return list(dict.fromkeys(raw.health_branches))

    combined = f"{raw.title} {raw.description} {' '.join(raw.tags)}".lower()
    matched = [
        branch
        for branch, keywords in HEALTH_BRANCH_RULES
        if any(kw in combined for kw in keywords)
    ]
    return matched or ["Tıp", "Halk Sağlığı"]


def detect_engineering_branches(raw: RawOpportunity, category: str) -> list[str]:
    """Mühendislik kategorisindeki ilan için ilgili mühendislik branşlarını çıkarır."""
    if category != "Mühendislik":
        return []
    if raw.engineering_branches:
        return list(dict.fromkeys(raw.engineering_branches))

    combined = f"{raw.title} {raw.description} {' '.join(raw.tags)}".lower()
    matched = [
        branch
        for branch, keywords in ENGINEERING_BRANCH_RULES
        if any(kw in combined for kw in keywords)
    ]
    return matched or ["Bilgisayar / Yazılım", "Elektrik-Elektronik"]


def detect_funding_status(raw: RawOpportunity, badges: list[str]) -> str:
    """Fon durumunu standart 4 kategoriden birine belirler."""
    if raw.funding_status in ("Tam Fonlu / Ücretsiz", "Kısmi Destekli", "Ücretsiz Resmi Staj", "Ücretli Program"):
        return raw.funding_status

    combined = f"{raw.funding_status} {raw.title} {raw.description}".lower()
    if any(k in combined for k in ("ücretli program", "katılım bedelli", "tuition fee", "program fee", "observership fee")):
        return "Ücretli Program"
    if any(k in combined for k in ("partial", "kısmi", "co-funded", "participation fee", "katılım ücreti", "self-funded")):
        return "Kısmi Destekli"
    if len(badges) >= 3 or any(k in combined for k in ("fully funded", "fully-funded", "tam fonlu", "100%", "ücretsiz", "esc", "erasmus+", "stipend", "paid")):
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
            "Okul Projesi": "1–2 Hafta",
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
    """Başlık zaten Türkçeyse korur; İngilizceyse kurum/program adını koruyarak Türkçeleştirir."""
    cleaned_raw = re.sub(r"[\U00010000-\U0010ffff\u2600-\u27bf\ufe0f]+", " ", (raw.title or ""))
    cleaned_raw = re.sub(r"\s+", " ", cleaned_raw).strip()
    if raw.already_localized:
        return cleaned_raw

    # Çok uzun SEO başlıklarını ilk temel cümleye sadeleştir
    short_title = cleaned_raw.split(": Apply")[0].split(" | ")[0].strip()
    translated = short_title
    for pattern, repl in TITLE_PHRASE_MAP:
        translated = re.sub(pattern, repl, translated, flags=re.IGNORECASE)

    translated = re.sub(r"\(\s*\)", "", translated)
    translated = re.sub(r"\s{2,}", " ", translated).strip(" -:|,")

    # Çeviri sonrasında hala ağırlıklı olarak İngilizce kalıp varsa temiz şablonla birleştir
    if not translated or len(translated) < 6:
        topic_tr = detect_topic_tr(f"{raw.title} {raw.description}")
        place = city_tr if city_tr != "Çeşitli Şehirler" else country_tr
        return f"{place} ({country_tr}) — {topic_tr.capitalize()} {program_type}"

    # Ülke veya program türü başlıkta hiç geçmiyorsa anlaşılırlık için ekle
    lowered_tr = translated.lower()
    if country_tr.lower() not in lowered_tr and not country_tr.startswith("Avrupa") and not country_tr.startswith("Çevrimiçi"):
        translated = f"{translated} ({country_tr})"

    if len(translated) > 105:
        translated = translated[:102].rstrip(" ,:-") + "..."
    return translated


def localize_language_requirement(raw: RawOpportunity, program_type: str) -> str:
    """Dil şartını Türkiye öğrencisinin anlayacağı netlikte yazar."""
    if raw.language_requirement and raw.already_localized:
        return raw.language_requirement

    combined = f"{raw.language_requirement} {raw.description}".lower()
    if any(k in combined for k in ("no ielts", "without ielts", "ielts is not required")):
        return "İngilizce (B1–B2) — IELTS/TOEFL zorunluluğu yok (üniversite dil belgesi veya beyan kabul edilir)"
    if any(k in combined for k in ("ielts", "toefl", "c1", "advanced english")):
        return "İleri İngilizce (B2–C1) — IELTS/TOEFL veya üniversite dil belgesi istenebilir"
    if any(k in combined for k in ("b2", "upper-intermediate", "fluent")):
        return "İyi Düzey İngilizce (B2) — mülakat veya beyan ile değerlendirilir"
    if program_type in ("ESC Gönüllülük", "Gençlik Değişimi"):
        return "Temel–Orta İngilizce (A2–B1) yeterli; resmi IELTS/TOEFL belgesi aranmaz"
    return "Orta–İyi İngilizce (B1–B2) iletişim becerisi beklenir"


def resolve_visa_category(
    raw: RawOpportunity,
    is_schengen: bool,
    program_type: str,
    location_scope: str = "Yurt Dışı",
) -> tuple[str, bool, bool]:
    """Vize kategorisi, Yeşil Pasaport uyumu ve vize masrafı desteğini belirler."""
    if location_scope == "Yurt İçi":
        return "Yurt İçi (Vize Gerekmez)", False, False

    if raw.visa_support in ("Vize Desteği Var", "Yeşil Pasaport Avantajlı", "Yurt İçi (Vize Gerekmez)", "Belirtilmemiş"):
        gp = raw.green_passport_friendly if raw.green_passport_friendly is not None else is_schengen
        vc = raw.visa_cost_covered if raw.visa_cost_covered is not None else (raw.visa_support == "Vize Desteği Var")
        return raw.visa_support, gp, vc

    combined = f"{raw.visa_support} {raw.description}".lower()
    visa_covered = raw.visa_cost_covered
    if visa_covered is None:
        visa_covered = program_type == "ESC Gönüllülük" or any(
            k in combined for k in ("visa cost", "visa reimbursed", "visa support", "visa sponsorship", "vize masraf", "vize desteği")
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
    funding_phrase = "tam fonlu / ücretsiz" if funding_status == "Tam Fonlu / Ücretsiz" else "kısmi hibe destekli"
    return (
        f"{place} konumunda {topic} odağında düzenlenen, {duration_tr.lower()} süreli "
        f"{funding_phrase} {program_type.lower()} fırsatı. Başvurular doğrudan resmi kaynak üzerinden yapılır."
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
            f"Cep harçlığı / burs desteği: {pocket_money_period} {pocket_money_eur} EUR (~{pocket_try:,} TL).".replace(",", ".")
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
        f"1) '{raw.source_name}' kaynağındaki resmi çağrı ve başvuru formunu ücretsiz olarak incele.",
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
