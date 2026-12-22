import { Check, Clock, Heart, ShieldCheck, Wallet } from 'lucide-react';
import type { Opportunity } from '../types/opportunity';
import { formatDateTR, formatDeadlineCountdownTR, formatEuroWithTry } from '../utils/dateUtils';

interface OpportunityCardProps {
  opportunity: Opportunity;
  isFavorite: boolean;
  onToggleFavorite: (id: string) => void;
  onSelect: (opportunity: Opportunity) => void;
}

export function OpportunityCard({
  opportunity,
  isFavorite,
  onToggleFavorite,
  onSelect,
}: OpportunityCardProps) {
  const countdown = formatDeadlineCountdownTR(opportunity.deadline);

  const countdownStyle =
    countdown.urgency === 'urgent'
      ? 'bg-amber-50 text-amber-800 border-amber-200 dark:bg-amber-950/60 dark:text-amber-300 dark:border-amber-800/70'
      : countdown.urgency === 'soon'
      ? 'bg-sky-50 text-sky-800 border-sky-200 dark:bg-sky-950/60 dark:text-sky-300 dark:border-sky-800/70'
      : 'bg-slate-100 text-slate-700 border-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-700';

  const pocketDisplay = formatEuroWithTry(
    opportunity.pocket_money_eur,
    opportunity.pocket_money_try_approx
  );
  const travelDisplay = formatEuroWithTry(
    opportunity.travel_grant_eur,
    opportunity.travel_grant_try_approx
  );

  return (
    <article className="flex h-full flex-col rounded-2xl border border-slate-200/90 bg-white p-5 transition-colors hover:border-slate-300 dark:border-slate-800 dark:bg-[#131F30] dark:hover:border-slate-700">
      {/* Üst satır: Ülke + geri sayım + favori */}
      <div className="flex items-start justify-between gap-2">
        <div className="flex flex-wrap items-center gap-2">
          <span className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#102033] dark:text-slate-100">
            <span className="text-base leading-none" aria-hidden="true">
              {opportunity.country_flag}
            </span>
            <span>
              {opportunity.city}, {opportunity.country_tr}
            </span>
          </span>
        </div>

        <div className="flex items-center gap-1.5">
          <span
            className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-bold whitespace-nowrap ${countdownStyle}`}
            title={`Son başvuru: ${formatDateTR(opportunity.deadline)}`}
          >
            <Clock className="h-3 w-3" aria-hidden="true" />
            {countdown.label}
          </span>
          <button
            type="button"
            onClick={() => onToggleFavorite(opportunity.id)}
            className={`inline-flex h-8 w-8 items-center justify-center rounded-full border transition-colors ${
              isFavorite
                ? 'border-crimson-100 bg-crimson-50 text-crimson-600 dark:border-rose-900 dark:bg-rose-950/60 dark:text-rose-400'
                : 'border-slate-200 bg-white text-slate-400 hover:text-crimson-600 dark:border-slate-700 dark:bg-[#0F1929] dark:hover:text-rose-400'
            }`}
            aria-label={isFavorite ? 'Favorilerden çıkar' : 'Favorilere kaydet'}
            aria-pressed={isFavorite}
          >
            <Heart className={`h-4 w-4 ${isFavorite ? 'fill-current' : ''}`} />
          </button>
        </div>
      </div>

      {/* Program türü ve Türkiye uygunluk şeridi */}
      <div className="mt-3 flex flex-wrap items-center gap-1.5">
        <span className="rounded-md bg-slate-100 px-2 py-0.5 text-xs font-semibold text-slate-700 dark:bg-slate-800 dark:text-slate-200">
          {opportunity.program_type}
        </span>
        <span className="rounded-md bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-600 dark:bg-slate-800 dark:text-slate-300">
          {opportunity.age_label}
        </span>
        <span className="rounded-md bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-600 dark:bg-slate-800 dark:text-slate-300">
          {opportunity.duration_tr}
        </span>
        {opportunity.turkey_eligible ? (
          <span className="inline-flex items-center gap-1 rounded-md bg-medteal-50 px-2 py-0.5 text-xs font-semibold text-medteal-700 dark:bg-emerald-950/70 dark:text-emerald-300">
            <ShieldCheck className="h-3 w-3" aria-hidden="true" />
            {opportunity.eligibility_scope}
          </span>
        ) : (
          <span className="rounded-md bg-rose-50 px-2 py-0.5 text-xs font-semibold text-rose-700 dark:bg-rose-950/70 dark:text-rose-300">
            Sadece AB Vatandaşları
          </span>
        )}
      </div>

      {/* Başlık ve özet */}
      <h3 className="mt-3 text-base font-bold leading-snug text-[#102033] dark:text-white">
        {opportunity.title_tr}
      </h3>
      <p className="mt-2 line-clamp-3 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
        {opportunity.summary_tr}
      </p>

      {/* Ücretsiz kalemler (Funding Badges) */}
      <div className="mt-4 flex flex-wrap gap-1.5">
        {opportunity.funding_badges.map((badge) => (
          <span
            key={badge}
            className="inline-flex items-center gap-1 rounded-full border border-emerald-200/80 bg-emerald-50/70 px-2.5 py-0.5 text-xs font-semibold text-medteal-800 dark:border-emerald-900/70 dark:bg-emerald-950/40 dark:text-emerald-300"
          >
            <Check className="h-3 w-3" aria-hidden="true" />
            {badge}
          </span>
        ))}
      </div>

      {/* Bütçe & vize özeti */}
      <div className="mt-4 space-y-1.5 border-t border-slate-100 pt-3 text-xs text-slate-600 dark:border-slate-800 dark:text-slate-300">
        {(pocketDisplay || travelDisplay) && (
          <div className="flex items-start gap-1.5">
            <Wallet className="mt-0.5 h-3.5 w-3.5 shrink-0 text-slate-400" aria-hidden="true" />
            <span>
              {pocketDisplay
                ? `Harçlık (${opportunity.pocket_money_period}): ${pocketDisplay}`
                : `Ulaşım desteği: ${travelDisplay}`}
            </span>
          </div>
        )}
        <div className="flex items-center justify-between gap-2 text-xs text-slate-500 dark:text-slate-400">
          <span>Vize: {opportunity.visa_category}</span>
          <span>Son tarih: {formatDateTR(opportunity.deadline)}</span>
        </div>
      </div>

      {/* Aksiyon */}
      <div className="mt-4 pt-1">
        <button
          type="button"
          onClick={() => onSelect(opportunity)}
          className="w-full rounded-xl bg-[#102033] px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-crimson-600 dark:bg-white dark:text-[#102033] dark:hover:bg-rose-500 dark:hover:text-white"
        >
          Detay / Başvur
        </button>
      </div>
    </article>
  );
}
