import { AlertTriangle, Building2, Globe2, MapPin, Stethoscope } from 'lucide-react';
import type { FilterState, FundingStatus, HealthBranch, LocationScope } from '../types/opportunity';

interface HealthContextPanelProps {
  filters: FilterState;
  onChange: (next: FilterState) => void;
  counts: {
    total: number;
    domestic: number;
    abroad: number;
  };
}

const BRANCH_OPTIONS: (HealthBranch | 'Tümü')[] = [
  'Tümü',
  'Tıp',
  'Hemşirelik / Ebelik',
  'Eczacılık',
  'Biyomedikal / Ar-Ge',
  'Halk Sağlığı',
  'Diş / FTR',
];

const COST_CHIPS: { value: FundingStatus | 'Tümü'; label: string }[] = [
  { value: 'Tümü', label: 'Tüm Ücret Tipleri' },
  { value: 'Tam Fonlu / Ücretsiz', label: 'Burslu / Maaşlı' },
  { value: 'Ücretsiz Resmi Staj', label: 'Ücretsiz Resmi Staj' },
  { value: 'Ücretli Program', label: 'Ücretli Program' },
];

export function HealthContextPanel({ filters, onChange, counts }: HealthContextPanelProps) {
  const update = <K extends keyof FilterState>(key: K, value: FilterState[K]) => {
    onChange({ ...filters, [key]: value });
  };

  const scopeButtons: { value: LocationScope | 'Tümü'; label: string; count: number; icon: typeof Globe2 }[] = [
    { value: 'Tümü', label: 'Tümü', count: counts.total, icon: Stethoscope },
    { value: 'Yurt İçi', label: 'Yurt İçi', count: counts.domestic, icon: Building2 },
    { value: 'Yurt Dışı', label: 'Yurt Dışı', count: counts.abroad, icon: Globe2 },
  ];

  return (
    <section
      aria-label="Sağlık stajları kapsamı ve bilgilendirme"
      className="space-y-3"
    >
      {/* Ücretli ilan bilgilendirme bandı */}
      <div
        role="note"
        className="flex items-start gap-3 rounded-2xl border border-amber-200 bg-amber-50/90 px-4 py-3.5 text-navy-900 dark:border-amber-800/70 dark:bg-amber-950/40 dark:text-amber-100 sm:px-5"
      >
        <AlertTriangle
          className="mt-0.5 h-4 w-4 shrink-0 text-amber-600 dark:text-amber-400"
          aria-hidden="true"
        />
        <div className="space-y-0.5 text-xs leading-relaxed sm:text-[13px]">
          <p className="font-bold text-amber-900 dark:text-amber-200">
            Bu sayfadaki sağlık ilanlarının bazıları ücretli veya katılım bedelli olabilir.
          </p>
          <p className="text-amber-800/90 dark:text-amber-200/80">
            Uluslararası klinik rotasyonlar (observership) ve öğrenci birliği değişimleri başvuru
            veya program ücreti içerebilir. Her kartta{' '}
            <strong className="font-semibold">Tam Fonlu / Ücretsiz</strong>,{' '}
            <strong className="font-semibold">Ücretsiz Resmi Staj</strong> ve{' '}
            <strong className="font-semibold">Ücretli Program</strong> durumu açıkça belirtilir.
          </p>
        </div>
      </div>

      {/* Yurt İçi / Yurt Dışı hızlı geçiş + Branş + Ücret filtresi */}
      <div className="rounded-2xl border border-[#EAECEF] bg-white p-4 dark:border-[#1E2D45] dark:bg-[#111B2E] sm:p-5">
        <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
          <div
            role="group"
            aria-label="Yurt içi ve yurt dışı sağlık stajı seçimi"
            className="inline-flex w-full items-center gap-1 rounded-2xl border border-[#EAECEF] bg-[#FAFAFA] p-1 dark:border-[#1E2D45] dark:bg-[#0B111E] md:w-auto"
          >
            {scopeButtons.map((btn) => {
              const Icon = btn.icon;
              const active = filters.locationScope === btn.value;
              return (
                <button
                  key={btn.value}
                  type="button"
                  onClick={() => update('locationScope', btn.value)}
                  aria-pressed={active}
                  className={`inline-flex min-h-[40px] flex-1 items-center justify-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-bold transition-all active:scale-[0.98] md:flex-none ${
                    active
                      ? 'bg-cobalt-600 text-white shadow-sm'
                      : 'text-slate-600 hover:text-navy-900 dark:text-slate-300 dark:hover:text-white'
                  }`}
                >
                  <Icon className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                  <span>{btn.label}</span>
                  <span
                    className={`rounded-full px-1.5 py-0.5 text-[11px] font-extrabold leading-none ${
                      active
                        ? 'bg-white/20 text-white'
                        : 'bg-slate-200/80 text-slate-700 dark:bg-slate-800 dark:text-slate-300'
                    }`}
                  >
                    {btn.count}
                  </span>
                </button>
              );
            })}
          </div>

          <label className="flex items-center gap-2 text-xs font-semibold text-slate-600 dark:text-slate-300">
            <MapPin className="h-3.5 w-3.5 shrink-0 text-medteal-700 dark:text-emerald-400" aria-hidden="true" />
            <span className="sr-only">Sağlık branşı seç</span>
            <select
              value={filters.healthBranch}
              onChange={(e) => update('healthBranch', e.target.value as FilterState['healthBranch'])}
              className="min-h-[40px] w-full rounded-xl border border-[#EAECEF] bg-[#FAFAFA] px-3 py-2 text-xs font-semibold text-navy-900 transition-colors hover:border-slate-300 focus:border-cobalt-600 focus:bg-white dark:border-[#1E2D45] dark:bg-[#0B111E] dark:text-slate-100 md:w-52"
            >
              {BRANCH_OPTIONS.map((branch) => (
                <option key={branch} value={branch}>
                  {branch === 'Tümü' ? 'Tüm Sağlık Branşları' : branch}
                </option>
              ))}
            </select>
          </label>
        </div>

        <div className="mt-3 flex flex-wrap items-center gap-2 border-t border-[#F0F2F5] pt-3 dark:border-[#1E2D45]">
          {COST_CHIPS.map((chip) => {
            const active = filters.fundingStatus === chip.value;
            const isPaidChip = chip.value === 'Ücretli Program';
            return (
              <button
                key={chip.value}
                type="button"
                onClick={() => update('fundingStatus', chip.value)}
                aria-pressed={active}
                className={`min-h-[36px] rounded-full border px-3.5 py-1.5 text-xs font-semibold transition-all active:scale-[0.98] ${
                  active
                    ? isPaidChip
                      ? 'border-amber-500 bg-amber-50 text-amber-900 dark:border-amber-500 dark:bg-amber-950/60 dark:text-amber-200'
                      : 'border-cobalt-600 bg-cobalt-50 text-cobalt-700 dark:border-blue-500 dark:bg-blue-950/60 dark:text-blue-300'
                    : 'border-[#EAECEF] bg-[#FAFAFA] text-slate-600 hover:border-slate-300 hover:text-navy-900 dark:border-[#1E2D45] dark:bg-[#0B111E] dark:text-slate-300 dark:hover:text-white'
                }`}
              >
                {chip.label}
              </button>
            );
          })}
        </div>
      </div>
    </section>
  );
}
