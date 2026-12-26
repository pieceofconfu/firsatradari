import { useState } from 'react';
import { LayoutGrid, Rows3, RotateCcw, Search, SlidersHorizontal, X } from 'lucide-react';
import type {
  DeadlineFilter,
  DurationFilter,
  EducationLevel,
  FilterState,
  FundingStatus,
  LocationScope,
  OpportunityCategory,
  ProgramType,
  VisaCategory,
} from '../types/opportunity';
import { DEFAULT_FILTERS } from '../utils/filterOpportunities';

export type ViewLayout = 'grid' | 'feed';

interface FilterBarProps {
  filters: FilterState;
  onChange: (next: FilterState) => void;
  countries: string[];
  resultCount: number;
  euOnlyCount: number;
  viewLayout: ViewLayout;
  onViewLayoutChange: (layout: ViewLayout) => void;
}

const CATEGORY_OPTIONS: (OpportunityCategory | 'Tümü')[] = [
  'Tümü',
  'Mühendislik',
  'Sağlık',
  'Öğretmen & Okul',
  'Genel',
];
const LOCATION_SCOPE_OPTIONS: (LocationScope | 'Tümü')[] = ['Tümü', 'Yurt Dışı', 'Yurt İçi'];
const EDUCATION_OPTIONS: (EducationLevel | 'Tümü')[] = [
  'Tümü',
  'Lise',
  'Üniversite',
  'Yeni Mezun',
  'Öğretmen / Eğitimci',
];
const PROGRAM_OPTIONS: (ProgramType | 'Tümü')[] = [
  'Tümü',
  'ESC Gönüllülük',
  'Gençlik Değişimi',
  'Burs',
  'Staj',
  'Yaz Okulu',
  'Okul Projesi',
];
const FUNDING_OPTIONS: (FundingStatus | 'Tümü')[] = [
  'Tümü',
  'Tam Fonlu / Ücretsiz',
  'Kısmi Destekli',
  'Ücretsiz Resmi Staj',
  'Ücretli Program',
];
const VISA_OPTIONS: (VisaCategory | 'Tümü')[] = [
  'Tümü',
  'Vize Desteği Var',
  'Yeşil Pasaport Avantajlı',
  'Yurt İçi (Vize Gerekmez)',
  'Belirtilmemiş',
];
const DEADLINE_OPTIONS: DeadlineFilter[] = ['Tümü', 'Son 7 Gün', 'Bu Ay'];
const DURATION_OPTIONS: DurationFilter[] = [
  'Tümü',
  '7 Günden Kısa',
  '25 Günden Kısa',
  '1 Aydan Uzun',
  '3 Aydan Uzun',
];

const selectClass =
  'w-full rounded-xl border border-[#EAECEF] bg-[#FAFAFA] px-3 py-2 text-sm text-navy-900 transition-colors hover:border-slate-300 focus:border-cobalt-600 focus:bg-white dark:border-[#1E2D45] dark:bg-[#0B111E] dark:text-slate-100';

