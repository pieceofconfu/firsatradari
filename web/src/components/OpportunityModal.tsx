import { useEffect, useState } from 'react';
import {
  AlertTriangle,
  BadgeCheck,
  Bookmark,
  Check,
  Clock,
  ExternalLink,
  Send,
  X,
} from 'lucide-react';
import type { Opportunity } from '../types/opportunity';
import { getFallbackCoverImage, resolveCoverImage } from '../utils/coverImages';
import { formatDateTR, formatDeadlineCountdownTR, formatEuroWithTry } from '../utils/dateUtils';
import { getLocationScope, getOpportunityCategory } from '../utils/filterOpportunities';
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

  const isDomestic = getLocationScope(opportunity) === 'Yurt İçi';
  const isPaid = opportunity.funding_status === 'Ücretli Program';
  const isTeacher = getOpportunityCategory(opportunity) === 'Öğretmen & Okul';

  const sections = [
    { title: 'Kimler Başvurabilir?', body: opportunity.details_tr.who_can_apply },
    {
      title: isPaid ? 'Ücret / Katılım Bedeli ve Dahil Kalemler' : 'Neler Ücretsiz?',
      body: opportunity.details_tr.whats_free,
    },
    {
      title: isDomestic
        ? isTeacher
          ? 'Yurt İçi Katılım ve Proje Şartları'
          : 'Yurt İçi Staj ve Sigorta Şartları'
        : 'Vize / Pasaport ve Türkiye Şartları',
      body: opportunity.details_tr.visa_and_turkey_terms,
    },
    { title: 'Nasıl Başvurulur?', body: opportunity.details_tr.how_to_apply },
  ];

  return (
    <div
      className="fixed inset-0 z-50 flex items-end justify-center bg-navy-950/70 p-0 backdrop-blur-sm sm:items-center sm:p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="modal-opportunity-title"
      onClick={onClose}
    >
      <div
        className="flex max-h-[92vh] w-full max-w-2xl flex-col overflow-hidden rounded-t-3xl bg-white shadow-2xl dark:border dark:border-[#1E2D45] dark:bg-[#111B2E] sm:rounded-3xl"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Üst Instagram-modal barı */}
        <div className="flex items-center justify-between border-b border-[#EAECEF] px-5 py-3.5 dark:border-[#1E2D45]">
          <div className="flex items-center gap-2.5">
            <img
              src="./brand/logo-circle.png"
              alt="Fırsat Radarı"
              className="h-8 w-8 rounded-full border border-[#EAECEF] object-cover"
            />
            <div className="leading-tight">
              <div className="flex items-center gap-1 text-xs font-bold text-navy-900 dark:text-white">
                <span>
                  {opportunity.country_flag} {opportunity.city}, {opportunity.country_tr}
                </span>
                {opportunity.turkey_eligible && (
                  <BadgeCheck className="h-3.5 w-3.5 text-cobalt-600 dark:text-blue-400" />
                )}
              </div>
              <span className="text-[11px] text-slate-500 dark:text-slate-400">
                {opportunity.source_name} · {opportunity.program_type}
              </span>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="rounded-full p-1.5 text-slate-500 transition-colors hover:bg-slate-100 hover:text-navy-900 dark:hover:bg-slate-800 dark:hover:text-white"
            aria-label="Pencereyi kapat"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Kaydırılabilir içerik */}
        <div className="overflow-y-auto">
          {/* Temiz fotoğraf */}
          <div className="aspect-[16/9] w-full overflow-hidden bg-slate-100 dark:bg-slate-900">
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
          </div>

          <div className="px-5 py-5 sm:px-6">
            <div className="flex flex-wrap items-center gap-2 text-xs font-semibold">
              <span className="inline-flex items-center gap-1 rounded-full bg-crimson-50 px-3 py-1 text-crimson-600 dark:bg-rose-950/70 dark:text-rose-300">
                <Clock className="h-3.5 w-3.5" aria-hidden="true" />
                {countdown.label} ({formatDateTR(opportunity.deadline)})
              </span>
              <span
                className={`inline-flex items-center gap-1 rounded-full px-3 py-1 ${
                  opportunity.turkey_eligible
                    ? 'bg-cobalt-50 text-cobalt-700 dark:bg-blue-950/70 dark:text-blue-300'
                    : 'bg-rose-50 text-rose-700 dark:bg-rose-950/70 dark:text-rose-300'
                }`}
              >
                {opportunity.eligibility_scope}
              </span>
              <span className="rounded-full bg-slate-100 px-3 py-1 text-slate-700 dark:bg-slate-800 dark:text-slate-200">
                {opportunity.visa_category}
              </span>
            </div>

            <h2
              id="modal-opportunity-title"
              className="mt-3 text-lg font-extrabold leading-snug text-navy-900 dark:text-white sm:text-xl"
            >
              {opportunity.title_tr}
            </h2>

            {opportunity.engineering_branches && opportunity.engineering_branches.length > 0 && (
              <div className="mt-2.5 flex flex-wrap items-center gap-1.5">
                {opportunity.engineering_branches.map((branch) => (
                  <span
                    key={branch}
                    className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-[11px] font-bold text-indigo-700 dark:bg-indigo-950/70 dark:text-indigo-300"
                  >
                    {branch}
                  </span>
                ))}
              </div>
            )}

            {opportunity.teacher_tracks && opportunity.teacher_tracks.length > 0 && (
              <div className="mt-2.5 flex flex-wrap items-center gap-1.5">
                {opportunity.teacher_tracks.map((track) => (
                  <span
                    key={track}
                    className="rounded-full bg-amber-50 px-2.5 py-0.5 text-[11px] font-bold text-amber-800 dark:bg-amber-950/70 dark:text-amber-300"
                  >
                    {track}
                  </span>
                ))}
              </div>
            )}

            {opportunity.fee_note && (
              <div className="mt-3 flex items-start gap-2.5 rounded-2xl border border-amber-200 bg-amber-50 p-3.5 text-xs leading-relaxed text-amber-900 dark:border-amber-800/70 dark:bg-amber-950/40 dark:text-amber-200">
                <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600 dark:text-amber-400" aria-hidden="true" />
                <div>
                  <span className="font-bold">Ücret / Katılım Bedeli Notu: </span>
                  {opportunity.fee_note}
                </div>
              </div>
            )}

            {/* Hızlı özet kutusu */}
            <div className="mt-4 grid grid-cols-2 gap-2.5 rounded-2xl border border-[#EAECEF] bg-[#FAFAFA] p-3.5 text-xs dark:border-[#1E2D45] dark:bg-[#0B111E] sm:grid-cols-4">
              <div>
                <div className="text-slate-500 dark:text-slate-400">Yaş ve Süre</div>
                <div className="mt-0.5 font-bold text-navy-900 dark:text-white">
                  {opportunity.age_label} · {opportunity.duration_tr}
                </div>
              </div>
              <div>
                <div className="text-slate-500 dark:text-slate-400">Fon / Ücret Durumu</div>
                <div
                  className={`mt-0.5 font-bold ${
                    isPaid
                      ? 'text-amber-700 dark:text-amber-300'
                      : 'text-medteal-700 dark:text-emerald-300'
                  }`}
                >
                  {opportunity.funding_status}
                </div>
              </div>
              <div>
                <div className="text-slate-500 dark:text-slate-400">
                  {isDomestic ? 'Konum Kapsamı' : 'Ulaşım Desteği'}
                </div>
                <div className="mt-0.5 font-bold text-navy-900 dark:text-white">
                  {isDomestic ? 'Yurt İçi (Türkiye)' : travelText || 'Çağrıda belirtilir'}
                </div>
              </div>
              <div>
                <div className="text-slate-500 dark:text-slate-400">
                  {isDomestic ? 'Vize / Evrak' : 'Cep Harçlığı'}
                </div>
                <div className="mt-0.5 font-bold text-navy-900 dark:text-white">
                  {isDomestic
                    ? 'Vize gerekmez'
                    : pocketText
                    ? `${pocketText} (${opportunity.pocket_money_period})`
                    : isPaid
                    ? 'Program paketine göre değişir'
                    : 'Yemek ve konaklama dahil'}
                </div>
              </div>
            </div>

            {/* 4 Standart Türkçe Bölüm */}
            <div className="mt-5 space-y-3.5">
              {sections.map((section) => (
                <section
                  key={section.title}
                  className="rounded-2xl border border-[#EAECEF] p-4 dark:border-[#1E2D45]"
                >
                  <h3 className="text-sm font-bold text-navy-900 dark:text-white">
                    {section.title}
                  </h3>
                  <p className="mt-1.5 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
                    {section.body}
                  </p>
                </section>
              ))}
            </div>
          </div>
        </div>

        {/* Alt aksiyon çubuğu */}
        <div className="flex flex-col gap-2.5 border-t border-[#EAECEF] bg-[#FAFAFA] px-5 py-4 dark:border-[#1E2D45] dark:bg-[#0B111E] sm:flex-row sm:items-center sm:justify-between sm:px-6">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={handleShareCopy}
              className="inline-flex flex-1 items-center justify-center gap-2 rounded-xl border border-[#DCE1EA] bg-white px-3.5 py-2.5 text-sm font-semibold text-navy-900 transition-all hover:border-cobalt-600 active:scale-[0.98] dark:border-[#1E2D45] dark:bg-[#111B2E] dark:text-slate-100 sm:flex-none"
            >
              {copied ? (
                <>
                  <Check className="h-4 w-4 text-medteal-700 dark:text-emerald-400" />
                  <span>Metin Kopyalandı!</span>
                </>
              ) : (
                <>
                  <Send className="h-4 w-4" aria-hidden="true" />
                  <span>WhatsApp / Telegram'da Paylaş</span>
                </>
              )}
            </button>

            <button
              type="button"
              onClick={() => onToggleFavorite(opportunity.id)}
              className={`inline-flex items-center justify-center gap-1.5 rounded-xl border px-3 py-2.5 text-sm font-semibold transition-all active:scale-95 ${
                isFavorite
                  ? 'border-cobalt-100 bg-cobalt-50 text-cobalt-700 dark:border-blue-900 dark:bg-blue-950/60 dark:text-blue-300'
                  : 'border-[#DCE1EA] bg-white text-slate-700 hover:bg-slate-100 dark:border-[#1E2D45] dark:bg-[#111B2E] dark:text-slate-200'
              }`}
              aria-label={isFavorite ? 'Kaydedilenlerden çıkar' : 'Kaydet'}
            >
              <Bookmark className={`h-4 w-4 ${isFavorite ? 'fill-current' : ''}`} />
              <span className="hidden sm:inline">{isFavorite ? 'Kayıtlı' : 'Kaydet'}</span>
            </button>
          </div>

          <a
            href={opportunity.source_url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-cobalt-600 px-5 py-2.5 text-sm font-bold text-white transition-all hover:bg-cobalt-700 active:scale-[0.98]"
          >
            <span>Resmi Sayfaya Git</span>
            <ExternalLink className="h-4 w-4" aria-hidden="true" />
          </a>
        </div>
      </div>
    </div>
  );
}
