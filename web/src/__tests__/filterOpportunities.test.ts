import { describe, expect, it } from 'vitest';
import type { Opportunity } from '../types/opportunity';
import {
  DEFAULT_FILTERS,
  extractUniqueCountries,
  filterActiveOpportunities,
  filterOpportunities,
  normalizeTurkishText,
  parseDurationDays,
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

  it('parseDurationDays Türkçe/İngilizce süreleri doğru gün aralığına çevirir', () => {
    expect(parseDurationDays('7 Gün')).toEqual({ minDays: 7, maxDays: 7 });
    expect(parseDurationDays('7–10 Gün')).toEqual({ minDays: 7, maxDays: 10 });
    expect(parseDurationDays('20–30 İş Günü')).toEqual({ minDays: 20, maxDays: 30 });
    expect(parseDurationDays('2–4 Hafta')).toEqual({ minDays: 14, maxDays: 28 });
    expect(parseDurationDays('3–6 Ay')).toEqual({ minDays: 90, maxDays: 180 });
    expect(parseDurationDays('1–2 Yıl')).toEqual({ minDays: 365, maxDays: 730 });
    expect(parseDurationDays('Belirtilmemiş')).toBeNull();
    expect(parseDurationDays('')).toBeNull();
  });

  it('program süresi hazır aralıklarını (7 gün, 25 gün, 1 ay, 3 ay) sınır değerleriyle filtreler', () => {
    const extraDurations: Opportunity[] = [
      { ...sampleList[1], id: 'd-7', duration_tr: '7 Gün', duration_min_days: 7, duration_max_days: 7 },
      { ...sampleList[1], id: 'd-20', duration_tr: '20 Gün', duration_min_days: 20, duration_max_days: 20 },
      { ...sampleList[1], id: 'd-28', duration_tr: '4 Hafta', duration_min_days: 28, duration_max_days: 28 },
      { ...sampleList[0], id: 'd-60', duration_tr: '2 Ay', duration_min_days: 60, duration_max_days: 60 },
      { ...sampleList[0], id: 'd-180', duration_tr: '6 Ay', duration_min_days: 180, duration_max_days: 180 },
      { ...sampleList[0], id: 'd-unknown', duration_tr: 'Belirtilmemiş', duration_min_days: null, duration_max_days: null },
    ];

    const under7 = filterOpportunities(
      extraDurations,
      { ...DEFAULT_FILTERS, durationRange: '7 Günden Kısa' },
      refDate
    );
    expect(under7.map((o) => o.id)).toEqual(['d-7']);

    const under25 = filterOpportunities(
      extraDurations,
      { ...DEFAULT_FILTERS, durationRange: '25 Günden Kısa' },
      refDate
    );
    expect(under25.map((o) => o.id)).toEqual(['d-7', 'd-20']);

    const over1Month = filterOpportunities(
      extraDurations,
      { ...DEFAULT_FILTERS, durationRange: '1 Aydan Uzun' },
      refDate
    );
    expect(over1Month.map((o) => o.id)).toEqual(['d-60', 'd-180']);

    const over3Months = filterOpportunities(
      extraDurations,
      { ...DEFAULT_FILTERS, durationRange: '3 Aydan Uzun' },
      refDate
    );
    expect(over3Months.map((o) => o.id)).toEqual(['d-180']);
  });

  it('program başlangıç tarihine göre önce/sonra/aralık filtrelemesi yapar ve tarihsizleri ayıklar', () => {
    const datedList: Opportunity[] = [
      { ...sampleList[0], id: 's-feb', start_date: '2027-02-15' },
      { ...sampleList[1], id: 's-jun25', start_date: '2027-06-25' },
      { ...sampleList[1], id: 's-jul10', start_date: '2027-07-10' },
      { ...sampleList[1], id: 's-empty', start_date: '' },
    ];

    // 25 Haziran ve öncesi başlayan programlar (sınır dahil)
    const beforeJun25 = filterOpportunities(
      datedList,
      { ...DEFAULT_FILTERS, startDateBefore: '2027-06-25' },
      refDate
    );
    expect(beforeJun25.map((o) => o.id)).toEqual(['s-feb', 's-jun25']);

    // Belirli bir aralık: 1 Mart – 25 Haziran
    const springWindow = filterOpportunities(
      datedList,
      { ...DEFAULT_FILTERS, startDateAfter: '2027-03-01', startDateBefore: '2027-06-25' },
      refDate
    );
    expect(springWindow.map((o) => o.id)).toEqual(['s-jun25']);

    // Ters aralık (after > before) boş dönmeli
    const reversed = filterOpportunities(
      datedList,
      { ...DEFAULT_FILTERS, startDateAfter: '2027-08-01', startDateBefore: '2027-06-01' },
      refDate
    );
    expect(reversed).toHaveLength(0);

    // Tarih filtresi boşken start_date olmayan ilanlar da gösterilmeli
    const allOpen = filterOpportunities(datedList, DEFAULT_FILTERS, refDate);
    expect(allOpen.map((o) => o.id)).toContain('s-empty');
  });

  it('yaş filtresi alt/üst sınırları dahil ederek ve geçersiz girdileri ayıklayarak çalışır', () => {
    // esc-1: 18-30, ye-2: 16-22, eu-3: 21-30 (turkeyOnly: false ile hepsini test edelim)
    const age16 = filterOpportunities(
      sampleList,
      { ...DEFAULT_FILTERS, turkeyOnly: false, age: '16' },
      refDate
    );
    expect(age16.map((o) => o.id)).toEqual(['ye-2']);

    const age21 = filterOpportunities(
      sampleList,
      { ...DEFAULT_FILTERS, turkeyOnly: false, age: '21' },
      refDate
    );
    expect(age21.map((o) => o.id)).toEqual(['esc-1', 'ye-2', 'eu-3']);

    const age30 = filterOpportunities(
      sampleList,
      { ...DEFAULT_FILTERS, turkeyOnly: false, age: '30' },
      refDate
    );
    expect(age30.map((o) => o.id)).toEqual(['esc-1', 'eu-3']);

    const age31 = filterOpportunities(
      sampleList,
      { ...DEFAULT_FILTERS, turkeyOnly: false, age: '31' },
      refDate
    );
    expect(age31).toHaveLength(0);

    const invalidAge = filterOpportunities(
      sampleList,
      { ...DEFAULT_FILTERS, turkeyOnly: false, age: 'abc' },
      refDate
    );
    expect(invalidAge).toHaveLength(0);
  });

  it('Mühendislik kategorisi, mühendislik branşı ve Türkçe branş aramasını doğru uygular', () => {
    const cernIntern: Opportunity = {
      ...sampleList[0],
      id: 'eng-cern',
      title_tr: 'CERN Technical Student Programme',
      program_type: 'Staj',
      country_code: 'CH',
      country_tr: 'İsviçre',
      country_flag: '🇨🇭',
      city: 'Cenevre',
      category: 'Mühendislik',
      location_scope: 'Yurt Dışı',
      engineering_branches: ['Bilgisayar / Yazılım', 'Elektrik-Elektronik'],
    };
    const airbusIntern: Opportunity = {
      ...sampleList[0],
      id: 'eng-airbus',
      title_tr: 'Airbus Endüstri ve Havacılık Stajı',
      program_type: 'Staj',
      country_code: 'FR',
      country_tr: 'Fransa',
      country_flag: '🇫🇷',
      city: 'Toulouse',
      category: 'Mühendislik',
      location_scope: 'Yurt Dışı',
      engineering_branches: ['Endüstri / Üretim', 'Havacılık / Enerji'],
    };
    const combined = [...sampleList, cernIntern, airbusIntern];

    const onlyEng = filterOpportunities(
      combined,
      { ...DEFAULT_FILTERS, category: 'Mühendislik' },
      refDate
    );
    expect(onlyEng.map((o) => o.id)).toEqual(['eng-cern', 'eng-airbus']);

    const onlyEE = filterOpportunities(
      combined,
      { ...DEFAULT_FILTERS, category: 'Mühendislik', engineeringBranch: 'Elektrik-Elektronik' },
      refDate
    );
    expect(onlyEE.map((o) => o.id)).toEqual(['eng-cern']);

    const onlyIE = filterOpportunities(
      combined,
      { ...DEFAULT_FILTERS, category: 'Mühendislik', engineeringBranch: 'Endüstri / Üretim' },
      refDate
    );
    expect(onlyIE.map((o) => o.id)).toEqual(['eng-airbus']);

    const byBranchSearch = filterOpportunities(
      combined,
      { ...DEFAULT_FILTERS, search: 'havacılık' },
      refDate
    );
    expect(byBranchSearch.map((o) => o.id)).toEqual(['eng-airbus']);
  });

  it('Öğretmen & Okul kategorisi, Yurt İçi/Yurt Dışı, proje kulvarı ve 45 yaş filtresini doğru uygular', () => {
    const erasmusSchool: Opportunity = {
      ...sampleList[0],
      id: 'teacher-ka122',
      title_tr: 'Erasmus+ KA122-SCH Öğretmen İşbaşı Gözlem Projesi',
      program_type: 'Okul Projesi',
      education_levels: ['Öğretmen / Eğitimci'],
      country_code: 'EU',
      country_tr: 'Avrupa (Çoklu Ülke)',
      country_flag: '🇪🇺',
      city: 'AB & Program Ülkeleri',
      age_min: 22,
      age_max: 65,
      age_label: '22-65 yaş',
      category: 'Öğretmen & Okul',
      location_scope: 'Yurt Dışı',
      teacher_tracks: ['Erasmus+ KA1/KA2'],
    };
    const tubitak4006: Opportunity = {
      ...sampleList[0],
      id: 'teacher-4006',
      title_tr: 'TÜBİTAK 4006 Bilim Fuarları Okul Projesi',
      program_type: 'Okul Projesi',
      education_levels: ['Öğretmen / Eğitimci'],
      country_code: 'TR',
      country_tr: 'Türkiye',
      country_flag: '🇹🇷',
      city: '81 İl',
      age_min: 22,
      age_max: 65,
      age_label: '22-65 yaş',
      category: 'Öğretmen & Okul',
      location_scope: 'Yurt İçi',
      teacher_tracks: ['TÜBİTAK & Yurt İçi'],
    };
    const combined = [...sampleList, erasmusSchool, tubitak4006];

    const onlyTeacher = filterOpportunities(
      combined,
      { ...DEFAULT_FILTERS, category: 'Öğretmen & Okul' },
      refDate
    );
    expect(onlyTeacher.map((o) => o.id)).toEqual(['teacher-ka122', 'teacher-4006']);

    const onlyDomesticTeacher = filterOpportunities(
      combined,
      { ...DEFAULT_FILTERS, category: 'Öğretmen & Okul', locationScope: 'Yurt İçi' },
      refDate
    );
    expect(onlyDomesticTeacher.map((o) => o.id)).toEqual(['teacher-4006']);

    const onlyErasmusTrack = filterOpportunities(
      combined,
      { ...DEFAULT_FILTERS, category: 'Öğretmen & Okul', teacherTrack: 'Erasmus+ KA1/KA2' },
      refDate
    );
    expect(onlyErasmusTrack.map((o) => o.id)).toEqual(['teacher-ka122']);

    const age45Teacher = filterOpportunities(
      combined,
      { ...DEFAULT_FILTERS, educationLevel: 'Öğretmen / Eğitimci', age: '45' },
      refDate
    );
    expect(age45Teacher.map((o) => o.id)).toEqual(['teacher-ka122', 'teacher-4006']);
  });
});