export function FilterBar({
  filters,
  onChange,
  countries,
  resultCount,
  euOnlyCount,
  viewLayout,
  onViewLayoutChange,
}: FilterBarProps) {
  const [filtersOpen, setFiltersOpen] = useState(false);

  const activeFilterCount = [
    filters.category !== 'Tümü',
    filters.locationScope !== 'Tümü',
    filters.healthBranch !== 'Tümü',
    filters.engineeringBranch !== 'Tümü',
    filters.teacherTrack !== 'Tümü',
    filters.educationLevel !== 'Tümü',
    filters.programType !== 'Tümü',
    filters.fundingStatus !== 'Tümü',
    filters.visaCategory !== 'Tümü',
    filters.country !== 'Tümü',
    filters.deadlineRange !== 'Tümü',
    filters.durationRange !== 'Tümü',
    filters.startDateAfter.trim().length > 0,
    filters.startDateBefore.trim().length > 0,
    filters.age.trim().length > 0,
    !filters.turkeyOnly,
    filters.search.trim().length > 0,
  ].filter(Boolean).length;

  const hasStartDateFilter =
    filters.startDateAfter.trim().length > 0 || filters.startDateBefore.trim().length > 0;

  const update = <K extends keyof FilterState>(key: K, value: FilterState[K]) => {
    onChange({ ...filters, [key]: value });
  };

  return (
    <section
      aria-label="Fırsat arama ve filtreler"
      className="rounded-2xl border border-[#EAECEF] bg-white p-4 dark:border-[#1E2D45] dark:bg-[#111B2E] sm:p-5"
    >
      {/* Arama + filtre çekmecesi + görünüm anahtarı */}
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
            placeholder="Ülke, şehir, ESC, burs veya konu ara (ör. İspanya, Lizbon, lise)..."
            className="w-full rounded-full border border-[#EAECEF] bg-[#FAFAFA] py-2.5 pl-10 pr-9 text-sm text-navy-900 placeholder:text-slate-400 transition-colors focus:border-cobalt-600 focus:bg-white dark:border-[#1E2D45] dark:bg-[#0B111E] dark:text-white dark:focus:bg-[#0F1929]"
            aria-label="Fırsat ara"
          />
          {filters.search && (
            <button
              type="button"
              onClick={() => update('search', '')}
              className="absolute right-3 top-1/2 -translate-y-1/2 rounded-full p-1 text-slate-400 hover:text-navy-900 dark:hover:text-white"
              aria-label="Aramayı temizle"
            >
              <X className="h-4 w-4" />
            </button>
          )}
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setFiltersOpen((prev) => !prev)}
            className={`inline-flex flex-1 items-center justify-center gap-2 rounded-full border px-4 py-2.5 text-sm font-semibold transition-all active:scale-[0.98] sm:flex-none ${
              filtersOpen || activeFilterCount > 0
                ? 'border-cobalt-600 bg-cobalt-50 text-cobalt-700 dark:border-blue-500 dark:bg-blue-950/60 dark:text-blue-300'
                : 'border-[#EAECEF] bg-white text-navy-900 hover:border-slate-300 dark:border-[#1E2D45] dark:bg-[#0B111E] dark:text-slate-100'
            }`}
            aria-expanded={filtersOpen}
          >
            <SlidersHorizontal className="h-4 w-4" aria-hidden="true" />
            <span>Detaylı Filtre</span>
            {activeFilterCount > 0 && (
              <span className="rounded-full bg-cobalt-600 px-1.5 py-0.5 text-[11px] font-bold text-white">
                {activeFilterCount}
              </span>
            )}
          </button>

          {/* Keşfet ızgara / Instagram akış görünüm seçici */}
          <div
            className="inline-flex rounded-full border border-[#EAECEF] bg-[#FAFAFA] p-0.5 dark:border-[#1E2D45] dark:bg-[#0B111E]"
            role="group"
            aria-label="Görünüm düzeni"
          >
            <button
              type="button"
              onClick={() => onViewLayoutChange('grid')}
              className={`inline-flex h-9 w-9 items-center justify-center rounded-full transition-colors ${
                viewLayout === 'grid'
                  ? 'bg-white text-navy-900 shadow-sm dark:bg-[#1B2B44] dark:text-white'
                  : 'text-slate-500 hover:text-navy-900 dark:text-slate-400'
              }`}
              title="Keşfet ızgara görünümü"
              aria-label="Keşfet ızgara görünümü"
              aria-pressed={viewLayout === 'grid'}
            >
              <LayoutGrid className="h-4 w-4" />
            </button>
            <button
              type="button"
              onClick={() => onViewLayoutChange('feed')}
              className={`inline-flex h-9 w-9 items-center justify-center rounded-full transition-colors ${
                viewLayout === 'feed'
                  ? 'bg-white text-navy-900 shadow-sm dark:bg-[#1B2B44] dark:text-white'
                  : 'text-slate-500 hover:text-navy-900 dark:text-slate-400'
              }`}
              title="Instagram akış görünümü"
              aria-label="Instagram akış görünümü"
              aria-pressed={viewLayout === 'feed'}
            >
              <Rows3 className="h-4 w-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Açılır detaylı filtre ızgarası */}
      {filtersOpen && (
        <div className="mt-4 grid grid-cols-1 gap-3 border-t border-[#EAECEF] pt-4 dark:border-[#1E2D45] sm:grid-cols-2 lg:grid-cols-4">
          <label className="flex flex-col gap-1">
            <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
              Alan / Kategori
            </span>
            <select
              value={filters.category}
              onChange={(e) => {
                const nextCategory = e.target.value as FilterState['category'];
                onChange({
                  ...filters,
                  category: nextCategory,
                  healthBranch: nextCategory === 'Sağlık' ? filters.healthBranch : 'Tümü',
                  engineeringBranch:
                    nextCategory === 'Mühendislik' ? filters.engineeringBranch : 'Tümü',
                  teacherTrack:
                    nextCategory === 'Öğretmen & Okul' ? filters.teacherTrack : 'Tümü',
                });
              }}
              className={selectClass}
            >
              {CATEGORY_OPTIONS.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
              Konum Kapsamı
            </span>
            <select
              value={filters.locationScope}
              onChange={(e) =>
                update('locationScope', e.target.value as FilterState['locationScope'])
              }
              className={selectClass}
            >
              {LOCATION_SCOPE_OPTIONS.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
              Eğitim Seviyesi
            </span>
            <select
              value={filters.educationLevel}
              onChange={(e) =>
                update('educationLevel', e.target.value as FilterState['educationLevel'])
              }
              className={selectClass}
            >
              {EDUCATION_OPTIONS.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
              Program Türü
            </span>
            <select
              value={filters.programType}
              onChange={(e) => update('programType', e.target.value as FilterState['programType'])}
              className={selectClass}
            >
              {PROGRAM_OPTIONS.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
              Fon Durumu
            </span>
            <select
              value={filters.fundingStatus}
              onChange={(e) =>
                update('fundingStatus', e.target.value as FilterState['fundingStatus'])
              }
              className={selectClass}
            >
              {FUNDING_OPTIONS.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
              Vize / Pasaport
            </span>
            <select
              value={filters.visaCategory}
              onChange={(e) =>
                update('visaCategory', e.target.value as FilterState['visaCategory'])
              }
              className={selectClass}
            >
              {VISA_OPTIONS.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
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
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
              Son Başvuru
            </span>
            <select
              value={filters.deadlineRange}
              onChange={(e) => update('deadlineRange', e.target.value as DeadlineFilter)}
              className={selectClass}
            >
              {DEADLINE_OPTIONS.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
              Program Süresi
            </span>
            <select
              value={filters.durationRange}
              onChange={(e) => update('durationRange', e.target.value as DurationFilter)}
              className={selectClass}
            >
              {DURATION_OPTIONS.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
              Başlangıç: En Erken
            </span>
            <input
              type="date"
              value={filters.startDateAfter}
              onChange={(e) => update('startDateAfter', e.target.value)}
              className={selectClass}
              aria-label="Program başlangıç en erken tarih"
            />
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
              Başlangıç: En Geç (Öncesi)
            </span>
            <input
              type="date"
              value={filters.startDateBefore}
              onChange={(e) => update('startDateBefore', e.target.value)}
              className={selectClass}
              aria-label="Program başlangıç en geç tarih"
            />
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
              Yaşın
            </span>
            <input
              type="number"
              min={13}
              max={65}
              inputMode="numeric"
              value={filters.age}
              onChange={(e) => update('age', e.target.value)}
              placeholder="Ör. 21"
              className={selectClass}
              aria-label="Yaş filtresi"
            />
          </label>
        </div>
      )}

      {/* Alt durum satırı */}
      <div className="mt-3.5 flex flex-wrap items-center justify-between gap-2 border-t border-[#F0F2F5] pt-3 dark:border-[#1E2D45]">
        <div className="flex flex-wrap items-center gap-2.5">
          <label className="inline-flex cursor-pointer items-center gap-2 text-xs font-semibold text-navy-900 dark:text-slate-200 sm:text-sm">
            <input
              type="checkbox"
              checked={filters.turkeyOnly}
              onChange={(e) => update('turkeyOnly', e.target.checked)}
              className="h-4 w-4 rounded border-slate-300 accent-cobalt-600"
            />
            <span>Yalnızca Türkiye’ye açık ilanlar</span>
          </label>
          {euOnlyCount > 0 && filters.turkeyOnly && (
            <span className="text-xs text-slate-500 dark:text-slate-400">
              ({euOnlyCount} bölge kısıtlı ilan gizli)
            </span>
          )}
          {hasStartDateFilter && (
            <span className="text-xs font-medium text-cobalt-700 dark:text-blue-300">
              • Başlangıç tarihi bilinen ilanlarda filtrelenir
            </span>
          )}
        </div>

        <div className="flex items-center gap-3">
          <span className="text-xs font-bold text-slate-700 dark:text-slate-300 sm:text-sm">
            {resultCount} fırsat
          </span>
          {activeFilterCount > 0 && (
            <button
              type="button"
              onClick={() => onChange(DEFAULT_FILTERS)}
              className="inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-xs font-semibold text-crimson-600 transition-colors hover:bg-crimson-50 dark:text-rose-300 dark:hover:bg-rose-950/60"
            >
              <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Sıfırla</span>
            </button>
          )}
        </div>
      </div>
    </section>
  );
}
