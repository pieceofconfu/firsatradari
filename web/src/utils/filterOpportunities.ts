import type {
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
  educationLevel: 'Tümü',
  programType: 'Tümü',
  fundingStatus: 'Tümü',
  visaCategory: 'Tümü',
  country: 'Tümü',
  deadlineRange: 'Tümü',
  turkeyOnly: true,
};

export function getOpportunityCategory(opp: Opportunity): OpportunityCategory {
  return opp.category === 'Sağlık' ? 'Sağlık' : 'Genel';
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
      return matchesSearch(opp, normalizedQuery);
    })
    .sort((a, b) => a.deadline.localeCompare(b.deadline));
}

/** Aktif fırsatlardan alfabetik (Türkçe sıralamalı) benzersiz ülke listesi çıkarır. */
export function extractUniqueCountries(opportunities: Opportunity[]): string[] {
  const set = new Set(opportunities.map((o) => o.country_tr));
  return Array.from(set).sort((a, b) => a.localeCompare(b, 'tr-TR'));
}
