import { useMemo, useState } from 'react';
import { RefreshCw, ShieldCheck } from 'lucide-react';
import { EmptyState } from './components/EmptyState';
import { FilterBar } from './components/FilterBar';
import { GuideSection } from './components/GuideSection';
import { Header, type ActiveTab } from './components/Header';
import { OpportunityCard } from './components/OpportunityCard';
import { OpportunityModal } from './components/OpportunityModal';
import { SponsorSlot } from './components/SponsorSlot';
import { useFavorites } from './hooks/useFavorites';
import { useOpportunities } from './hooks/useOpportunities';
import { useTheme } from './hooks/useTheme';
import type { FilterState, Opportunity } from './types/opportunity';
import {
  DEFAULT_FILTERS,
  extractUniqueCountries,
  filterOpportunities,
} from './utils/filterOpportunities';

export default function App() {
  const { theme, toggleTheme } = useTheme();
  const { favoriteIds, toggleFavorite, isFavorite } = useFavorites();
  const { data, loading, error } = useOpportunities();

  const [activeTab, setActiveTab] = useState<ActiveTab>('opportunities');
  const [filters, setFilters] = useState<FilterState>(DEFAULT_FILTERS);
  const [selectedOpportunity, setSelectedOpportunity] = useState<Opportunity | null>(null);

  const allOpportunities = data?.opportunities ?? [];

  const countries = useMemo(
    () => extractUniqueCountries(allOpportunities),
    [allOpportunities]
  );

  const filteredOpportunities = useMemo(
    () => filterOpportunities(allOpportunities, filters),
    [allOpportunities, filters]
  );

  const favoriteOpportunities = useMemo(
    () => allOpportunities.filter((opp) => favoriteIds.includes(opp.id)),
    [allOpportunities, favoriteIds]
  );

  return (
    <div className="flex min-h-screen flex-col">
      <Header
        activeTab={activeTab}
        onTabChange={setActiveTab}
        favoritesCount={favoriteOpportunities.length}
        theme={theme}
        onToggleTheme={toggleTheme}
      />

      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 sm:px-6 sm:py-8">
        {/* Üst tanıtım ve güncellik şeridi */}
        {activeTab !== 'guide' && (
          <section className="mb-6 rounded-2xl border border-slate-200/90 bg-white px-5 py-6 dark:border-slate-800 dark:bg-[#131F30] sm:px-7">
            <div className="flex flex-col justify-between gap-4 lg:flex-row lg:items-end">
              <div className="max-w-2xl">
                <h1 className="text-2xl font-extrabold tracking-tight text-[#102033] dark:text-white sm:text-3xl">
                  Türkiye’den yurt dışına doğrulanmış ve ücretsiz fırsatlar
                </h1>
                <p className="mt-2 text-sm leading-relaxed text-slate-600 dark:text-slate-300 sm:text-base">
                  Lise, üniversite ve yeni mezun gençler için Erasmus+, ESC gönüllülük, gençlik
                  değişimi, fonlu staj, yaz okulu ve burs çağrıları. Üyelik yok, aracı ücreti yok.
                </p>
              </div>

              {data && (
                <div className="flex flex-wrap items-center gap-2 text-xs">
                  <span className="inline-flex items-center gap-1.5 rounded-full bg-medteal-50 px-3 py-1.5 font-bold text-medteal-700 dark:bg-emerald-950/70 dark:text-emerald-300">
                    <ShieldCheck className="h-4 w-4" aria-hidden="true" />
                    {data.meta.turkey_eligible_count} Türkiye’ye açık aktif fırsat
                  </span>
                  <span className="inline-flex items-center gap-1.5 rounded-full bg-slate-100 px-3 py-1.5 font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                    <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
                    Son tarama: {data.meta.last_updated_tsi}
                  </span>
                  <span className="rounded-full bg-slate-100 px-3 py-1.5 font-medium text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                    Referans kur: 1 EUR ≈ {data.meta.fx_rates.try_per_eur.toLocaleString('tr-TR')} TL
                  </span>
                </div>
              )}
            </div>
          </section>
        )}

        {/* Yükleme ve hata durumları */}
        {loading && activeTab !== 'guide' && (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
            {[1, 2, 3, 4, 5, 6].map((n) => (
              <div
                key={n}
                className="h-72 animate-pulse rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-[#131F30]"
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

        {/* Fırsatlar sekmesi */}
        {!loading && !error && activeTab === 'opportunities' && (
          <div className="space-y-6">
            <FilterBar
              filters={filters}
              onChange={setFilters}
              countries={countries}
              resultCount={filteredOpportunities.length}
              euOnlyCount={data?.meta.eu_only_count ?? 0}
            />

            {filteredOpportunities.length === 0 ? (
              <EmptyState mode="filter" onAction={() => setFilters(DEFAULT_FILTERS)} />
            ) : (
              <>
                <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
                  {filteredOpportunities.slice(0, 6).map((opp) => (
                    <OpportunityCard
                      key={opp.id}
                      opportunity={opp}
                      isFavorite={isFavorite(opp.id)}
                      onToggleFavorite={toggleFavorite}
                      onSelect={setSelectedOpportunity}
                    />
                  ))}
                </div>

                {filteredOpportunities.length > 6 && (
                  <>
                    <SponsorSlot slotId="liste-ortasi-etik-alan" />
                    <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
                      {filteredOpportunities.slice(6).map((opp) => (
                        <OpportunityCard
                          key={opp.id}
                          opportunity={opp}
                          isFavorite={isFavorite(opp.id)}
                          onToggleFavorite={toggleFavorite}
                          onSelect={setSelectedOpportunity}
                        />
                      ))}
                    </div>
                  </>
                )}
              </>
            )}

            <SponsorSlot slotId="liste-alti-destekci" />
          </div>
        )}

        {/* Favorilerim sekmesi */}
        {!loading && !error && activeTab === 'favorites' && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-[#102033] dark:text-white">
                Kaydettiğin Fırsatlar ({favoriteOpportunities.length})
              </h2>
              <span className="text-xs text-slate-500 dark:text-slate-400">
                Yalnızca bu tarayıcıda saklanır, üyelik gerekmez.
              </span>
            </div>

            {favoriteOpportunities.length === 0 ? (
              <EmptyState
                mode="favorites"
                onAction={() => setActiveTab('opportunities')}
              />
            ) : (
              <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
                {favoriteOpportunities.map((opp) => (
                  <OpportunityCard
                    key={opp.id}
                    opportunity={opp}
                    isFavorite={isFavorite(opp.id)}
                    onToggleFavorite={toggleFavorite}
                    onSelect={setSelectedOpportunity}
                  />
                ))}
              </div>
            )}
          </div>
        )}

        {/* Türkiye'den Nasıl Başvurulur? sekmesi */}
        {activeTab === 'guide' && (
          <div className="space-y-6">
            <GuideSection />
            <SponsorSlot slotId="rehber-alti-destekci" />
          </div>
        )}
      </main>

      <footer className="mt-10 border-t border-slate-200/80 bg-white py-6 text-xs text-slate-500 dark:border-slate-800 dark:bg-[#0B1320] dark:text-slate-400">
        <div className="mx-auto flex max-w-6xl flex-col items-start justify-between gap-2 px-4 sm:flex-row sm:items-center sm:px-6">
          <p>
            <strong>FırsatRadarı</strong> — Günde iki kez otomatik güncellenen, 0 maliyetli ve
            aracısız Türkiye gençlik fırsat platformu.
          </p>
          <p>
            Başvurular doğrudan resmi kurum sayfalarından yapılır; ücretli aracılık hizmeti sunulmaz.
          </p>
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
