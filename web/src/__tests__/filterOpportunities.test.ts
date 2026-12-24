import { describe, expect, it } from 'vitest';
import type { Opportunity } from '../types/opportunity';
import {
  DEFAULT_FILTERS,
  extractUniqueCountries,
  filterActiveOpportunities,
  filterOpportunities,
  normalizeTurkishText,
} from '../utils/filterOpportunities';

const sampleList: Opportunity[] = [
  {
    id: 'esc-1',
    title_tr: "Lizbon'da Gençlik ESC Gönüllülüğü",
    source_name: 'EYP',
    source_url: 'https://youth.europa.eu/1',
    program_type: 'ESC Gönüllülük',
    education_levels: ['Üniversite', 'Yeni Mezun'],
    funding_status: 'Tam Fonlu / Ücretsiz',
    funding_badges: ['Konaklama', 'Ulaşım', 'Yemek', 'Cep Harçlığı'],
    country_code: 'PT',
    country_tr: 'Portekiz',
    country_flag: '🇵🇹',
    city: 'Lizbon',
    deadline: '2026-12-27',
    start_date: '2027-02-15',
    duration_tr: '6 Ay',
    age_min: 18,
    age_max: 30,
    age_label: '18-30 yaş',
    turkey_eligible: true,
    eligibility_scope: "Türkiye'ye Açık",
    visa_category: 'Vize Desteği Var',
    green_passport_friendly: true,
    visa_cost_covered: true,
    language_requirement: 'Temel İngilizce',
    sending_org_required: true,
    sending_org_note: 'Evet',
    travel_grant_eur: 530,
    travel_grant_try_approx: 19880,
    pocket_money_eur: 180,
    pocket_money_period: 'aylık',
    pocket_money_try_approx: 6750,
    summary_tr: 'Lizbon kültür merkezi gönüllülüğü',
    details_tr: {
      who_can_apply: '18-30',
      whats_free: 'Hepsi',
      visa_and_turkey_terms: 'Vize desteği var',
      how_to_apply: 'Resmi portal',
    },
    tags: ['Dil Belgesiz'],
    verified: true,
    scraped_at: '2026-12-22T11:00:00Z',
  },
  {
    id: 'ye-2',
    title_tr: "Barselona'da İklim Gençlik Değişimi",
    source_name: 'SALTO-YOUTH',
    source_url: 'https://salto-youth.net/2',
    program_type: 'Gençlik Değişimi',
    education_levels: ['Lise', 'Üniversite'],
    funding_status: 'Tam Fonlu / Ücretsiz',
    funding_badges: ['Konaklama', 'Ulaşım', 'Yemek'],
    country_code: 'ES',
    country_tr: 'İspanya',
    country_flag: '🇪🇸',
    city: 'Barselona',
    deadline: '2027-01-15',
    start_date: '2027-03-10',
    duration_tr: '7 Gün',
    age_min: 16,
    age_max: 22,
    age_label: '16-22 yaş',
    turkey_eligible: true,
    eligibility_scope: "Türkiye'ye Açık",
    visa_category: 'Yeşil Pasaport Avantajlı',
    green_passport_friendly: true,
    visa_cost_covered: false,
    language_requirement: 'A2 İngilizce',
    sending_org_required: true,
    sending_org_note: 'Evet',
    travel_grant_eur: 395,
    travel_grant_try_approx: 14810,
    pocket_money_eur: null,
    pocket_money_period: 'aylık',
    pocket_money_try_approx: null,
    summary_tr: 'Lise öğrencilerine açık iklim değişimi',
    details_tr: {
      who_can_apply: '16-22',
      whats_free: 'Konaklama ve ulaşım',
      visa_and_turkey_terms: 'Yeşil pasaport avantajlı',
      how_to_apply: 'Form',
    },
    tags: ['Lise Uygun'],
    verified: true,
    scraped_at: '2026-12-22T11:00:00Z',
  },
  {
    id: 'eu-3',
    title_tr: 'Sadece AB Vatandaşları Stajı',
    source_name: 'EU',
    source_url: 'https://europa.eu/3',
    program_type: 'Staj',
    education_levels: ['Yeni Mezun'],
    funding_status: 'Kısmi Destekli',
    funding_badges: ['Ulaşım'],
    country_code: 'FR',
    country_tr: 'Fransa',
    country_flag: '🇫🇷',
    city: 'Paris',
    deadline: '2027-03-01',
    start_date: '2027-06-01',
    duration_tr: '4 Ay',
    age_min: 21,
    age_max: 30,
    age_label: '21-30 yaş',
    turkey_eligible: false,
    eligibility_scope: 'Sadece AB',
    visa_category: 'Belirtilmemiş',
    green_passport_friendly: false,
    visa_cost_covered: false,
    language_requirement: 'B2',
    sending_org_required: false,
    sending_org_note: 'Hayır',
    travel_grant_eur: null,
    travel_grant_try_approx: null,
    pocket_money_eur: 1000,
    pocket_money_period: 'aylık',
    pocket_money_try_approx: 37500,
    summary_tr: 'AB içi staj',
    details_tr: {
      who_can_apply: 'AB',
      whats_free: 'Ulaşım',
      visa_and_turkey_terms: 'Türkiye hariç',
      how_to_apply: 'Portal',
    },
    tags: ['Sadece AB'],
    verified: true,
    scraped_at: '2026-12-22T11:00:00Z',
  },
];

