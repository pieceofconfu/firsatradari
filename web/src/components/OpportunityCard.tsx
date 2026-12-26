import { useState } from 'react';
import {
  BadgeCheck,
  Bookmark,
  Check,
  Clock,
  Heart,
  Send,
  Wallet,
} from 'lucide-react';
import type { Opportunity } from '../types/opportunity';
import { getFallbackCoverImage, resolveCoverImage } from '../utils/coverImages';
import { formatDateTR, formatDeadlineCountdownTR, formatEuroWithTry } from '../utils/dateUtils';
import { getLocationScope, getOpportunityCategory } from '../utils/filterOpportunities';
import { buildShareTextTR, copyToClipboard } from '../utils/shareUtils';

interface OpportunityCardProps {
  opportunity: Opportunity;
  isFavorite: boolean;
  onToggleFavorite: (id: string) => void;
  onSelect: (opportunity: Opportunity) => void;
  variant?: 'grid' | 'feed';
}

export function OpportunityCard({
  opportunity,
  isFavorite,
  onToggleFavorite,
  onSelect,
  variant = 'grid',
}: OpportunityCardProps) {
  const [imgSrc, setImgSrc] = useState<string>(() => resolveCoverImage(opportunity));
  const [copied, setCopied] = useState(false);
  const [showHeartBurst, setShowHeartBurst] = useState(false);

  const countdown = formatDeadlineCountdownTR(opportunity.deadline);

  const countdownStyle =
    countdown.urgency === 'urgent'
      ? 'bg-crimson-50 text-crimson-600 dark:bg-rose-950/70 dark:text-rose-300'
      : countdown.urgency === 'soon'
      ? 'bg-amber-50 text-amber-800 dark:bg-amber-950/60 dark:text-amber-300'
      : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300';

  const pocketDisplay = formatEuroWithTry(
    opportunity.pocket_money_eur,
    opportunity.pocket_money_try_approx
  );
  const travelDisplay = formatEuroWithTry(
    opportunity.travel_grant_eur,
    opportunity.travel_grant_try_approx
  );

  const locationLabel =
    opportunity.city !== 'Çeşitli Şehirler'
      ? `${opportunity.city}, ${opportunity.country_tr}`
      : opportunity.country_tr;
  const category = getOpportunityCategory(opportunity);
  const isHealth = category === 'Sağlık';
  const isEngineering = category === 'Mühendislik';
  const isTeacher = category === 'Öğretmen & Okul';
  const isDomestic = getLocationScope(opportunity) === 'Yurt İçi';
  const isPaid = opportunity.funding_status === 'Ücretli Program';

  const handleDoubleTapPhoto = () => {
    if (!isFavorite) {
      onToggleFavorite(opportunity.id);
    }
    setShowHeartBurst(true);
    window.setTimeout(() => setShowHeartBurst(false), 750);
  };

  const handleQuickShare = async () => {
    const ok = await copyToClipboard(buildShareTextTR(opportunity));
    if (ok) {
      setCopied(true);
      window.setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <article className="group flex h-full flex-col overflow-hidden rounded-2xl border border-[#EAECEF] bg-white transition-all duration-200 hover:-translate-y-0.5 hover:border-slate-300 dark:border-[#1E2D45] dark:bg-[#111B2E] dark:hover:border-slate-600">
      {/* Instagram tarzı üst gönderi başlığı */}
      <div className="flex items-center justify-between gap-2 px-4 py-3">
        <div className="flex min-w-0 items-center gap-2.5">
          <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-[#F4F6FA] text-base leading-none ring-1 ring-[#EAECEF] dark:bg-[#1B2B44] dark:ring-[#273B5B]">
            <span aria-hidden="true">{opportunity.country_flag}</span>
          </span>
          <div className="min-w-0">
            <div className="flex items-center gap-1">
              <span className="truncate text-xs font-bold text-navy-900 dark:text-white">
                {locationLabel}
              </span>
              {opportunity.turkey_eligible && (
                <BadgeCheck
                  className="h-3.5 w-3.5 shrink-0 text-cobalt-600 dark:text-blue-400"
                  aria-label="Türkiye'ye açık doğrulanmış ilan"
                />
              )}
            </div>
            <p className="truncate text-[11px] font-medium text-slate-500 dark:text-slate-400">
              {opportunity.source_name}
            </p>
          </div>
        </div>

        <span
          className={`inline-flex shrink-0 items-center gap-1 rounded-full px-2.5 py-1 text-[11px] font-bold ${countdownStyle}`}
          title={`Son başvuru: ${formatDateTR(opportunity.deadline)}`}
        >
          <Clock className="h-3 w-3" aria-hidden="true" />
          {countdown.label}
        </span>
      </div>

      {/* Tam çerçeve, yazısız temiz fotoğraf (çift tıkla kaydet) */}
      <div
        onDoubleClick={handleDoubleTapPhoto}
        className={`relative w-full cursor-pointer overflow-hidden bg-slate-100 dark:bg-slate-900 ${
          variant === 'feed' ? 'aspect-[16/10]' : 'aspect-[4/3]'
        }`}
      >
        <img
          src={imgSrc}
          alt={`${locationLabel} — ${opportunity.title_tr}`}
          loading="lazy"
          decoding="async"
          onError={() => {
            const fallback = getFallbackCoverImage(opportunity);
            if (imgSrc !== fallback) setImgSrc(fallback);
          }}
          className="h-full w-full object-cover transition-transform duration-300 ease-out group-hover:scale-[1.03]"
        />

        {showHeartBurst && (
          <div className="pointer-events-none absolute inset-0 flex items-center justify-center">
            <Heart className="animate-heart-pop h-16 w-16 fill-white text-white drop-shadow-lg" />
          </div>
        )}
      </div>

      {/* Instagram tarzı etkileşim satırı */}
      <div className="flex items-center justify-between px-4 pt-3">
        <div className="flex items-center gap-1">
          <button
            type="button"
            onClick={() => onToggleFavorite(opportunity.id)}
            className={`inline-flex h-8 w-8 items-center justify-center rounded-full transition-transform active:scale-90 ${
              isFavorite
                ? 'text-crimson-600 dark:text-rose-400'
                : 'text-navy-900 hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-slate-800'
            }`}
            aria-label={isFavorite ? 'Beğenmekten vazgeç' : 'Beğen ve kaydet'}
            aria-pressed={isFavorite}
          >
            <Heart className={`h-[19px] w-[19px] ${isFavorite ? 'fill-current' : ''}`} />
          </button>

          <button
            type="button"
            onClick={handleQuickShare}
            className="inline-flex h-8 items-center gap-1 rounded-full px-2 text-xs font-semibold text-navy-900 transition-colors hover:bg-slate-100 active:scale-95 dark:text-slate-200 dark:hover:bg-slate-800"
            aria-label="Paylaşım metnini kopyala"
            title="WhatsApp / Telegram için kopyala"
          >
            {copied ? (
              <>
                <Check className="h-4 w-4 text-medteal-700 dark:text-emerald-400" />
                <span className="text-medteal-700 dark:text-emerald-400">Kopyalandı</span>
              </>
            ) : (
              <Send className="h-[17px] w-[17px]" aria-hidden="true" />
            )}
          </button>
        </div>

        <div className="flex items-center gap-1.5">
          {isHealth && (
            <span className="rounded-full bg-medteal-50 px-2.5 py-0.5 text-[11px] font-bold text-medteal-700 dark:bg-emerald-950/70 dark:text-emerald-300">
              {isDomestic ? 'Sağlık · Yurt İçi' : 'Sağlık'}
            </span>
          )}
          {isEngineering && (
            <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-[11px] font-bold text-indigo-700 dark:bg-indigo-950/70 dark:text-indigo-300">
              Mühendislik
            </span>
          )}
          {isTeacher && (
            <span className="rounded-full bg-amber-50 px-2.5 py-0.5 text-[11px] font-bold text-amber-800 dark:bg-amber-950/70 dark:text-amber-300">
              {isDomestic ? 'Okul · Yurt İçi' : 'Öğretmen & Okul'}
            </span>
          )}
          {isPaid ? (
            <span className="rounded-full bg-amber-50 px-2.5 py-0.5 text-[11px] font-bold text-amber-800 dark:bg-amber-950/70 dark:text-amber-300">
              Ücretli Program
            </span>
          ) : (
            <span className="rounded-full bg-cobalt-50 px-2.5 py-0.5 text-[11px] font-bold text-cobalt-700 dark:bg-blue-950/70 dark:text-blue-300">
              {opportunity.program_type}
            </span>
          )}
          <button
            type="button"
            onClick={() => onToggleFavorite(opportunity.id)}
            className={`inline-flex h-8 w-8 items-center justify-center rounded-full transition-transform active:scale-90 ${
              isFavorite
                ? 'text-cobalt-600 dark:text-blue-400'
                : 'text-slate-500 hover:bg-slate-100 hover:text-navy-900 dark:text-slate-400 dark:hover:bg-slate-800'
            }`}
            aria-label={isFavorite ? 'Kaydedilenlerden çıkar' : 'Kaydet'}
          >
            <Bookmark className={`h-[18px] w-[18px] ${isFavorite ? 'fill-current' : ''}`} />
          </button>
        </div>
      </div>

      {/* Gönderi gövdesi */}
      <div className="flex flex-1 flex-col px-4 pb-4 pt-2">
        <h3 className="line-clamp-2 text-[15px] font-bold leading-snug text-navy-900 dark:text-white">
          {opportunity.title_tr}
        </h3>
        <p className="mt-1.5 line-clamp-2 text-xs leading-relaxed text-slate-600 dark:text-slate-300 sm:text-[13px]">
          {opportunity.summary_tr}
        </p>

        {/* Ücretsiz kalemler ve yaş */}
        <div className="mt-3 flex flex-wrap items-center gap-1.5">
          {opportunity.funding_badges.map((badge) => (
            <span
              key={badge}
              className="inline-flex items-center gap-1 rounded-full bg-[#F4F6FA] px-2.5 py-0.5 text-[11px] font-semibold text-navy-900 dark:bg-[#1B2B44] dark:text-slate-200"
            >
              <Check className="h-3 w-3 text-medteal-700 dark:text-emerald-400" aria-hidden="true" />
              {badge}
            </span>
          ))}
          <span className="rounded-full bg-[#F4F6FA] px-2.5 py-0.5 text-[11px] font-medium text-slate-600 dark:bg-[#1B2B44] dark:text-slate-300">
            {opportunity.age_label}
          </span>
        </div>

        {/* Bütçe & vize + CTA */}
        <div className="mt-auto pt-3.5">
          {(pocketDisplay || travelDisplay) && (
            <div className="mb-2 flex items-center gap-1.5 text-xs font-semibold text-medteal-700 dark:text-emerald-300">
              <Wallet className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
              <span className="truncate">
                {pocketDisplay
                  ? `Harçlık (${opportunity.pocket_money_period}): ${pocketDisplay}`
                  : `Ulaşım desteği: ${travelDisplay}`}
              </span>
            </div>
          )}

          <div className="mb-3 flex items-center justify-between text-[11px] font-medium text-slate-500 dark:text-slate-400">
            <span>{isDomestic ? 'Yurt İçi · Vize Gerekmez' : opportunity.visa_category}</span>
            <span>Son: {formatDateTR(opportunity.deadline)}</span>
          </div>

          <button
            type="button"
            onClick={() => onSelect(opportunity)}
            className="w-full rounded-xl bg-cobalt-600 px-4 py-2.5 text-sm font-bold text-white transition-all hover:bg-cobalt-700 active:scale-[0.98]"
          >
            Detay ve Başvur
          </button>
        </div>
      </div>
    </article>
  );
}
