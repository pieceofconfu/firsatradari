import { useState } from 'react';
import { Check, Clock, Heart, ShieldCheck, Wallet } from 'lucide-react';
import type { Opportunity } from '../types/opportunity';
import { getFallbackCoverImage, resolveCoverImage } from '../utils/coverImages';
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
  const [imgSrc, setImgSrc] = useState<string>(() => resolveCoverImage(opportunity));
  const countdown = formatDeadlineCountdownTR(opportunity.deadline);

  const countdownStyle =
    countdown.urgency === 'urgent'
      ? 'bg-crimson-600 text-white'
      : countdown.urgency === 'soon'
      ? 'bg-amber-500 text-slate-950'
      : 'bg-slate-900/80 text-white backdrop-blur-sm';

  const pocketDisplay = formatEuroWithTry(
    opportunity.pocket_money_eur,
    opportunity.pocket_money_try_approx
  );
  const travelDisplay = formatEuroWithTry(
    opportunity.travel_grant_eur,
    opportunity.travel_grant_try_approx
  );

  return (
    <article className="group flex h-full flex-col overflow-hidden rounded-2xl border border-slate-200/90 bg-white transition-all hover:border-slate-300 hover:shadow-md dark:border-slate-800 dark:bg-[#131F30] dark:hover:border-slate-700">
      {/* Kapak fotoğrafı */}
      <div className="relative h-44 w-full overflow-hidden bg-slate-200 dark:bg-slate-800">
        <img
          src={imgSrc}
          alt={`${opportunity.city}, ${opportunity.country_tr} — ${opportunity.title_tr}`}
          loading="lazy"
          decoding="async"
          onError={() => {
            const fallback = getFallbackCoverImage(opportunity);
            if (imgSrc !== fallback) setImgSrc(fallback);
          }}
          className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-[1.03]"
        />
        <div
          className="pointer-events-none absolute inset-0 bg-gradient-to-t from-slate-950/75 via-slate-950/15 to-slate-950/25"
          aria-hidden="true"
        />

        {/* Üst sol: Geri sayım */}
        <span
          className={`absolute left-3 top-3 inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-xs font-bold shadow-sm ${countdownStyle}`}
          title={`Son başvuru: ${formatDateTR(opportunity.deadline)}`}
        >
          <Clock className="h-3 w-3" aria-hidden="true" />
          {countdown.label}
        </span>

        {/* Üst sağ: Favori */}
        <button
          type="button"
          onClick={() => onToggleFavorite(opportunity.id)}
          className={`absolute right-3 top-3 inline-flex h-8 w-8 items-center justify-center rounded-full backdrop-blur-sm transition-colors ${
            isFavorite
              ? 'bg-crimson-600 text-white shadow-sm'
              : 'bg-slate-900/55 text-white hover:bg-crimson-600'
          }`}
          aria-label={isFavorite ? 'Favorilerden çıkar' : 'Favorilere kaydet'}
          aria-pressed={isFavorite}
        >
          <Heart className={`h-4 w-4 ${isFavorite ? 'fill-current' : ''}`} />
        </button>

        {/* Alt sol: Ülke + Şehir */}
        <div className="absolute bottom-3 left-3 right-3 flex items-end justify-between gap-2">
          <span className="inline-flex items-center gap-1.5 rounded-lg bg-slate-950/70 px-2.5 py-1 text-xs font-semibold text-white backdrop-blur-sm">
            <span className="text-sm leading-none" aria-hidden="true">
              {opportunity.country_flag}
            </span>
            <span className="truncate max-w-[165px]">
              {opportunity.city !== 'Çeşitli Şehirler'
                ? `${opportunity.city}, ${opportunity.country_tr}`
                : opportunity.country_tr}
            </span>
          </span>

          <span className="rounded-lg bg-white/95 px-2 py-1 text-[11px] font-bold text-[#102033] shadow-sm">
            {opportunity.program_type}
          </span>
        </div>
      </div>

      {/* Kart içeriği */}
      <div className="flex flex-1 flex-col p-4 sm:p-5">
        {/* Türkiye uygunluk ve yaş şeridi */}
        <div className="flex flex-wrap items-center gap-1.5">
          {opportunity.turkey_eligible ? (
            <span className="inline-flex items-center gap-1 rounded-md bg-medteal-50 px-2 py-0.5 text-xs font-semibold text-medteal-700 dark:bg-emerald-950/70 dark:text-emerald-300">
              <ShieldCheck className="h-3 w-3" aria-hidden="true" />
              {opportunity.eligibility_scope}
            </span>
          ) : (
            <span className="rounded-md bg-rose-50 px-2 py-0.5 text-xs font-semibold text-rose-700 dark:bg-rose-950/70 dark:text-rose-300">
              {opportunity.eligibility_scope}
            </span>
          )}
          <span className="rounded-md bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-600 dark:bg-slate-800 dark:text-slate-300">
            {opportunity.age_label}
          </span>
          <span className="rounded-md bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-600 dark:bg-slate-800 dark:text-slate-300">
            {opportunity.duration_tr}
          </span>
        </div>

        {/* Başlık ve özet */}
        <h3 className="mt-2.5 line-clamp-2 text-base font-bold leading-snug text-[#102033] dark:text-white">
          {opportunity.title_tr}
        </h3>
        <p className="mt-1.5 line-clamp-2 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
          {opportunity.summary_tr}
        </p>

        {/* Ücretsiz kalemler */}
        <div className="mt-3.5 flex flex-wrap gap-1.5">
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
        <div className="mt-auto pt-4">
          <div className="space-y-1.5 border-t border-slate-100 pt-3 text-xs text-slate-600 dark:border-slate-800 dark:text-slate-300">
            {(pocketDisplay || travelDisplay) && (
              <div className="flex items-start gap-1.5 font-medium">
                <Wallet className="mt-0.5 h-3.5 w-3.5 shrink-0 text-medteal-700 dark:text-emerald-400" aria-hidden="true" />
                <span>
                  {pocketDisplay
                    ? `Harçlık (${opportunity.pocket_money_period}): ${pocketDisplay}`
                    : `Ulaşım desteği: ${travelDisplay}`}
                </span>
              </div>
            )}
            <div className="flex items-center justify-between gap-2 text-xs text-slate-500 dark:text-slate-400">
              <span>{opportunity.visa_category}</span>
              <span>Son: {formatDateTR(opportunity.deadline)}</span>
            </div>
          </div>

          <button
            type="button"
            onClick={() => onSelect(opportunity)}
            className="mt-3.5 w-full rounded-xl bg-[#102033] px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-crimson-600 dark:bg-white dark:text-[#102033] dark:hover:bg-rose-500 dark:hover:text-white"
          >
            Detay / Başvur
          </button>
        </div>
      </div>
    </article>
  );
}
