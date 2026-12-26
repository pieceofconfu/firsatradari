import type { FilterState } from '../types/opportunity';
import { DEFAULT_FILTERS } from '../utils/filterOpportunities';

export interface StoryHighlight {
  id: string;
  label: string;
  image: string;
  count: number;
  ringVariant: 'brand' | 'urgent' | 'cobalt' | 'health' | 'engineering' | 'teacher';
  isActive: (filters: FilterState) => boolean;
  apply: (prev: FilterState) => FilterState;
}

interface StoryRailProps {
  filters: FilterState;
  onChange: (next: FilterState) => void;
  counts: {
    all: number;
    engineering: number;
    health: number;
    teacher: number;
    urgent7: number;
    esc: number;
    exchange: number;
    scholarship: number;
    internship: number;
    summer: number;
    greenPassport: number;
  };
}

export function StoryRail({ filters, onChange, counts }: StoryRailProps) {
  const stories: StoryHighlight[] = [
    {
      id: 'all',
      label: 'Tümü',
      image: './brand/logo-circle.png',
      count: counts.all,
      ringVariant: 'brand',
      isActive: (f) =>
        f.category === 'Tümü' &&
        f.programType === 'Tümü' &&
        f.deadlineRange === 'Tümü' &&
        f.visaCategory === 'Tümü',
      apply: () => ({ ...DEFAULT_FILTERS }),
    },
    {
      id: 'engineering',
      label: 'Teknik Staj',
      image:
        'https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=240&q=75',
      count: counts.engineering,
      ringVariant: 'engineering',
      isActive: (f) => f.category === 'Mühendislik',
      apply: (prev) => ({
        ...DEFAULT_FILTERS,
        turkeyOnly: prev.turkeyOnly,
        category: 'Mühendislik',
      }),
    },
    {
      id: 'health',
      label: 'Sağlık Stajı',
      image:
        'https://images.unsplash.com/photo-1576091160550-2173dba999ef?auto=format&fit=crop&w=240&q=75',
      count: counts.health,
      ringVariant: 'health',
      isActive: (f) => f.category === 'Sağlık',
      apply: (prev) => ({
        ...DEFAULT_FILTERS,
        turkeyOnly: prev.turkeyOnly,
        category: 'Sağlık',
      }),
    },
    {
      id: 'teacher',
      label: 'Okul Projeleri',
      image:
        'https://images.unsplash.com/photo-1509062522246-3755977927d7?auto=format&fit=crop&w=240&q=75',
      count: counts.teacher,
      ringVariant: 'teacher',
      isActive: (f) => f.category === 'Öğretmen & Okul',
      apply: (prev) => ({
        ...DEFAULT_FILTERS,
        turkeyOnly: prev.turkeyOnly,
        category: 'Öğretmen & Okul',
      }),
    },
    {
      id: 'urgent7',
      label: 'Son 7 Gün',
      image:
        'https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&w=240&q=75',
      count: counts.urgent7,
      ringVariant: 'urgent',
      isActive: (f) => f.deadlineRange === 'Son 7 Gün',
      apply: (prev) => ({
        ...DEFAULT_FILTERS,
        turkeyOnly: prev.turkeyOnly,
        deadlineRange: 'Son 7 Gün',
      }),
    },
    {
      id: 'esc',
      label: 'ESC Gönüllü',
      image:
        'https://images.unsplash.com/photo-1559027615-cd4628902d4a?auto=format&fit=crop&w=240&q=75',
      count: counts.esc,
      ringVariant: 'brand',
      isActive: (f) => f.programType === 'ESC Gönüllülük',
      apply: (prev) => ({
        ...DEFAULT_FILTERS,
        turkeyOnly: prev.turkeyOnly,
        programType: 'ESC Gönüllülük',
      }),
    },
    {
      id: 'exchange',
      label: 'Değişim',
      image:
        'https://images.unsplash.com/photo-1529156069898-49953e39b3ac?auto=format&fit=crop&w=240&q=75',
      count: counts.exchange,
      ringVariant: 'brand',
      isActive: (f) => f.programType === 'Gençlik Değişimi',
      apply: (prev) => ({
        ...DEFAULT_FILTERS,
        turkeyOnly: prev.turkeyOnly,
        programType: 'Gençlik Değişimi',
      }),
    },
    {
      id: 'scholarship',
      label: 'Tam Burs',
      image:
        'https://images.unsplash.com/photo-1541339907198-e08756dedf3f?auto=format&fit=crop&w=240&q=75',
      count: counts.scholarship,
      ringVariant: 'cobalt',
      isActive: (f) => f.programType === 'Burs',
      apply: (prev) => ({
        ...DEFAULT_FILTERS,
        turkeyOnly: prev.turkeyOnly,
        programType: 'Burs',
      }),
    },
    {
      id: 'internship',
      label: 'Fonlu Staj',
      image:
        'https://images.unsplash.com/photo-1521737711867-e3b97375f902?auto=format&fit=crop&w=240&q=75',
      count: counts.internship,
      ringVariant: 'cobalt',
      isActive: (f) => f.programType === 'Staj',
      apply: (prev) => ({
        ...DEFAULT_FILTERS,
        turkeyOnly: prev.turkeyOnly,
        programType: 'Staj',
      }),
    },
    {
      id: 'summer',
      label: 'Yaz Okulu',
      image:
        'https://images.unsplash.com/photo-1523240795612-9a054b0db644?auto=format&fit=crop&w=240&q=75',
      count: counts.summer,
      ringVariant: 'brand',
      isActive: (f) => f.programType === 'Yaz Okulu',
      apply: (prev) => ({
        ...DEFAULT_FILTERS,
        turkeyOnly: prev.turkeyOnly,
        programType: 'Yaz Okulu',
      }),
    },
    {
      id: 'greenPassport',
      label: 'Yeşil Pasaport',
      image:
        'https://images.unsplash.com/photo-1555881400-74d7acaacd8b?auto=format&fit=crop&w=240&q=75',
      count: counts.greenPassport,
      ringVariant: 'cobalt',
      isActive: (f) => f.visaCategory === 'Yeşil Pasaport Avantajlı',
      apply: (prev) => ({
        ...DEFAULT_FILTERS,
        turkeyOnly: prev.turkeyOnly,
        visaCategory: 'Yeşil Pasaport Avantajlı',
      }),
    },
  ];

  return (
    <section
      aria-label="Hızlı fırsat hikayeleri"
      className="rounded-2xl border border-[#EAECEF] bg-white px-4 py-3.5 dark:border-[#1E2D45] dark:bg-[#111B2E]"
    >
      <div className="no-scrollbar flex items-center gap-4 overflow-x-auto pb-0.5 sm:gap-5">
        {stories.map((story) => {
          const active = story.isActive(filters);
          const ringBg = active
            ? 'bg-gradient-to-tr from-[#E11D2E] via-[#F59E0B] to-[#1B64F2]'
            : story.ringVariant === 'engineering'
            ? 'bg-gradient-to-tr from-[#4F46E5] to-[#06B6D4]'
            : story.ringVariant === 'health'
            ? 'bg-gradient-to-tr from-[#0D7C66] to-[#1B64F2]'
            : story.ringVariant === 'teacher'
            ? 'bg-gradient-to-tr from-[#D97706] to-[#0D9488]'
            : story.ringVariant === 'urgent'
            ? 'bg-gradient-to-tr from-[#E11D2E] to-[#F59E0B]'
            : 'bg-slate-200 dark:bg-slate-700';

          return (
            <button
              key={story.id}
              type="button"
              onClick={() => onChange(story.apply(filters))}
              className="group flex shrink-0 flex-col items-center gap-1.5 text-center transition-transform active:scale-95"
              aria-pressed={active}
            >
              <span className="relative">
                <span
                  className={`flex h-16 w-16 items-center justify-center rounded-full p-[2.5px] transition-transform duration-200 group-hover:scale-105 ${ringBg}`}
                >
                  <span className="flex h-full w-full items-center justify-center overflow-hidden rounded-full bg-white p-[2px] dark:bg-[#111B2E]">
                    <img
                      src={story.image}
                      alt={story.label}
                      loading="lazy"
                      className="h-full w-full rounded-full object-cover"
                    />
                  </span>
                </span>
                <span
                  className={`absolute -bottom-0.5 -right-0.5 rounded-full border-2 border-white px-1.5 py-0.5 text-[10px] font-extrabold leading-none dark:border-[#111B2E] ${
                    active
                      ? 'bg-cobalt-600 text-white'
                      : 'bg-navy-900 text-white dark:bg-slate-200 dark:text-navy-900'
                  }`}
                >
                  {story.count}
                </span>
              </span>

              <span
                className={`max-w-[76px] truncate text-xs transition-colors ${
                  active
                    ? 'font-bold text-cobalt-600 dark:text-blue-400'
                    : 'font-medium text-slate-600 group-hover:text-navy-900 dark:text-slate-300 dark:group-hover:text-white'
                }`}
              >
                {story.label}
              </span>
            </button>
          );
        })}
      </div>
    </section>
  );
}
