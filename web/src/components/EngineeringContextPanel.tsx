import { Cpu, Globe2, Wrench } from 'lucide-react';
import type { EngineeringBranch, FilterState, FundingStatus } from '../types/opportunity';

interface EngineeringContextPanelProps {
  filters: FilterState;
  onChange: (next: FilterState) => void;
  totalCount: number;
  branchCounts: Record<EngineeringBranch, number>;
}

const BRANCH_OPTIONS: (EngineeringBranch | 'Tümü')[] = [
  'Tümü',
  'Bilgisayar / Yazılım',
  'Elektrik-Elektronik',
  'Endüstri / Üretim',
  'Makine / Mekatronik',
  'Veri / Yapay Zeka',
  'Havacılık / Enerji',
];

const FUNDING_CHIPS: { value: FundingStatus | 'Tümü'; label: string }[] = [
  { value: 'Tümü', label: 'Tüm Fon Tipleri' },
  { value: 'Tam Fonlu / Ücretsiz', label: 'Maaşlı / Tam Fonlu' },
  { value: 'Kısmi Destekli', label: 'Kısmi Destekli' },
];

export function EngineeringContextPanel({
  filters,
  onChange,
  totalCount,
  branchCounts,
}: EngineeringContextPanelProps) {
  const update = <K extends keyof FilterState>(key: K, value: FilterState[K]) => {
    onChange({ ...filters, [key]: value });
  };

  return (
    <section
      aria-label="Mühendislik teknik stajları branş ve fon filtreleri"
      className="space-y-3"
    >
      {/* Bilgilendirme bandı */}
      <div
        role="note"
        className="flex items-start gap-3 rounded-2xl border border-indigo-200 bg-indigo-50/90 px-4 py-3.5 text-navy-900 dark:border-indigo-800/70 dark:bg-indigo-950/40 dark:text-indigo-100 sm:px-5"
      >
        <Cpu
          className="mt-0.5 h-4 w-4 shrink-0 text-indigo-600 dark:text-indigo-400"
          aria-hidden="true"
        />
        <div className="space-y-0.5 text-xs leading-relaxed sm:text-[13px]">
          <p className="font-bold text-indigo-950 dark:text-indigo-200">
            Yurt Dışı Mühendislik &amp; Teknik Staj Radarı ({totalCount} aktif ilan)
          </p>
          <p className="text-indigo-900/85 dark:text-indigo-200/80">
            Bilgisayar, Elektrik-Elektronik, Endüstri, Makine/Mekatronik, Veri/Yapay Zeka ve
            Havacılık öğrencilerine açık{' '}
            <strong className="font-semibold">
              CERN, IAESTE, DAAD RISE, ETH/EPFL, ASML, Bosch, Siemens, Airbus, OIST ve Erasmus+ Staj
            </strong>{' '}
            gibi maaşlı/burslu teknik stajlar tek ekranda toplanır.
          </p>
        </div>
      </div>

      {/* Branş hapları + fon durumu */}
      <div className="rounded-2xl border border-[#EAECEF] bg-white p-4 dark:border-[#1E2D45] dark:bg-[#111B2E] sm:p-5">
        <div className="flex flex-wrap items-center gap-2">
          <span className="inline-flex items-center gap-1.5 pr-1 text-xs font-bold text-slate-600 dark:text-slate-300">
            <Wrench className="h-3.5 w-3.5 text-indigo-600 dark:text-indigo-400" aria-hidden="true" />
            <span>Mühendislik Branşı:</span>
          </span>
          {BRANCH_OPTIONS.map((branch) => {
            const active = filters.engineeringBranch === branch;
            const count = branch === 'Tümü' ? totalCount : (branchCounts[branch] ?? 0);
            return (
              <button
                key={branch}
                type="button"
                onClick={() => update('engineeringBranch', branch)}
                aria-pressed={active}
                className={`inline-flex min-h-[36px] items-center gap-1.5 rounded-full border px-3.5 py-1.5 text-xs font-semibold transition-all active:scale-[0.98] ${
                  active
                    ? 'border-indigo-600 bg-indigo-600 text-white shadow-sm dark:border-indigo-500 dark:bg-indigo-500'
                    : 'border-[#EAECEF] bg-[#FAFAFA] text-slate-700 hover:border-indigo-300 hover:text-indigo-700 dark:border-[#1E2D45] dark:bg-[#0B111E] dark:text-slate-300 dark:hover:text-white'
                }`}
              >
                <span>{branch === 'Tümü' ? 'Tüm Branşlar' : branch}</span>
                <span
                  className={`rounded-full px-1.5 py-0.5 text-[10px] font-extrabold leading-none ${
                    active
                      ? 'bg-white/20 text-white'
                      : 'bg-slate-200/80 text-slate-700 dark:bg-slate-800 dark:text-slate-300'
                  }`}
                >
                  {count}
                </span>
              </button>
            );
          })}
        </div>

        <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-[#F0F2F5] pt-3 dark:border-[#1E2D45]">
          <div className="flex flex-wrap items-center gap-2">
            {FUNDING_CHIPS.map((chip) => {
              const active = filters.fundingStatus === chip.value;
              return (
                <button
                  key={chip.value}
                  type="button"
                  onClick={() => update('fundingStatus', chip.value)}
                  aria-pressed={active}
                  className={`min-h-[34px] rounded-full border px-3.5 py-1.5 text-xs font-semibold transition-all active:scale-[0.98] ${
                    active
                      ? 'border-cobalt-600 bg-cobalt-50 text-cobalt-700 dark:border-blue-500 dark:bg-blue-950/60 dark:text-blue-300'
                      : 'border-[#EAECEF] bg-[#FAFAFA] text-slate-600 hover:border-slate-300 hover:text-navy-900 dark:border-[#1E2D45] dark:bg-[#0B111E] dark:text-slate-300 dark:hover:text-white'
                  }`}
                >
                  {chip.label}
                </button>
              );
            })}
          </div>

          <span className="inline-flex items-center gap-1.5 text-[11px] font-semibold text-slate-500 dark:text-slate-400">
            <Globe2 className="h-3.5 w-3.5 text-cobalt-600 dark:text-blue-400" aria-hidden="true" />
            <span>Yurt Dışı Teknik Stajlar</span>
          </span>
        </div>
      </div>
    </section>
  );
}
