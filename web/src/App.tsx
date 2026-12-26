import { useEffect, useMemo, useState } from 'react';
import { BadgeCheck, BookOpen, ChevronDown, Flame, RefreshCw } from 'lucide-react';
import { EmptyState } from './components/EmptyState';
import { EngineeringContextPanel } from './components/EngineeringContextPanel';
import { FilterBar, type ViewLayout } from './components/FilterBar';
import { GuideSection } from './components/GuideSection';
import { Header, type ActiveTab } from './components/Header';
import { HealthContextPanel } from './components/HealthContextPanel';
import { OpportunityCard } from './components/OpportunityCard';
import { OpportunityModal } from './components/OpportunityModal';
import { SponsorSlot } from './components/SponsorSlot';
import { StoryRail } from './components/StoryRail';
import { TeacherContextPanel } from './components/TeacherContextPanel';
import { useFavorites } from './hooks/useFavorites';
import { useLiveVisitors } from './hooks/useLiveVisitors';
import { useOpportunities } from './hooks/useOpportunities';
import { useTheme } from './hooks/useTheme';
import type {
  EngineeringBranch,
  FilterState,
  Opportunity,
  TeacherTrack,
} from './types/opportunity';
import { getDaysRemaining } from './utils/dateUtils';
import {
  DEFAULT_FILTERS,
  extractUniqueCountries,
  filterActiveOpportunities,
  filterOpportunities,
  getLocationScope,
  getOpportunityCategory,
} from './utils/filterOpportunities';

const PAGE_SIZE = 18;

