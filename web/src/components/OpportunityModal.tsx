import { useEffect, useState } from 'react';
import {
  Check,
  Clock,
  ExternalLink,
  Heart,
  Share2,
  ShieldCheck,
  X,
} from 'lucide-react';
import type { Opportunity } from '../types/opportunity';
import { getFallbackCoverImage, resolveCoverImage } from '../utils/coverImages';
import { formatDateTR, formatDeadlineCountdownTR, formatEuroWithTry } from '../utils/dateUtils';
import { buildShareTextTR, copyToClipboard } from '../utils/shareUtils';

interface OpportunityModalProps {
  opportunity: Opportunity | null;
  isFavorite: boolean;
  onToggleFavorite: (id: string) => void;
  onClose: () => void;
}

export function OpportunityModal({
  opportunity,
  isFavorite,
  onToggleFavorite,
  onClose,
}: OpportunityModalProps) {
  const [copied, setCopied] = useState(false);
  const [imgSrc, setImgSrc] = useState('');

  useEffect(() => {
    if (!opportunity) return;
    setCopied(false);
    setImgSrc(resolveCoverImage(opportunity));

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose();
    };
    const originalOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    window.addEventListener('keydown', handleKeyDown);

    return () => {
      document.body.style.overflow = originalOverflow;
      window.removeEventListener('keydown', handleKeyDown);
    };
  }, [opportunity, onClose]);

  if (!opportunity) return null;

  const countdown = formatDeadlineCountdownTR(opportunity.deadline);
  const travelText = formatEuroWithTry(
    opportunity.travel_grant_eur,
    opportunity.travel_grant_try_approx
  );
  const pocketText = formatEuroWithTry(
    opportunity.pocket_money_eur,
    opportunity.pocket_money_try_approx
  );

  const handleShareCopy = async () => {
    const shareText = buildShareTextTR(opportunity);
    const ok = await copyToClipboard(shareText);
    if (ok) {
      setCopied(true);
      window.setTimeout(() => setCopied(false), 2500);
    }
  };

  const sections = [
    {
      title: 'Kimler Başvurabilir?',
      body: opportunity.details_tr.who_can_apply,
    },
    {
      title: 'Neler Ücretsiz?',
      body: opportunity.details_tr.whats_free,
    },
    {
      title: 'Vize / Pasaport ve Türkiye Şartları',
      body: opportunity.details_tr.visa_and_turkey_terms,
    },
    {
      title: 'Nasıl Başvurulur?',
      body: opportunity.details_tr.how_to_apply,
    },
  ];

  return (
    <div
      className="fixed inset-0 z-50 flex items-end justify-center bg-slate-950/65 p-0 backdrop-blur-sm sm:items-center sm:p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="modal-opportunity-title"
      onClick={onClose}
    >
      <div
        className="flex max-h-[92vh] w-full max-w-2xl flex-col overflow-hidden rounded-t-2xl bg-white shadow-2xl dark:border dark:border-slate-800 dark:bg-[#131F30] sm:rounded-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Kapak görseli + başlık */}
        <div className="relative h-40 w-full shrink-0 overflow-hidden bg-slate-900 sm:h-48">
          {imgSrc && (
            <img
              src={imgSrc}
              alt={opportunity.title_tr}
              onError={() => {
                const fallback = getFallbackCoverImage(opportunity);
                if (imgSrc !== fallback) setImgSrc(fallback);
              }}
              className="h-full w-full object-cover"
            />
          )}
          <div
            className="absolute inset-0 bg-gradient-to-t from-slate-950/90 via-slate-950/45 to-slate-950/30"
            aria-hidden="true"
          />

          <button
            type="button"
            onClick={onClose}
            className="absolute right-4 top-4 rounded-full bg-slate-950/65 p-2 text-white backdrop-blur-sm hover:bg-slate-900"
            aria-label="Pencereyi kapat"
          >
            <X className="h-5 w-5" />
          </button>

          <div className="absolute bottom-4 left-5 right-5 sm:left-6 sm:right-6">
            <div className="flex flex-wrap items-center gap-2 text-xs font-semibold">
              <span className="rounded-md bg-white/90 px-2.5 py-0.5 text-[#102033]">
                {opportunity.country_flag} {opportunity.city}, {opportunity.country_tr}
              </span>
              <span className="rounded-md bg-slate-900/80 px-2.5 py-0.5 text-white backdrop-blur-sm">
                {opportunity.program_type}
              </span>
              <span className="inline-flex items-center gap-1 rounded-md bg-amber-400 px-2.5 py-0.5 text-slate-950">
                <Clock className="h-3 w-3" aria-hidden="true" />
                {countdown.label} ({formatDateTR(opportunity.deadline)})
              </span>
            </div>
            <h2
              id="modal-opportunity-title"
              className="mt-2 line-clamp-2 text-lg font-extrabold leading-snug text-white sm:text-xl"
            >
              {opportunity.title_tr}
            </h2>
          </div>
        </div>

        {/* Kaydırılabilir içerik */}
        <div className="overflow-y-auto px-5 py-5 sm:px-6">
          <div className="grid grid-cols-2 gap-2.5 rounded-xl border border-slate-200/80 bg-[#F7F8FA] p-3.5 text-xs dark:border-slate-800 dark:bg-[#0B1320] sm:grid-cols-4">
            <div>
              <div className="text-slate-500 dark:text-slate-400">Yaş ve Süre</div>
              <div className="mt-0.5 font-bold text-[#102033] dark:text-white">
                {opportunity.age_label} • {opportunity.duration_tr}
              </div>
            </div>
            <div>
              <div className="text-slate-500 dark:text-slate-400">Fon Durumu</div>
              <div className="mt-0.5 font-bold text-medteal-700 dark:text-emerald-300">
                {opportunity.funding_status}
              </div>
            </div>
            <div>
              <div className="text-slate-500 dark:text-slate-400">Ulaşım Desteği</div>
              <div className="mt-0.5 font-bold text-[#102033] dark:text-white">
                {travelText || 'Çağrıda belirtilir'}
              </div>
            </div>
            <div>
              <div className="text-slate-500 dark:text-slate-400">Cep Harçlığı</div>
              <div className="mt-0.5 font-bold text-[#102033] dark:text-white">
                {pocketText ? `${pocketText} (${opportunity.pocket_money_period})` : 'Yemek & konaklama dahil'}
              </div>
            </div>
          </div>

          <div className="mt-4 flex flex-wrap items-center gap-2 text-xs">
            <span
              className={`inline-flex items-center gap-1 rounded-full px-3 py-1 font-semibold ${
                opportunity.turkey_eligible
                  ? 'bg-medteal-50 text-medteal-700 dark:bg-emerald-950/70 dark:text-emerald-300'
                  : 'bg-rose-50 text-rose-700 dark:bg-rose-950/70 dark:text-rose-300'
              }`}
            >
              <ShieldCheck className="h-3.5 w-3.5" aria-hidden="true" />
              {opportunity.eligibility_scope}
            </span>
            <span className="rounded-full bg-slate-100 px-3 py-1 font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-200">
              Vize: {opportunity.visa_category}
            </span>
            <span className="rounded-full bg-slate-100 px-3 py-1 font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-200">
              Kaynak: {opportunity.source_name}
            </span>
          </div>

          {/* 4 Standart Türkçe Bölüm */}
          <div className="mt-5 space-y-4">
            {sections.map((section) => (
              <section
                key={section.title}
                className="rounded-xl border border-slate-200/80 p-4 dark:border-slate-800"
              >
                <h3 className="text-sm font-bold text-[#102033] dark:text-white">
                  {section.title}
                </h3>
                <p className="mt-1.5 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
                  {section.body}
                </p>
              </section>
            ))}
          </div>
        </div>

        {/* Alt aksiyon çubuğu */}
        <div className="flex flex-col gap-2.5 border-t border-slate-200 bg-[#F7F8FA] px-5 py-4 dark:border-slate-800 dark:bg-[#0B1320] sm:flex-row sm:items-center sm:justify-between sm:px-6">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={handleShareCopy}
              className="inline-flex flex-1 items-center justify-center gap-2 rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm font-semibold text-[#102033] transition-colors hover:bg-slate-100 dark:border-slate-700 dark:bg-[#131F30] dark:text-slate-100 dark:hover:bg-slate-800 sm:flex-none"
            >
              {copied ? (
                <>
                  <Check className="h-4 w-4 text-medteal-700 dark:text-emerald-400" />
                  <span>Metin Kopyalandı!</span>
                </>
              ) : (
                <>
                  <Share2 className="h-4 w-4" aria-hidden="true" />
                  <span>WhatsApp / Telegram'da Paylaş</span>
                </>
              )}
            </button>

            <button
              type="button"
              onClick={() => onToggleFavorite(opportunity.id)}
              className={`inline-flex items-center justify-center gap-1.5 rounded-xl border px-3 py-2.5 text-sm font-semibold transition-colors ${
                isFavorite
                  ? 'border-crimson-100 bg-crimson-50 text-crimson-600 dark:border-rose-900 dark:bg-rose-950/60 dark:text-rose-300'
                  : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:bg-[#131F30] dark:text-slate-200 dark:hover:bg-slate-800'
              }`}
              aria-label={isFavorite ? 'Favorilerden çıkar' : 'Favorilere kaydet'}
            >
              <Heart className={`h-4 w-4 ${isFavorite ? 'fill-current' : ''}`} />
              <span className="hidden sm:inline">{isFavorite ? 'Kaydedildi' : 'Kaydet'}</span>
            </button>
          </div>

          <a
            href={opportunity.source_url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-crimson-600 px-5 py-2.5 text-sm font-bold text-white transition-colors hover:bg-crimson-700"
          >
            <span>Resmi Başvuru Sayfasına Git</span>
            <ExternalLink className="h-4 w-4" aria-hidden="true" />
          </a>
        </div>
      </div>
    </div>
  );
}
