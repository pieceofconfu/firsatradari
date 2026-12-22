import { BookOpen, Compass, Heart, Moon, Sun } from 'lucide-react';

export type ActiveTab = 'opportunities' | 'favorites' | 'guide';

interface HeaderProps {
  activeTab: ActiveTab;
  onTabChange: (tab: ActiveTab) => void;
  favoritesCount: number;
  theme: 'light' | 'dark';
  onToggleTheme: () => void;
}

export function Header({
  activeTab,
  onTabChange,
  favoritesCount,
  theme,
  onToggleTheme,
}: HeaderProps) {
  const navItems: { id: ActiveTab; label: string; shortLabel: string; icon: typeof Compass; badge?: number }[] = [
    { id: 'opportunities', label: 'Fırsatlar', shortLabel: 'Fırsatlar', icon: Compass },
    { id: 'favorites', label: 'Favorilerim', shortLabel: 'Favoriler', icon: Heart, badge: favoritesCount },
    { id: 'guide', label: "Türkiye'den Nasıl Başvurulur?", shortLabel: 'Başvuru Rehberi', icon: BookOpen },
  ];

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200/80 bg-white/95 backdrop-blur dark:border-slate-800 dark:bg-[#0B1320]/95">
      <div className="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-3 sm:px-6">
        <button
          type="button"
          onClick={() => onTabChange('opportunities')}
          className="flex items-center gap-2.5 text-left"
          aria-label="FırsatRadarı ana sayfa"
        >
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-crimson-600 text-white shadow-sm">
            <Compass className="h-5 w-5" aria-hidden="true" />
          </span>
          <span className="flex flex-col">
            <span className="text-base font-extrabold tracking-tight text-[#102033] dark:text-white sm:text-lg">
              FırsatRadarı
            </span>
            <span className="hidden text-xs font-medium text-slate-500 dark:text-slate-400 sm:block">
              Türkiye’den ücretsiz yurt dışı fırsatları
            </span>
          </span>
        </button>

        <nav className="hidden items-center gap-1 md:flex" aria-label="Ana menü">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => onTabChange(item.id)}
                className={`inline-flex items-center gap-2 rounded-lg px-3.5 py-2 text-sm font-semibold transition-colors ${
                  isActive
                    ? 'bg-[#102033] text-white dark:bg-white dark:text-[#102033]'
                    : 'text-slate-600 hover:bg-slate-100 hover:text-[#102033] dark:text-slate-300 dark:hover:bg-slate-800 dark:hover:text-white'
                }`}
              >
                <Icon className="h-4 w-4" aria-hidden="true" />
                <span>{item.label}</span>
                {typeof item.badge === 'number' && item.badge > 0 && (
                  <span
                    className={`rounded-full px-1.5 py-0.5 text-xs font-bold leading-none ${
                      isActive
                        ? 'bg-crimson-600 text-white'
                        : 'bg-crimson-50 text-crimson-600 dark:bg-rose-950 dark:text-rose-300'
                    }`}
                  >
                    {item.badge}
                  </span>
                )}
              </button>
            );
          })}
        </nav>

        <button
          type="button"
          onClick={onToggleTheme}
          className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-700 transition-colors hover:bg-slate-100 dark:border-slate-700 dark:bg-[#131F30] dark:text-slate-200 dark:hover:bg-slate-800"
          aria-label={theme === 'dark' ? 'Açık temaya geç' : 'Koyu temaya geç'}
          title={theme === 'dark' ? 'Açık tema' : 'Koyu tema'}
        >
          {theme === 'dark' ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
        </button>
      </div>

      {/* Mobil sekme çubuğu */}
      <div className="flex border-t border-slate-200/80 px-2 py-1.5 dark:border-slate-800 md:hidden">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => onTabChange(item.id)}
              className={`flex flex-1 items-center justify-center gap-1.5 rounded-lg py-2 text-xs font-semibold transition-colors ${
                isActive
                  ? 'bg-[#102033] text-white dark:bg-white dark:text-[#102033]'
                  : 'text-slate-600 dark:text-slate-300'
              }`}
            >
              <Icon className="h-3.5 w-3.5" aria-hidden="true" />
              <span>{item.shortLabel}</span>
              {typeof item.badge === 'number' && item.badge > 0 && (
                <span className="rounded-full bg-crimson-600 px-1.5 py-0.5 text-[10px] font-bold leading-none text-white">
                  {item.badge}
                </span>
              )}
            </button>
          );
        })}
      </div>
    </header>
  );
}
