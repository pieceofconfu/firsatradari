"""FırsatRadarı veri modelleri ve sabit tip tanımları."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any


PROGRAM_TYPES = (
    "ESC Gönüllülük",
    "Gençlik Değişimi",
    "Burs",
    "Staj",
    "Yaz Okulu",
    "Okul Projesi",
)

EDUCATION_LEVELS = (
    "Lise",
    "Üniversite",
    "Yeni Mezun",
    "Öğretmen / Eğitimci",
)

FUNDING_STATUSES = (
    "Tam Fonlu / Ücretsiz",
    "Kısmi Destekli",
    "Ücretsiz Resmi Staj",
    "Ücretli Program",
)

CATEGORIES = (
    "Genel",
    "Sağlık",
    "Mühendislik",
    "Öğretmen & Okul",
)

LOCATION_SCOPES = (
    "Yurt Dışı",
    "Yurt İçi",
)

HEALTH_BRANCHES = (
    "Tıp",
    "Hemşirelik / Ebelik",
    "Eczacılık",
    "Biyomedikal / Ar-Ge",
    "Halk Sağlığı",
    "Diş / FTR",
)

ENGINEERING_BRANCHES = (
    "Bilgisayar / Yazılım",
    "Elektrik-Elektronik",
    "Endüstri / Üretim",
    "Makine / Mekatronik",
    "Veri / Yapay Zeka",
    "Havacılık / Enerji",
)

TEACHER_TRACKS = (
    "Erasmus+ KA1/KA2",
    "eTwinning & Ortaklık",
    "Yurt Dışı Kurs / Burs",
    "TÜBİTAK & Yurt İçi",
)

VISA_CATEGORIES = (
    "Vize Desteği Var",
    "Yeşil Pasaport Avantajlı",
    "Yurt İçi (Vize Gerekmez)",
    "Belirtilmemiş",
)


@dataclass
class RawOpportunity:
    """Ham kaynak çıktısı; normalizer ve localizer tarafından işlenir."""

    source_name: str
    source_url: str
    title: str
    description: str
    country: str = ""
    city: str = ""
    deadline: str = ""
    start_date: str = ""
    duration: str = ""
    program_type_hint: str = ""
    education_levels: list[str] = field(default_factory=list)
    funding_status: str = ""
    funding_items: list[str] = field(default_factory=list)
    age_min: int | None = None
    age_max: int | None = None
    eligible_countries: list[str] = field(default_factory=list)
    eu_only: bool = False
    turkey_eligible_override: bool | None = None
    visa_support: str = ""
    green_passport_friendly: bool | None = None
    visa_cost_covered: bool | None = None
    language_requirement: str = ""
    sending_org_required: bool | None = None
    travel_grant_eur: int | None = None
    pocket_money_eur: int | None = None
    pocket_money_period: str = "aylık"
    already_localized: bool = False
    details_override: dict[str, str] | None = None
    image_url: str = ""
    tags: list[str] = field(default_factory=list)
    verified: bool = True
    category: str = ""
    location_scope: str = ""
    health_branches: list[str] = field(default_factory=list)
    engineering_branches: list[str] = field(default_factory=list)
    teacher_tracks: list[str] = field(default_factory=list)
    fee_note: str = ""


@dataclass
class OpportunityDetailsTR:
    """Fırsat detay modalındaki 4 standart Türkçe bölüm."""

    who_can_apply: str
    whats_free: str
    visa_and_turkey_terms: str
    how_to_apply: str


@dataclass
class Opportunity:
    """Web uygulamasının tükettiği normalize ve %100 Türkçe kayıt."""

    id: str
    title_tr: str
    source_name: str
    source_url: str
    program_type: str
    education_levels: list[str]
    funding_status: str
    funding_badges: list[str]
    country_code: str
    country_tr: str
    country_flag: str
    city: str
    deadline: str
    start_date: str
    duration_tr: str
    age_min: int
    age_max: int
    age_label: str
    turkey_eligible: bool
    eligibility_scope: str
    visa_category: str
    green_passport_friendly: bool
    visa_cost_covered: bool
    language_requirement: str
    sending_org_required: bool
    sending_org_note: str
    travel_grant_eur: int | None
    travel_grant_try_approx: int | None
    pocket_money_eur: int | None
    pocket_money_period: str
    pocket_money_try_approx: int | None
    summary_tr: str
    details_tr: OpportunityDetailsTR
    image_url: str
    tags: list[str]
    verified: bool
    scraped_at: str
    category: str = "Genel"
    location_scope: str = "Yurt Dışı"
    health_branches: list[str] = field(default_factory=list)
    engineering_branches: list[str] = field(default_factory=list)
    teacher_tracks: list[str] = field(default_factory=list)
    fee_note: str = ""
    duration_min_days: int | None = None
    duration_max_days: int | None = None
    duration_estimated: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class SourceStatus:
    """Kaynak tarama sonucu ve hata izolasyon kaydı."""

    source: str
    status: str  # "ok" | "skipped" | "error"
    fetched_count: int = 0
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class FxRates:
    """Ücretsiz döviz kuru bilgisi (frankfurter.app veya güvenli yedek)."""

    base: str = "EUR"
    try_per_eur: float = 37.50
    try_per_usd: float = 35.20
    source: str = "varsayılan referans"
    fetched_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
