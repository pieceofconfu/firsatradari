import { Compass, Heart, RotateCcw } from 'lucide-react';

interface EmptyStateProps {
  mode: 'filter' | 'favorites';
  onAction: () => void;
}

export function EmptyState({ mode, onAction }: EmptyStateProps) {
  if (mode === 'favorites') {
    return (
      <div className="rounded-2xl border border-slate-200 bg-white px-6 py-12 text-center dark:border-slate-800 dark:bg-[#131F30]">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-crimson-50 text-crimson-600 dark:bg-rose-950/60 dark:text-rose-300">
          <Heart className="h-6 w-6" />
        </div>
        <h3 className="mt-4 text-lg font-bold text-[#102033] dark:text-white">
          Henüz kaydettiğin bir fırsat yok
        </h3>
        <p className="mx-auto mt-1.5 max-w-md text-sm text-slate-600 dark:text-slate-300">
          Beğendiğin ilanlardaki kalp simgesine dokunarak üyelik oluşturmadan bu cihazda
          saklayabilirsin.
        </p>
        <button
          type="button"
          onClick={onAction}
          className="mt-5 inline-flex items-center gap-2 rounded-xl bg-[#102033] px-5 py-2.5 text-sm font-semibold text-white hover:bg-crimson-600 dark:bg-white dark:text-[#102033]"
        >
          <Compass className="h-4 w-4" />
          <span>Fırsatları Keşfet</span>
        </button>
      </div>
    );
  }

  return (
    <div className="rounded-2xl border border-slate-200 bg-white px-6 py-12 text-center dark:border-slate-800 dark:bg-[#131F30]">
      <h3 className="text-lg font-bold text-[#102033] dark:text-white">
        Seçili filtrelere uyan aktif fırsat bulunamadı
      </h3>
      <p className="mx-auto mt-1.5 max-w-md text-sm text-slate-600 dark:text-slate-300">
        Arama kelimesini sadeleştirebilir veya bazı filtreleri temizleyerek Türkiye’ye açık tüm
        ilanları yeniden görebilirsin.
      </p>
      <button
        type="button"
        onClick={onAction}
        className="mt-5 inline-flex items-center gap-2 rounded-xl bg-cobalt-600 px-5 py-2.5 text-sm font-semibold text-white transition-all hover:bg-cobalt-700 active:scale-[0.98]"
      >
        <RotateCcw className="h-4 w-4" />
        <span>Tüm Filtreleri Temizle</span>
      </button>
    </div>
  );
}
