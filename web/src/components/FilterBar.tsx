import { useState } from 'react';
import { RotateCcw, Search, SlidersHorizontal, X } from 'lucide-react';
import type {
  DeadlineFilter,
  EducationLevel,
  FilterState,
  FundingStatus,
  ProgramType,
  VisaCategory,
} from '../types/opportunity';
import { DEFAULT_FILTERS } from '../utils/filterOpportunities';

interface FilterBarProps {
  filters: FilterState;
  onChange: (next: FilterState) => void;
  countries: string[];
  resultCount: number;
  euOnlyCount: number;
}

const EDUCATION_OPTIONS: (EducationLevel | 'Tümü')[] = ['Tümü', 'Lise', 'Üniversite', 'Yeni Mezun'];
const PROGRAM_OPTIONS: (ProgramType | 'Tümü')[] = [
  'Tümü',
  'ESC Gönüllülük',
  'Gençlik Değişimi',
  'Burs',
  'Staj',
  'Yaz Okulu',
];
const FUNDING_OPTIONS: (FundingStatus | 'Tümü')[] = [
  'Tümü',
  'Tam Fonlu / Ücretsiz',
  'Kısmi Destekli',
];
const VISA_OPTIONS: (VisaCategory | 'Tümü')[] = [
  'Tümü',
  'Vize Desteği Var',
  'Yeşil Pasaport Avantajlı',
  'Belirtilmemiş',
];
const DEADLINE_OPTIONS: DeadlineFilter[] = ['Tümü', 'Son 7 Gün', 'Bu Ay'];

const selectClass =
  'w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-[#102033] transition-colors hover:border-slate-300 focus:border-crimson-600 dark:border-slate-700 dark:bg-[#0F1929] dark:text-slate-100';

