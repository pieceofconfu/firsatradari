import { Bookmark, BookOpen, Compass, Moon, Sun } from 'lucide-react';
import { formatLiveVisitorsLabel } from '../hooks/useLiveVisitors';

export type ActiveTab = 'opportunities' | 'favorites' | 'guide';

interface HeaderProps {
  activeTab: ActiveTab;
  onTabChange: (tab: ActiveTab) => void;
  favoritesCount: number;
  onlineCount: number;
  theme: 'light' | 'dark';
  onToggleTheme: () => void;
}

export function Header({
  activeTab,
  onTabChange,
  favoritesCount,
  onlineCount,
  theme,
  onToggleTheme,
}: HeaderProps) {
  const navItems: {
    id: ActiveTab;
    label: string;
    shortLabel: string;
    icon: typeof Compass;
    badge?: number;
  }[] = [
    { id: 'opportunities', label: 'Keşfet', shortLabel: 'Keşfet', icon: Compass },
    {
      id: 'favorites',
      label: 'Kaydedilenler',
      shortLabel: 'Kayıtlı',
      icon: Bookmark,
      badge: favoritesCount,
    },
    {
      id: 'guide',
      label: 'Başvuru Rehberi',
      shortLabel: 'Rehber',
      icon: BookOpen,
    },
  ];

  return (
    <header className="sticky top-0 z-30 border-b border-[#EAECEF] bg-white/95 backdrop-blur-md dark:border-[#1E2D45] dark:bg-[#0B111E]/95">
      <div className="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-2.5 sm:px-6">
        {/* Yuvarlak profil logosu + iki renkli marka adı + by Erim ONAY */}
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={() => onTabChange('opportunities')}
            className="group relative flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-gradient-to-tr from-[#E11D2E] via-[#F59E0B] to-[#1B64F2] p-[2px] shadow-sm transition-transform duration-200 hover:scale-105 active:scale-[0.97]"
            aria-label="Fırsat Radarı ana sayfa"
          >
            <span className="flex h-full w-full items-center justify-center overflow-hidden rounded-full bg-white p-[1.5px]">
              <img
                src="./brand/logo-circle.png"
                alt="Fırsat Radarı logosu"
                className="h-full w-full rounded-full object-cover"
              />
            </span>
          </button>

          <div className="flex flex-col leading-none">
            <button
              type="button"
              onClick={() => onTabChange('opportunities')}
              className="text-left text-[17px] font-extrabold tracking-tight transition-opacity hover:opacity-85 sm:text-lg"
            >
              <span className="text-navy-900 dark:text-white">Fırsat</span>{' '}
              <span className="text-cobalt-600 dark:text-blue-400">Radarı</span>
            </button>
            <a
              href="https://pieceofconfu.github.io/"
              target="_blank"
              rel="noopener noreferrer"
              className="mt-0.5 text-[11px] font-semibold tracking-tight text-slate-500 transition-colors hover:text-cobalt-600 dark:text-slate-400 dark:hover:text-blue-400"
            >
              by Erim ONAY
            </a>
          </div>
        </div>

        {/* Masaüstü sekmeler */}
        <nav className="hidden items-center gap-1 md:flex" aria-label="Ana menü">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => onTabChange(item.id)}
                className={`inline-flex items-center gap-2 rounded-full px-4 py-2 text-sm font-semibold transition-all active:scale-[0.98] ${
                  isActive
                    ? 'bg-navy-900 text-white shadow-sm dark:bg-white dark:text-navy-900'
                    : 'text-slate-600 hover:bg-slate-100 hover:text-navy-900 dark:text-slate-300 dark:hover:bg-slate-800/80 dark:hover:text-white'
                }`}
              >
                <Icon className="h-4 w-4" aria-hidden="true" />
                <span>{item.label}</span>
                {typeof item.badge === 'number' && item.badge > 0 && (
                  <span
                    className={`rounded-full px-1.5 py-0.5 text-[11px] font-bold leading-none ${
                      isActive
                        ? 'bg-crimson-600 text-white'
                        : 'bg-cobalt-50 text-cobalt-600 dark:bg-blue-950 dark:text-blue-300'
                    }`}
                  >
                    {item.badge}
                  </span>
                )}
              </button>
            );
          })}
        </nav>

        {/* Sağ alan: Canlı ziyaretçi göstergesi + tema düğmesi */}
        <div className="flex items-center gap-2">
          <div
            className="inline-flex items-center gap-2 rounded-full border border-emerald-200/80 bg-emerald-50/80 px-3 py-1.5 text-xs font-bold text-emerald-800 dark:border-emerald-900/70 dark:bg-emerald-950/50 dark:text-emerald-300"
            title="Şu an sitede aktif olan canlı ziyaretçi sayısı"
            aria-live="polite"
          >
            <span className="relative flex h-2.5 w-2.5 shrink-0" aria-hidden="true">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-75" />
              <span className="relative inline-flex h-2.5 w-2.5 rounded-full bg-emerald-500" />
            </span>
            <span className="whitespace-nowrap">{formatLiveVisitorsLabel(onlineCount)}</span>
          </div>

          <button
            type="button"
            onClick={onToggleTheme}
            className="inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-[#EAECEF] bg-[#FAFAFA] text-navy-900 transition-all hover:border-cobalt-600 hover:text-cobalt-600 active:scale-95 dark:border-[#1E2D45] dark:bg-[#111B2E] dark:text-slate-200 dark:hover:border-blue-400"
            aria-label={theme === 'dark' ? 'Aydınlık temaya geç' : 'Koyu temaya geç'}
            title={theme === 'dark' ? 'Aydınlık tema' : 'Koyu tema'}
          >
            {theme === 'dark' ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
          </button>
        </div>
      </div>

      {/* Mobil alt sekme çubuğu */}
      <div className="flex border-t border-[#EAECEF] px-3 py-1.5 dark:border-[#1E2D45] md:hidden">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => onTabChange(item.id)}
              className={`flex flex-1 items-center justify-center gap-1.5 rounded-full py-2 text-xs font-semibold transition-colors ${
                isActive
                  ? 'bg-navy-900 text-white dark:bg-white dark:text-navy-900'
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
