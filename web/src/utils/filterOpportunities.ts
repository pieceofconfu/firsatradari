import type {
  DurationFilter,
  FilterState,
  LocationScope,
  Opportunity,
  OpportunityCategory,
} from '../types/opportunity';
import { getDaysRemaining, isOpportunityExpired } from './dateUtils';

export const DEFAULT_FILTERS: FilterState = {
  search: '',
  category: 'Tümü',
  locationScope: 'Tümü',
  healthBranch: 'Tümü',
  engineeringBranch: 'Tümü',
  teacherTrack: 'Tümü',
  educationLevel: 'Tümü',
  programType: 'Tümü',
  fundingStatus: 'Tümü',
  visaCategory: 'Tümü',
  country: 'Tümü',
  deadlineRange: 'Tümü',
  durationRange: 'Tümü',
  startDateAfter: '',
  startDateBefore: '',
  age: '',
  turkeyOnly: true,
};

export function getOpportunityCategory(opp: Opportunity): OpportunityCategory {
  if (opp.category === 'Sağlık') return 'Sağlık';
  if (opp.category === 'Mühendislik') return 'Mühendislik';
  if (opp.category === 'Öğretmen & Okul') return 'Öğretmen & Okul';
  return 'Genel';
}

export function getLocationScope(opp: Opportunity): LocationScope {
  if (opp.location_scope === 'Yurt İçi' || opp.location_scope === 'Yurt Dışı') {
    return opp.location_scope;
  }
  return opp.country_code === 'TR' ? 'Yurt İçi' : 'Yurt Dışı';
}

/** Türkçe karakter uyumlu (İ/i, I/ı) küçük harf normalizasyonu. */
export function normalizeTurkishText(value: string): string {
  return value.toLocaleLowerCase('tr-TR').trim();
}

function matchesSearch(opp: Opportunity, query: string): boolean {
  if (!query) return true;
  const haystack = normalizeTurkishText(
    [
      opp.title_tr,
      opp.country_tr,
      opp.city,
      opp.program_type,
      opp.summary_tr,
      opp.source_name,
      opp.language_requirement,
      ...(opp.health_branches ?? []),
      ...(opp.engineering_branches ?? []),
      ...(opp.teacher_tracks ?? []),
      ...opp.tags,
      ...opp.funding_badges,
    ].join(' ')
  );
  return haystack.includes(query);
}

/** Süresi dolmuş ilanları listeden ayıklar. */
export function filterActiveOpportunities(
  opportunities: Opportunity[],
  referenceDate: Date = new Date()
): Opportunity[] {
  return opportunities.filter((opp) => !isOpportunityExpired(opp.deadline, referenceDate));
}

function matchesDeadlineRange(
  deadlineIso: string,
  range: FilterState['deadlineRange'],
  referenceDate: Date
): boolean {
  const days = getDaysRemaining(deadlineIso, referenceDate);
  if (days !== null && days < 0) return false;
  if (range === 'Tümü') return true;
  if (days === null) return false;
  if (range === 'Son 7 Gün') return days <= 7;
  if (range === 'Bu Ay') return days <= 30;
  return true;
}

const DURATION_UNIT_FACTORS: Record<string, number> = {
  gün: 1,
  gun: 1,
  'iş günü': 1,
  'is gunu': 1,
  day: 1,
  days: 1,
  hafta: 7,
  week: 7,
  weeks: 7,
  ay: 30,
  month: 30,
  months: 30,
  yıl: 365,
  yil: 365,
  year: 365,
  years: 365,
};

const DURATION_TEXT_RE =
  /(\d{1,3})\s*(?:(?:-|–|—|to)\s*(\d{1,3}))?\s*(iş\s+günü|is\s+gunu|days?|weeks?|months?|years?|gün|gun|hafta|ay|yıl|yil)/i;

const ISO_DATE_RE = /^\d{4}-\d{2}-\d{2}$/;

/** Süre metnini (ör. "7–10 Gün", "2–4 Hafta", "6 Ay") gün aralığına çevirir. */
export function parseDurationDays(
  durationText: string
): { minDays: number; maxDays: number } | null {
  const cleaned = normalizeTurkishText(durationText || '');
  if (!cleaned) return null;

  const match = DURATION_TEXT_RE.exec(cleaned);
  if (!match) return null;

  const low = Number(match[1]);
  const high = match[2] ? Number(match[2]) : low;
  const unitKey = match[3].replace(/\s+/g, ' ');
  const factor = DURATION_UNIT_FACTORS[unitKey];

  if (!factor || low <= 0 || high < low) return null;
  return { minDays: low * factor, maxDays: high * factor };
}

