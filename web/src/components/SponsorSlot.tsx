interface SponsorSlotProps {
  slotId: string;
  label?: string;
}

/**
 * Kullanıcı deneyimini bozmayan, gelecekte AdSense veya etik öğrenci dostu sponsorluk
 * yerleştirmesi için ayrılmış sade destekçi alanı.
 */
export function SponsorSlot({
  slotId,
  label = 'Etik Destekçi / Reklam Alanı',
}: SponsorSlotProps) {
  return (
    <aside
      data-sponsor-slot={slotId}
      aria-label={label}
      className="flex flex-col items-start justify-between gap-2 rounded-2xl border border-dashed border-slate-300 bg-white/70 px-5 py-4 text-xs text-slate-500 dark:border-slate-700 dark:bg-[#131F30]/60 dark:text-slate-400 sm:flex-row sm:items-center"
    >
      <div>
        <span className="font-semibold text-slate-700 dark:text-slate-200">{label}</span>
        <span className="mx-2 hidden sm:inline">•</span>
        <span className="block sm:inline">
          FırsatRadarı öğrenciler için her zaman 0 TL ve üyeliksiz kalır.
        </span>
      </div>
      <span className="rounded-md bg-slate-100 px-2.5 py-1 font-medium text-slate-600 dark:bg-slate-800 dark:text-slate-300">
        Yerleşim: {slotId}
      </span>
    </aside>
  );
}
