export type ProgramType =
  | 'ESC Gönüllülük'
  | 'Gençlik Değişimi'
  | 'Burs'
  | 'Staj'
  | 'Yaz Okulu'
  | 'Okul Projesi';

export type EducationLevel = 'Lise' | 'Üniversite' | 'Yeni Mezun' | 'Öğretmen / Eğitimci';

export type FundingStatus =
  | 'Tam Fonlu / Ücretsiz'
  | 'Kısmi Destekli'
  | 'Ücretsiz Resmi Staj'
  | 'Ücretli Program';

export type OpportunityCategory = 'Genel' | 'Sağlık' | 'Mühendislik' | 'Öğretmen & Okul';

export type LocationScope = 'Yurt Dışı' | 'Yurt İçi';

export type HealthBranch =
  | 'Tıp'
  | 'Hemşirelik / Ebelik'
  | 'Eczacılık'
  | 'Biyomedikal / Ar-Ge'
  | 'Halk Sağlığı'
  | 'Diş / FTR';

export type EngineeringBranch =
  | 'Bilgisayar / Yazılım'
  | 'Elektrik-Elektronik'
  | 'Endüstri / Üretim'
  | 'Makine / Mekatronik'
  | 'Veri / Yapay Zeka'
  | 'Havacılık / Enerji';

export type TeacherTrack =
  | 'Erasmus+ KA1/KA2'
  | 'eTwinning & Ortaklık'
  | 'Yurt Dışı Kurs / Burs'
  | 'TÜBİTAK & Yurt İçi';

export type VisaCategory =
  | 'Vize Desteği Var'
  | 'Yeşil Pasaport Avantajlı'
  | 'Yurt İçi (Vize Gerekmez)'
  | 'Belirtilmemiş';

export type DeadlineFilter = 'Tümü' | 'Son 7 Gün' | 'Bu Ay';

export type DurationFilter =
  | 'Tümü'
  | '7 Günden Kısa'
  | '25 Günden Kısa'
  | '1 Aydan Uzun'
  | '3 Aydan Uzun';

export interface OpportunityDetailsTR {
  who_can_apply: string;
  whats_free: string;
  visa_and_turkey_terms: string;
  how_to_apply: string;
}

export interface Opportunity {
  id: string;
  title_tr: string;
  source_name: string;
  source_url: string;
  program_type: ProgramType;
  education_levels: EducationLevel[];
  funding_status: FundingStatus;
  funding_badges: string[];
  country_code: string;
  country_tr: string;
  country_flag: string;
  city: string;
  deadline: string;
  start_date: string;
  duration_tr: string;
  age_min: number;
  age_max: number;
  age_label: string;
  turkey_eligible: boolean;
  eligibility_scope: string;
  visa_category: VisaCategory;
  green_passport_friendly: boolean;
  visa_cost_covered: boolean;
  language_requirement: string;
  sending_org_required: boolean;
  sending_org_note: string;
  travel_grant_eur: number | null;
  travel_grant_try_approx: number | null;
  pocket_money_eur: number | null;
  pocket_money_period: string;
  pocket_money_try_approx: number | null;
  summary_tr: string;
  details_tr: OpportunityDetailsTR;
  image_url?: string;
  tags: string[];
  verified: boolean;
  scraped_at: string;
  category?: OpportunityCategory;
  location_scope?: LocationScope;
  health_branches?: HealthBranch[];
  engineering_branches?: EngineeringBranch[];
  teacher_tracks?: TeacherTrack[];
  fee_note?: string;
  duration_min_days?: number | null;
  duration_max_days?: number | null;
  duration_estimated?: boolean;
}

export interface FxRates {
  base: string;
  try_per_eur: number;
  try_per_usd: number;
  source: string;
  fetched_at: string;
}

export interface SourceStatus {
  source: string;
  status: string;
  fetched_count: number;
  error: string | null;
}

export interface OpportunitiesPayload {
  meta: {
    last_updated_utc: string;
    last_updated_tsi: string;
    total_active: number;
    turkey_eligible_count: number;
    eu_only_count: number;
    fx_rates: FxRates;
    sources_status: SourceStatus[];
  };
  opportunities: Opportunity[];
}

export interface FilterState {
  search: string;
  category: OpportunityCategory | 'Tümü';
  locationScope: LocationScope | 'Tümü';
  healthBranch: HealthBranch | 'Tümü';
  engineeringBranch: EngineeringBranch | 'Tümü';
  teacherTrack: TeacherTrack | 'Tümü';
  educationLevel: EducationLevel | 'Tümü';
  programType: ProgramType | 'Tümü';
  fundingStatus: FundingStatus | 'Tümü';
  visaCategory: VisaCategory | 'Tümü';
  country: string;
  deadlineRange: DeadlineFilter;
  durationRange: DurationFilter;
  startDateAfter: string;
  startDateBefore: string;
  age: string;
  turkeyOnly: boolean;
}
