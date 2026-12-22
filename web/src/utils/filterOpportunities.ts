import type { FilterState, Opportunity } from '../types/opportunity';
import { getDaysRemaining } from './dateUtils';

export const DEFAULT_FILTERS: FilterState = {
  search: '',
  educationLevel: 'Tümü',
  programType: 'Tümü',
  fundingStatus: 'Tümü',
  visaCategory: 'Tümü',
  country: 'Tümü',
  deadlineRange: 'Tümü',
  turkeyOnly: true,
};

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
      ...opp.tags,
      ...opp.funding_badges,
    ].join(' ')
  );
  return haystack.includes(query);
}

function matchesDeadlineRange(
  deadlineIso: string,
  range: FilterState['deadlineRange'],
  referenceDate: Date
): boolean {
  if (range === 'Tümü') return true;
  const days = getDaysRemaining(deadlineIso, referenceDate);
  if (days === null || days < 0) return false;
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