describe('filterOpportunities — filtre kombinasyonları ve Türkçe arama', () => {
  const refDate = new Date('2026-12-22T10:00:00Z');

  it('varsayılan filtre yalnızca Türkiye’ye açık ilanları döner', () => {
    const result = filterOpportunities(sampleList, DEFAULT_FILTERS, refDate);
    expect(result.map((o) => o.id)).toEqual(['esc-1', 'ye-2']);
  });

  it('turkeyOnly kapalıyken Sadece AB ilanını da gösterir', () => {
    const result = filterOpportunities(
      sampleList,
      { ...DEFAULT_FILTERS, turkeyOnly: false },
      refDate
    );
    expect(result).toHaveLength(3);
  });

  it('eğitim seviyesi, program türü ve vize filtresini birlikte uygular', () => {
    const result = filterOpportunities(
      sampleList,
      {
        ...DEFAULT_FILTERS,
        educationLevel: 'Lise',
        programType: 'Gençlik Değişimi',
        visaCategory: 'Yeşil Pasaport Avantajlı',
      },
      refDate
    );
    expect(result.map((o) => o.id)).toEqual(['ye-2']);
  });

  it('Son 7 Gün ve Bu Ay son başvuru filtrelerini doğru uygular', () => {
    const next7 = filterOpportunities(
      sampleList,
      { ...DEFAULT_FILTERS, deadlineRange: 'Son 7 Gün' },
      refDate
    );
    expect(next7.map((o) => o.id)).toEqual(['esc-1']);

    const thisMonth = filterOpportunities(
      sampleList,
      { ...DEFAULT_FILTERS, deadlineRange: 'Bu Ay' },
      refDate
    );
    expect(thisMonth.map((o) => o.id)).toEqual(['esc-1', 'ye-2']);
  });

  it('Türkçe karakter duyarlı arama (İ/i, ş, ğ) doğru eşleşir', () => {
    expect(normalizeTurkishText('İSPANYA')).toBe('ispanya');

    const byCountry = filterOpportunities(
      sampleList,
      { ...DEFAULT_FILTERS, search: 'ispanya' },
      refDate
    );
    expect(byCountry.map((o) => o.id)).toEqual(['ye-2']);

    const byTag = filterOpportunities(
      sampleList,
      { ...DEFAULT_FILTERS, search: 'dil belgesiz' },
      refDate
    );
    expect(byTag.map((o) => o.id)).toEqual(['esc-1']);
  });

  it('benzersiz ülkeleri Türkçe alfabetik sırada çıkarır', () => {
    expect(extractUniqueCountries(sampleList)).toEqual(['Fransa', 'İspanya', 'Portekiz']);
  });

  it('süresi dolmuş ilanları Tümü filtresinde ve aktif listede gizler', () => {
    const expiredItem: Opportunity = {
      ...sampleList[0],
      id: 'expired-1',
      deadline: '2026-12-21',
    };
    const todayLastDayItem: Opportunity = {
      ...sampleList[0],
      id: 'today-1',
      deadline: '2026-12-22',
    };
    const mixed = [expiredItem, todayLastDayItem, ...sampleList];

    const active = filterActiveOpportunities(mixed, refDate);
    expect(active.map((o) => o.id)).not.toContain('expired-1');
    expect(active.map((o) => o.id)).toContain('today-1');

    const filteredAll = filterOpportunities(
      mixed,
      { ...DEFAULT_FILTERS, turkeyOnly: false, deadlineRange: 'Tümü' },
      refDate
    );
    expect(filteredAll.map((o) => o.id)).not.toContain('expired-1');
    expect(filteredAll.map((o) => o.id)).toContain('today-1');
  });

  it('Sağlık kategorisi, Yurt İçi/Yurt Dışı, branş ve ücretli program filtrelerini uygular', () => {
    const healthDomestic: Opportunity = {
      ...sampleList[0],
      id: 'health-tr-1',
      title_tr: 'Koç Üniversitesi Hastanesi Yaz Stajı',
      program_type: 'Staj',
      funding_status: 'Ücretsiz Resmi Staj',
      country_code: 'TR',
      country_tr: 'Türkiye',
      country_flag: '🇹🇷',
      city: 'İstanbul',
      category: 'Sağlık',
      location_scope: 'Yurt İçi',
      health_branches: ['Tıp', 'Hemşirelik / Ebelik'],
    };
    const healthAbroadPaid: Opportunity = {
      ...sampleList[0],
      id: 'health-us-paid',
      title_tr: 'ABD Klinik Gözlemcilik Rotasyonu',
      program_type: 'Staj',
      funding_status: 'Ücretli Program',
      country_code: 'US',
      country_tr: 'ABD',
      country_flag: '🇺🇸',
      city: 'Chicago',
      category: 'Sağlık',
      location_scope: 'Yurt Dışı',
      health_branches: ['Tıp'],
      fee_note: 'Program ücreti $1.600+',
    };
    const combined = [...sampleList, healthDomestic, healthAbroadPaid];

    const onlyHealth = filterOpportunities(
      combined,
      { ...DEFAULT_FILTERS, category: 'Sağlık' },
      refDate
    );
    expect(onlyHealth.map((o) => o.id)).toEqual(['health-tr-1', 'health-us-paid']);

    const onlyDomestic = filterOpportunities(
      combined,
      { ...DEFAULT_FILTERS, category: 'Sağlık', locationScope: 'Yurt İçi' },
      refDate
    );
    expect(onlyDomestic.map((o) => o.id)).toEqual(['health-tr-1']);

    const onlyNursing = filterOpportunities(
      combined,
      { ...DEFAULT_FILTERS, category: 'Sağlık', healthBranch: 'Hemşirelik / Ebelik' },
      refDate
    );
    expect(onlyNursing.map((o) => o.id)).toEqual(['health-tr-1']);

    const onlyPaid = filterOpportunities(
      combined,
      { ...DEFAULT_FILTERS, category: 'Sağlık', fundingStatus: 'Ücretli Program' },
      refDate
    );
    expect(onlyPaid.map((o) => o.id)).toEqual(['health-us-paid']);
  });
});