export default function App() {
  const { theme, toggleTheme } = useTheme();
  const { favoriteIds, toggleFavorite, isFavorite } = useFavorites();
  const { data, loading, error } = useOpportunities();
  const onlineCount = useLiveVisitors();

  const [activeTab, setActiveTab] = useState<ActiveTab>('opportunities');
  const [filters, setFilters] = useState<FilterState>(DEFAULT_FILTERS);
  const [selectedOpportunity, setSelectedOpportunity] = useState<Opportunity | null>(null);
  const [visibleCount, setVisibleCount] = useState<number>(PAGE_SIZE);
  const [viewLayout, setViewLayout] = useState<ViewLayout>('grid');

  useEffect(() => {
    setVisibleCount(PAGE_SIZE);
  }, [filters]);

  const allOpportunities = useMemo(
    () => filterActiveOpportunities(data?.opportunities ?? []),
    [data]
  );

  const turkeyEligibleCount = useMemo(
    () => allOpportunities.filter((o) => o.turkey_eligible).length,
    [allOpportunities]
  );

  const euOnlyCount = allOpportunities.length - turkeyEligibleCount;

  const countries = useMemo(
    () => extractUniqueCountries(allOpportunities),
    [allOpportunities]
  );

  const turkeyEligibleBase = useMemo(
    () =>
      filters.turkeyOnly
        ? allOpportunities.filter((o) => o.turkey_eligible)
        : allOpportunities,
    [allOpportunities, filters.turkeyOnly]
  );

  const storyCounts = useMemo(() => {
    let engineering = 0;
    const engineeringBranches: Record<EngineeringBranch, number> = {
      'Bilgisayar / Yazılım': 0,
      'Elektrik-Elektronik': 0,
      'Endüstri / Üretim': 0,
      'Makine / Mekatronik': 0,
      'Veri / Yapay Zeka': 0,
      'Havacılık / Enerji': 0,
    };
    let health = 0;
    let healthDomestic = 0;
    let healthAbroad = 0;
    let teacher = 0;
    let teacherDomestic = 0;
    let teacherAbroad = 0;
    const teacherTracks: Record<TeacherTrack, number> = {
      'Erasmus+ KA1/KA2': 0,
      'eTwinning & Ortaklık': 0,
      'Yurt Dışı Kurs / Burs': 0,
      'TÜBİTAK & Yurt İçi': 0,
    };
    let urgent7 = 0;
    let esc = 0;
    let exchange = 0;
    let scholarship = 0;
    let internship = 0;
    let summer = 0;
    let greenPassport = 0;

    for (const opp of turkeyEligibleBase) {
      const cat = getOpportunityCategory(opp);
      if (cat === 'Mühendislik') {
        engineering += 1;
        for (const branch of opp.engineering_branches ?? []) {
          if (branch in engineeringBranches) {
            engineeringBranches[branch] += 1;
          }
        }
      }
      if (cat === 'Sağlık') {
        health += 1;
        if (getLocationScope(opp) === 'Yurt İçi') {
          healthDomestic += 1;
        } else {
          healthAbroad += 1;
        }
      }
      if (cat === 'Öğretmen & Okul') {
        teacher += 1;
        if (getLocationScope(opp) === 'Yurt İçi') {
          teacherDomestic += 1;
        } else {
          teacherAbroad += 1;
        }
        for (const track of opp.teacher_tracks ?? []) {
          if (track in teacherTracks) {
            teacherTracks[track] += 1;
          }
        }
      }
      const days = getDaysRemaining(opp.deadline);
      if (days !== null && days >= 0 && days <= 7) urgent7 += 1;
      if (opp.program_type === 'ESC Gönüllülük') esc += 1;
      if (opp.program_type === 'Gençlik Değişimi') exchange += 1;
      if (opp.program_type === 'Burs') scholarship += 1;
      if (opp.program_type === 'Staj') internship += 1;
      if (opp.program_type === 'Yaz Okulu') summer += 1;
      if (opp.visa_category === 'Yeşil Pasaport Avantajlı') greenPassport += 1;
    }

    return {
      all: turkeyEligibleBase.length,
      engineering,
      engineeringBranches,
      health,
      healthDomestic,
      healthAbroad,
      teacher,
      teacherDomestic,
      teacherAbroad,
      teacherTracks,
      urgent7,
      esc,
      exchange,
      scholarship,
      internship,
      summer,
      greenPassport,
    };
  }, [turkeyEligibleBase]);

  const filteredOpportunities = useMemo(
    () => filterOpportunities(allOpportunities, filters),
    [allOpportunities, filters]
  );

  const visibleOpportunities = useMemo(
    () => filteredOpportunities.slice(0, visibleCount),
    [filteredOpportunities, visibleCount]
  );

  const favoriteOpportunities = useMemo(
    () => allOpportunities.filter((opp) => favoriteIds.includes(opp.id)),
    [allOpportunities, favoriteIds]
  );

  const gridContainerClass =
    viewLayout === 'feed'
      ? 'mx-auto grid max-w-xl grid-cols-1 gap-6'
      : 'grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-3';

  return (
    <div className="flex min-h-screen flex-col">
      <Header
        activeTab={activeTab}
        onTabChange={setActiveTab}
        favoritesCount={favoriteOpportunities.length}
        onlineCount={onlineCount}
        theme={theme}
        onToggleTheme={toggleTheme}
      />

      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 sm:px-6 sm:py-8">
        {/* Instagram doğrulanmış profil kartı esintili marka üst alanı */}
        {activeTab === 'opportunities' && (
          <section className="animate-hero-enter mb-5 rounded-3xl border border-[#EAECEF] bg-white px-5 py-6 dark:border-[#1E2D45] dark:bg-[#111B2E] sm:px-8 sm:py-7">
            <div className="flex flex-col gap-5 sm:flex-row sm:items-center sm:gap-7">
              {/* Yuvarlak profil logosu */}
              <div className="relative h-20 w-20 shrink-0 sm:h-24 sm:w-24">
                <span className="flex h-full w-full items-center justify-center rounded-full bg-gradient-to-tr from-[#E11D2E] via-[#F59E0B] to-[#1B64F2] p-[3px] shadow-sm">
                  <span className="flex h-full w-full items-center justify-center overflow-hidden rounded-full bg-white p-[2.5px]">
                    <img
                      src="./brand/logo-circle.png"
                      alt="Fırsat Radarı profil logosu"
                      className="h-full w-full rounded-full object-cover"
                    />
                  </span>
                </span>
                <span
                  className="absolute bottom-0 right-0 flex h-7 w-7 items-center justify-center rounded-full border-2 border-white bg-cobalt-600 text-white shadow-sm dark:border-[#111B2E]"
                  title="Doğrulanmış ücretsiz fırsat platformu"
                >
                  <BadgeCheck className="h-4 w-4" aria-hidden="true" />
                </span>
              </div>

              {/* Profil başlığı, metrikler ve tek cümle bio */}
              <div className="flex-1">
                <div className="flex flex-wrap items-center gap-2.5">
                  <h1 className="text-2xl font-extrabold tracking-tight text-navy-900 dark:text-white sm:text-3xl">
                    Fırsat <span className="text-cobalt-600 dark:text-blue-400">Radarı</span>
                  </h1>
                  <span className="rounded-full bg-cobalt-50 px-2.5 py-0.5 text-xs font-bold text-cobalt-700 dark:bg-blue-950/70 dark:text-blue-300">
                    @firsatradari
                  </span>
                  {data && (
                    <span className="inline-flex items-center gap-1 text-xs font-medium text-slate-500 dark:text-slate-400">
                      <RefreshCw className="h-3 w-3" aria-hidden="true" />
                      {data.meta.last_updated_tsi}
                    </span>
                  )}
                </div>

                {/* Instagram profil sayıları */}
                {data && (
                  <div className="mt-3 flex flex-wrap items-center gap-x-6 gap-y-1.5 text-sm">
                    <div>
                      <span className="font-extrabold text-navy-900 dark:text-white">
                        {turkeyEligibleCount}
                      </span>{' '}
                      <span className="text-slate-600 dark:text-slate-400">Türkiye’ye açık ilan</span>
                    </div>
                    <div>
                      <span className="font-extrabold text-navy-900 dark:text-white">
                        1 EUR ≈ {data.meta.fx_rates.try_per_eur.toLocaleString('tr-TR')} ₺
                      </span>{' '}
                      <span className="text-slate-600 dark:text-slate-400">canlı kur</span>
                    </div>
                  </div>
                )}

                <p className="mt-2.5 max-w-2xl text-sm leading-relaxed text-slate-600 dark:text-slate-300">
                  Lise, üniversite, yeni mezun ve öğretmenler için ücretsiz Erasmus+, ESC
                  gönüllülük, gençlik değişimi, mühendislik &amp; sağlık stajları, okul projeleri,
                  yaz okulu ve burs çağrıları.
                </p>

                <div className="mt-4 flex flex-wrap items-center gap-2.5">
                  <button
                    type="button"
                    onClick={() =>
                      setFilters({ ...DEFAULT_FILTERS, deadlineRange: 'Son 7 Gün' })
                    }
                    className="inline-flex items-center gap-1.5 rounded-xl bg-cobalt-600 px-4 py-2 text-xs font-bold text-white transition-all hover:bg-cobalt-700 active:scale-[0.98] sm:text-sm"
                  >
                    <Flame className="h-4 w-4" aria-hidden="true" />
                    <span>Son 7 Gün Acil İlanlar</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => setActiveTab('guide')}
                    className="inline-flex items-center gap-1.5 rounded-xl border border-[#DCE1EA] bg-[#FAFAFA] px-4 py-2 text-xs font-bold text-navy-900 transition-all hover:border-cobalt-600 hover:text-cobalt-600 active:scale-[0.98] dark:border-[#1E2D45] dark:bg-[#0B111E] dark:text-slate-100 sm:text-sm"
                  >
                    <BookOpen className="h-4 w-4" aria-hidden="true" />
                    <span>Türkiye’den Nasıl Başvurulur?</span>
                  </button>
                </div>
              </div>
            </div>
          </section>
        )}

        {/* Yükleme ve hata durumları */}
        {loading && activeTab !== 'guide' && (
          <div className="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-3">
            {[1, 2, 3, 4, 5, 6].map((n) => (
              <div
                key={n}
                className="h-[430px] animate-pulse rounded-2xl border border-[#EAECEF] bg-white dark:border-[#1E2D45] dark:bg-[#111B2E]"
              />
            ))}
          </div>
        )}

        {error && activeTab !== 'guide' && (
          <div className="rounded-2xl border border-rose-200 bg-rose-50 p-5 text-sm text-rose-800 dark:border-rose-900 dark:bg-rose-950/50 dark:text-rose-200">
            <strong>Fırsat verisi okunamadı:</strong> {error}. Sayfayı yenileyerek tekrar
            deneyebilirsin.
          </div>
        )}

        {/* Keşfet sekmesi */}
        {!loading && !error && activeTab === 'opportunities' && (
          <div className="space-y-5">
            {/* Instagram Hikayeler / Öne Çıkanlar şeridi */}
            <StoryRail filters={filters} onChange={setFilters} counts={storyCounts} />

            {filters.category === 'Mühendislik' && (
              <EngineeringContextPanel
                filters={filters}
                onChange={setFilters}
                totalCount={storyCounts.engineering}
                branchCounts={storyCounts.engineeringBranches}
              />
            )}

            {filters.category === 'Sağlık' && (
              <HealthContextPanel
                filters={filters}
                onChange={setFilters}
                counts={{
                  total: storyCounts.health,
                  domestic: storyCounts.healthDomestic,
                  abroad: storyCounts.healthAbroad,
                }}
              />
            )}

            {filters.category === 'Öğretmen & Okul' && (
              <TeacherContextPanel
                filters={filters}
                onChange={setFilters}
                counts={{
                  total: storyCounts.teacher,
                  abroad: storyCounts.teacherAbroad,
                  domestic: storyCounts.teacherDomestic,
                }}
                trackCounts={storyCounts.teacherTracks}
              />
            )}

            <FilterBar
              filters={filters}
              onChange={setFilters}
              countries={countries}
              resultCount={filteredOpportunities.length}
              euOnlyCount={euOnlyCount}
              viewLayout={viewLayout}
              onViewLayoutChange={setViewLayout}
            />

            {filteredOpportunities.length === 0 ? (
              <EmptyState mode="filter" onAction={() => setFilters(DEFAULT_FILTERS)} />
            ) : (
              <>
                <div className={gridContainerClass}>
                  {visibleOpportunities.slice(0, 6).map((opp) => (
                    <OpportunityCard
                      key={opp.id}
                      opportunity={opp}
                      isFavorite={isFavorite(opp.id)}
                      onToggleFavorite={toggleFavorite}
                      onSelect={setSelectedOpportunity}
                      variant={viewLayout}
                    />
                  ))}
                </div>

                {visibleOpportunities.length > 6 && (
                  <>
                    <SponsorSlot slotId="liste-ortasi-etik-alan" />
                    <div className={gridContainerClass}>
                      {visibleOpportunities.slice(6).map((opp) => (
                        <OpportunityCard
                          key={opp.id}
                          opportunity={opp}
                          isFavorite={isFavorite(opp.id)}
                          onToggleFavorite={toggleFavorite}
                          onSelect={setSelectedOpportunity}
                          variant={viewLayout}
                        />
                      ))}
                    </div>
                  </>
                )}

                {visibleCount < filteredOpportunities.length && (
                  <div className="flex flex-col items-center gap-2 pt-4">
                    <button
                      type="button"
                      onClick={() => setVisibleCount((prev) => prev + PAGE_SIZE)}
                      className="inline-flex items-center gap-2 rounded-full border border-[#DCE1EA] bg-white px-7 py-3 text-sm font-bold text-navy-900 shadow-sm transition-all hover:border-cobalt-600 hover:text-cobalt-600 active:scale-[0.98] dark:border-[#1E2D45] dark:bg-[#111B2E] dark:text-white dark:hover:border-blue-400"
                    >
                      <span>
                        Daha Fazla Fırsat Yükle ({visibleOpportunities.length} /{' '}
                        {filteredOpportunities.length})
                      </span>
                      <ChevronDown className="h-4 w-4" aria-hidden="true" />
                    </button>
                  </div>
                )}
              </>
            )}

            <SponsorSlot slotId="liste-alti-destekci" />
          </div>
        )}

        {/* Kaydedilenler sekmesi */}
        {!loading && !error && activeTab === 'favorites' && (
          <div className="space-y-5">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-extrabold text-navy-900 dark:text-white">
                Kaydedilen Fırsatlar ({favoriteOpportunities.length})
              </h2>
              <span className="text-xs text-slate-500 dark:text-slate-400">
                Yalnızca bu cihazda saklanır, üyelik gerekmez.
              </span>
            </div>

            {favoriteOpportunities.length === 0 ? (
              <EmptyState
                mode="favorites"
                onAction={() => setActiveTab('opportunities')}
              />
            ) : (
              <div className={gridContainerClass}>
                {favoriteOpportunities.map((opp) => (
                  <OpportunityCard
                    key={opp.id}
                    opportunity={opp}
                    isFavorite={isFavorite(opp.id)}
                    onToggleFavorite={toggleFavorite}
                    onSelect={setSelectedOpportunity}
                    variant={viewLayout}
                  />
                ))}
              </div>
            )}
          </div>
        )}

        {/* Başvuru Rehberi sekmesi */}
        {activeTab === 'guide' && (
          <div className="space-y-6">
            <GuideSection />
            <SponsorSlot slotId="rehber-alti-destekci" />
          </div>
        )}
      </main>

      <footer className="mt-12 border-t border-[#EAECEF] bg-white py-7 text-xs text-slate-500 dark:border-[#1E2D45] dark:bg-[#0B111E] dark:text-slate-400">
        <div className="mx-auto flex max-w-6xl flex-col items-start justify-between gap-4 px-4 sm:flex-row sm:items-center sm:px-6">
          <div className="flex items-center gap-3">
            <img
              src="./brand/logo-circle.png"
              alt="Fırsat Radarı"
              className="h-8 w-8 rounded-full border border-[#EAECEF] object-cover dark:border-[#1E2D45]"
            />
            <div>
              <p>
                <strong className="text-navy-900 dark:text-white">Fırsat Radarı</strong> — Günde iki
                kez otomatik güncellenen, 0 maliyetli ve aracısız öğrenci yurtdışı fırsat platformu.
              </p>
              <p className="mt-0.5 text-[11px] text-slate-400 dark:text-slate-500">
                Başvurular doğrudan resmi kurum sayfalarından yapılır. Kapak görselleri ilgili
                kaynaklardan ve Unsplash açık arşivinden sağlanır.
              </p>
            </div>
          </div>

          <a
            href="https://pieceofconfu.github.io/"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex shrink-0 items-center gap-1.5 rounded-full border border-[#EAECEF] bg-[#FAFAFA] px-3.5 py-1.5 text-xs font-bold text-navy-900 transition-colors hover:border-cobalt-600 hover:text-cobalt-600 dark:border-[#1E2D45] dark:bg-[#111B2E] dark:text-slate-200 dark:hover:border-blue-400 dark:hover:text-blue-400"
          >
            <span className="font-medium text-slate-500 dark:text-slate-400">by</span>
            <span>Erim ONAY</span>
          </a>
        </div>
      </footer>

      <OpportunityModal
        opportunity={selectedOpportunity}
        isFavorite={selectedOpportunity ? isFavorite(selectedOpportunity.id) : false}
        onToggleFavorite={toggleFavorite}
        onClose={() => setSelectedOpportunity(null)}
      />
    </div>
  );
}
