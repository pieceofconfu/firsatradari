import { Building2, Globe2, GraduationCap, School } from 'lucide-react';
import type { FilterState, LocationScope, TeacherTrack } from '../types/opportunity';

interface TeacherContextPanelProps {
  filters: FilterState;
  onChange: (next: FilterState) => void;
  counts: {
    total: number;
    abroad: number;
    domestic: number;
  };
  trackCounts: Record<TeacherTrack, number>;
}

const TRACK_OPTIONS: (TeacherTrack | 'Tümü')[] = [
  'Tümü',
  'Erasmus+ KA1/KA2',
  'eTwinning & Ortaklık',
  'Yurt Dışı Kurs / Burs',
  'TÜBİTAK & Yurt İçi',
];

export function TeacherContextPanel({
  filters,
  onChange,
  counts,
  trackCounts,
}: TeacherContextPanelProps) {
  const update = <K extends keyof FilterState>(key: K, value: FilterState[K]) => {
    onChange({ ...filters, [key]: value });
  };

  const scopeButtons: {
    value: LocationScope | 'Tümü';
    label: string;
    count: number;
    icon: typeof Globe2;
  }[] = [
    { value: 'Tümü', label: 'Tümü', count: counts.total, icon: School },
    { value: 'Yurt Dışı', label: 'Yurt Dışı', count: counts.abroad, icon: Globe2 },
    { value: 'Yurt İçi', label: 'Yurt İçi', count: counts.domestic, icon: Building2 },
  ];

  return (
    <section
      aria-label="Öğretmen ve okul projeleri kapsamı ve filtreleri"
      className="space-y-3"
    >
      {/* Bilgilendirme bandı */}
      <div
        role="note"
        className="flex items-start gap-3 rounded-2xl border border-amber-200 bg-amber-50/90 px-4 py-3.5 text-navy-900 dark:border-amber-800/70 dark:bg-amber-950/40 dark:text-amber-100 sm:px-5"
      >
        <GraduationCap
          className="mt-0.5 h-4 w-4 shrink-0 text-amber-700 dark:text-amber-400"
          aria-hidden="true"
        />
        <div className="space-y-0.5 text-xs leading-relaxed sm:text-[13px]">
          <p className="font-bold text-amber-950 dark:text-amber-200">
            Öğretmenler İçin Okul Projeleri &amp; Mesleki Gelişim Radarı ({counts.total} aktif ilan)
          </p>
          <p className="text-amber-900/85 dark:text-amber-200/80">
            Bireysel öğretmen bursları (Fulbright TEA, CERN, TCA) ile okul/kurum adına başvurulan{' '}
            <strong className="font-semibold">
              Erasmus+ KA122/KA210, eTwinning, TÜBİTAK 4006/4004/2204 ve TEKNOFEST
            </strong>{' '}
            okul projeleri tek ekranda toplanır. Her kartta başvurunun bireysel mi kurumsal mı olduğu
            açıkça belirtilir.
          </p>
        </div>
      </div>

      {/* Yurt Dışı / Yurt İçi hızlı geçiş + Proje Türü hapları */}
      <div className="rounded-2xl border border-[#EAECEF] bg-white p-4 dark:border-[#1E2D45] dark:bg-[#111B2E] sm:p-5">
        <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
          <div
            role="group"
            aria-label="Yurt dışı ve yurt içi okul projesi seçimi"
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
                      ? 'bg-amber-600 text-white shadow-sm dark:bg-amber-500'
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
        </div>

        <div className="mt-3 flex flex-wrap items-center gap-2 border-t border-[#F0F2F5] pt-3 dark:border-[#1E2D45]">
          {TRACK_OPTIONS.map((track) => {
            const active = filters.teacherTrack === track;
            const count = track === 'Tümü' ? counts.total : (trackCounts[track] ?? 0);
            return (
              <button
                key={track}
                type="button"
                onClick={() => update('teacherTrack', track)}
                aria-pressed={active}
                className={`inline-flex min-h-[36px] items-center gap-1.5 rounded-full border px-3.5 py-1.5 text-xs font-semibold transition-all active:scale-[0.98] ${
                  active
                    ? 'border-amber-600 bg-amber-600 text-white shadow-sm dark:border-amber-500 dark:bg-amber-500'
                    : 'border-[#EAECEF] bg-[#FAFAFA] text-slate-700 hover:border-amber-300 hover:text-amber-800 dark:border-[#1E2D45] dark:bg-[#0B111E] dark:text-slate-300 dark:hover:text-white'
                }`}
              >
                <span>{track === 'Tümü' ? 'Tüm Proje Türleri' : track}</span>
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
      </div>
    </section>
  );
}