function resolveDurationBounds(
  opp: Opportunity
): { minDays: number; maxDays: number } | null {
  if (
    typeof opp.duration_min_days === 'number' &&
    typeof opp.duration_max_days === 'number' &&
    opp.duration_min_days > 0 &&
    opp.duration_max_days >= opp.duration_min_days
  ) {
    return { minDays: opp.duration_min_days, maxDays: opp.duration_max_days };
  }
  return parseDurationDays(opp.duration_tr);
}

function matchesDurationRange(opp: Opportunity, range: DurationFilter): boolean {
  if (range === 'Tümü') return true;
  const bounds = resolveDurationBounds(opp);
  if (!bounds) return false;

  if (range === '7 Günden Kısa') return bounds.maxDays <= 7;
  if (range === '25 Günden Kısa') return bounds.maxDays <= 25;
  if (range === '1 Aydan Uzun') return bounds.minDays >= 30;
  if (range === '3 Aydan Uzun') return bounds.minDays >= 90;
  return true;
}

function matchesStartDateRange(
  startDateIso: string,
  afterIso: string,
  beforeIso: string
): boolean {
  const after = afterIso.trim();
  const before = beforeIso.trim();
  if (!after && !before) return true;

  const start = (startDateIso || '').trim().slice(0, 10);
  if (!ISO_DATE_RE.test(start)) return false;

  if (after && ISO_DATE_RE.test(after) && start < after) return false;
  if (before && ISO_DATE_RE.test(before) && start > before) return false;
  return true;
}

function matchesAge(opp: Opportunity, ageInput: string): boolean {
  const trimmed = (ageInput || '').trim();
  if (!trimmed) return true;
  if (!/^\d{1,2}$/.test(trimmed)) return false;

  const parsedAge = Number(trimmed);
  if (parsedAge <= 0) return false;
  return parsedAge >= opp.age_min && parsedAge <= opp.age_max;
}

/** Verilen filtre kombinasyonlarına göre fırsatları süzer ve son tarihe göre sıralar. */
export function filterOpportunities(
  opportunities: Opportunity[],
  filters: FilterState,
  referenceDate: Date = new Date()
): Opportunity[] {
  const normalizedQuery = normalizeTurkishText(filters.search);

  return opportunities
    .filter((opp) => {
      if (filters.turkeyOnly && !opp.turkey_eligible) return false;
      if (filters.category !== 'Tümü' && getOpportunityCategory(opp) !== filters.category) {
        return false;
      }
      if (filters.locationScope !== 'Tümü' && getLocationScope(opp) !== filters.locationScope) {
        return false;
      }
      if (
        filters.healthBranch !== 'Tümü' &&
        !(opp.health_branches ?? []).includes(filters.healthBranch)
      ) {
        return false;
      }
      if (
        filters.engineeringBranch !== 'Tümü' &&
        !(opp.engineering_branches ?? []).includes(filters.engineeringBranch)
      ) {
        return false;
      }
      if (
        filters.teacherTrack !== 'Tümü' &&
        !(opp.teacher_tracks ?? []).includes(filters.teacherTrack)
      ) {
        return false;
      }
      if (
        filters.educationLevel !== 'Tümü' &&
        !opp.education_levels.includes(filters.educationLevel)
      ) {
        return false;
      }
      if (filters.programType !== 'Tümü' && opp.program_type !== filters.programType) {
        return false;
      }
      if (filters.fundingStatus !== 'Tümü' && opp.funding_status !== filters.fundingStatus) {
        return false;
      }
      if (filters.visaCategory !== 'Tümü' && opp.visa_category !== filters.visaCategory) {
        return false;
      }
      if (filters.country !== 'Tümü' && opp.country_tr !== filters.country) {
        return false;
      }
      if (!matchesDeadlineRange(opp.deadline, filters.deadlineRange, referenceDate)) {
        return false;
      }
      if (!matchesDurationRange(opp, filters.durationRange)) {
        return false;
      }
      if (!matchesStartDateRange(opp.start_date, filters.startDateAfter, filters.startDateBefore)) {
        return false;
      }
      if (!matchesAge(opp, filters.age)) {
        return false;
      }
      return matchesSearch(opp, normalizedQuery);
    })
    .sort((a, b) => a.deadline.localeCompare(b.deadline));
}

/** Aktif fırsatlardan alfabetik (Türkçe sıralamalı) benzersiz ülke listesi çıkarır. */
export function extractUniqueCountries(opportunities: Opportunity[]): string[] {
  const set = new Set(opportunities.map((o) => o.country_tr));
  return Array.from(set).sort((a, b) => a.localeCompare(b, 'tr-TR'));
}
