import type { Opportunity } from '../types/opportunity';
import { formatDateTR, formatEuroWithTry } from './dateUtils';

/** WhatsApp ve Telegram'da doğrudan paylaşılacak temiz Türkçe metin üretir. */
export function buildShareTextTR(opp: Opportunity): string {
  const lines = [
    `${opp.country_flag} ${opp.title_tr}`,
    `📍 ${opp.city}, ${opp.country_tr} (${opp.duration_tr})`,
    `✅ ${opp.funding_status}: ${opp.funding_badges.join(', ')}`,
    `🎓 ${opp.age_label} • ${opp.education_levels.join(', ')}`,
    `🛂 ${opp.visa_category}`,
  ];

  const travel = formatEuroWithTry(opp.travel_grant_eur, opp.travel_grant_try_approx);
  if (travel) lines.push(`✈️ Ulaşım desteği: ${travel}`);

  const pocket = formatEuroWithTry(opp.pocket_money_eur, opp.pocket_money_try_approx);
  if (pocket) lines.push(`💶 Cep harçlığı (${opp.pocket_money_period}): ${pocket}`);

  lines.push(`📅 Son başvuru: ${formatDateTR(opp.deadline)}`);
  lines.push(`🔗 Resmi başvuru: ${opp.source_url}`);
  lines.push('— FırsatRadarı üzerinden paylaşıldı (0 TL aracı ücreti)');

  return lines.join('\n');
}

export async function copyToClipboard(text: string): Promise<boolean> {
  if (typeof navigator !== 'undefined' && navigator.clipboard?.writeText) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      // Fallback aşağıda
    }
  }

  try {
    const textarea = document.createElement('textarea');
    textarea.value = text;
    textarea.style.position = 'fixed';
    textarea.style.opacity = '0';
    document.body.appendChild(textarea);
    textarea.select();
    const ok = document.execCommand('copy');
    document.body.removeChild(textarea);
    return ok;
  } catch {
    return false;
  }
}