export function FilterBar({
  filters,
  onChange,
  countries,
  resultCount,
  euOnlyCount,
}: FilterBarProps) {
  const [mobileOpen, setMobileOpen] = useState(false);

  const activeFilterCount = [
    filters.educationLevel !== 'Tümü',
    filters.programType !== 'Tümü',
    filters.fundingStatus !== 'Tümü',
    filters.visaCategory !== 'Tümü',
    filters.country !== 'Tümü',
    filters.deadlineRange !== 'Tümü',
    !filters.turkeyOnly,
    filters.search.trim().length > 0,
  ].filter(Boolean).length;

  const update = <K extends keyof FilterState>(key: K, value: FilterState[K]) => {
    onChange({ ...filters, [key]: value });
  };

  return (
    <section
      aria-label="Fırsat filtreleri"
      className="rounded-2xl border border-slate-200/90 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-[#131F30] sm:p-5"
    >
      {/* Arama satırı */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
        <div className="relative flex-1">
          <Search
            className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400"
            aria-hidden="true"
          />
          <input
            type="search"
            value={filters.search}
            onChange={(e) => update('search', e.target.value)}
            placeholder="Ülke, şehir, program türü veya konu ara (ör. Lizbon, ESC, burs, lise)..."
            className="w-full rounded-xl border border-slate-200 bg-[#F7F8FA] py-2.5 pl-10 pr-9 text-sm text-[#102033] placeholder:text-slate-400 focus:border-crimson-600 focus:bg-white dark:border-slate-700 dark:bg-[#0B1320] dark:text-white dark:focus:bg-[#0F1929]"
            aria-label="Fırsat ara"
          />
          {filters.search && (
            <button
              type="button"
              onClick={() => update('search', '')}
              className="absolute right-2.5 top-1/2 -translate-y-1/2 rounded p-1 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200"
              aria-label="Aramayı temizle"
            >
              <X className="h-4 w-4" />
            </button>
          )}
        </div>

        <button
          type="button"
          onClick={() => setMobileOpen((prev) => !prev)}
          className="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-[#102033] dark:border-slate-700 dark:bg-[#0F1929] dark:text-slate-100 sm:hidden"
        >
          <SlidersHorizontal className="h-4 w-4" aria-hidden="true" />
          <span>Filtreler</span>
          {activeFilterCount > 0 && (
            <span className="rounded-full bg-crimson-600 px-1.5 py-0.5 text-xs font-bold text-white">
              {activeFilterCount}
            </span>
          )}
        </button>
      </div>

      {/* Filtre ızgarası */}
      <div className={`mt-4 grid-cols-1 gap-3 sm:grid sm:grid-cols-2 lg:grid-cols-6 ${mobileOpen ? 'grid' : 'hidden'}`}>
        <label className="flex flex-col gap-1">
          <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">Eğitim Seviyesi</span>
          <select
            value={filters.educationLevel}
            onChange={(e) => update('educationLevel', e.target.value as FilterState['educationLevel'])}
            className={selectClass}
          >
            {EDUCATION_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>{opt}</option>
            ))}
          </select>
        </label>

        <label className="flex flex-col gap-1">
          <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">Program Türü</span>
          <select
            value={filters.programType}
            onChange={(e) => update('programType', e.target.value as FilterState['programType'])}
            className={selectClass}
          >
            {PROGRAM_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>{opt}</option>
            ))}
          </select>
        </label>

        <label className="flex flex-col gap-1">
          <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">Fon Durumu</span>
          <select
            value={filters.fundingStatus}
            onChange={(e) => update('fundingStatus', e.target.value as FilterState['fundingStatus'])}
            className={selectClass}
          >
            {FUNDING_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>{opt}</option>
            ))}
          </select>
        </label>

        <label className="flex flex-col gap-1">
          <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">Vize / Pasaport</span>
          <select
            value={filters.visaCategory}
            onChange={(e) => update('visaCategory', e.target.value as FilterState['visaCategory'])}
            className={selectClass}
          >
            {VISA_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>{opt}</option>
            ))}
          </select>
        </label>

        <label className="flex flex-col gap-1">
          <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">Ülke</span>
          <select
            value={filters.country}
            onChange={(e) => update('country', e.target.value)}
            className={selectClass}
          >
            <option value="Tümü">Tüm Ülkeler</option>
            {countries.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </label>

        <label className="flex flex-col gap-1">
          <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">Son Başvuru</span>
          <select
            value={filters.deadlineRange}
            onChange={(e) => update('deadlineRange', e.target.value as DeadlineFilter)}
            className={selectClass}
          >
            {DEADLINE_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>{opt}</option>
            ))}
          </select>
        </label>
      </div>

      {/* Alt kontrol çubuğu */}
      <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-3.5 dark:border-slate-800">
        <div className="flex flex-wrap items-center gap-3">
          <label className="inline-flex cursor-pointer items-center gap-2 text-sm font-medium text-[#102033] dark:text-slate-200">
            <input
              type="checkbox"
              checked={filters.turkeyOnly}
              onChange={(e) => update('turkeyOnly', e.target.checked)}
              className="h-4 w-4 rounded border-slate-300 accent-medteal-700"
            />
            <span>Yalnızca Türkiye’ye açık ilanları göster</span>
          </label>
          {euOnlyCount > 0 && filters.turkeyOnly && (
            <span className="text-xs text-slate-500 dark:text-slate-400">
              ({euOnlyCount} adet sadece AB vatandaşlarına özel ilan gizlendi)
            </span>
          )}
        </div>

        <div className="flex items-center gap-3">
          <span className="text-sm font-semibold text-slate-700 dark:text-slate-300">
            {resultCount} fırsat listeleniyor
          </span>
          {activeFilterCount > 0 && (
            <button
              type="button"
              onClick={() => onChange(DEFAULT_FILTERS)}
              className="inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-xs font-semibold text-crimson-600 hover:bg-crimson-50 dark:text-rose-300 dark:hover:bg-rose-950/60"
            >
              <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Filtreleri sıfırla</span>
            </button>
          )}
        </div>
      </div>
    </section>
  );
}
