const MS_PER_DAY = 86_400_000;

function parseDateMidnightUTC(isoDate: string): number | null {
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(isoDate.trim());
  if (!match) return null;
  const year = Number(match[1]);
  const month = Number(match[2]);
  const day = Number(match[3]);
  const timestamp = Date.UTC(year, month - 1, day);
  return Number.isNaN(timestamp) ? null : timestamp;
}

function getTodayMidnightUTC(referenceDate: Date = new Date()): number {
  return Date.UTC(
    referenceDate.getUTCFullYear(),
    referenceDate.getUTCMonth(),
    referenceDate.getUTCDate()
  );
}

/** Son başvuru tarihine kaç gün kaldığını döner (geçmişse negatif). */
export function getDaysRemaining(
  deadlineIso: string,
  referenceDate: Date = new Date()
): number | null {
  const target = parseDateMidnightUTC(deadlineIso);
  if (target === null) return null;
  const today = getTodayMidnightUTC(referenceDate);
  return Math.round((target - today) / MS_PER_DAY);
}

/** İlanın son başvuru tarihi geçmişse true döner (bugün son gün ise aktif sayılır). */
export function isOpportunityExpired(
  deadlineIso: string,
  referenceDate: Date = new Date()
): boolean {
  const days = getDaysRemaining(deadlineIso, referenceDate);
  return days !== null && days < 0;
}

export interface CountdownBadgeInfo {
  label: string;
  urgency: 'expired' | 'urgent' | 'soon' | 'normal';
  daysRemaining: number | null;
}

/** Türkçe geri sayım etiketi ve aciliyet seviyesi üretir. */
export function formatDeadlineCountdownTR(
  deadlineIso: string,
  referenceDate: Date = new Date()
): CountdownBadgeInfo {
  const days = getDaysRemaining(deadlineIso, referenceDate);
  if (days === null) {
    return { label: 'Tarih belirtilmemiş', urgency: 'normal', daysRemaining: null };
  }
  if (days < 0) {
    return { label: 'Süresi doldu', urgency: 'expired', daysRemaining: days };
  }
  if (days === 0) {
    return { label: 'Son gün!', urgency: 'urgent', daysRemaining: 0 };
  }
  if (days === 1) {
    return { label: 'Son 1 gün', urgency: 'urgent', daysRemaining: 1 };
  }
  if (days <= 7) {
    return { label: `${days} gün kaldı`, urgency: 'urgent', daysRemaining: days };
  }
  if (days <= 30) {
    return { label: `${days} gün kaldı`, urgency: 'soon', daysRemaining: days };
  }
  return { label: `${days} gün kaldı`, urgency: 'normal', daysRemaining: days };
}

/** YYYY-MM-DD tarihini DD.MM.YYYY biçimine çevirir. */
export function formatDateTR(isoDate: string): string {
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec((isoDate || '').trim());
  if (!match) return isoDate || 'Belirtilmemiş';
  return `${match[3]}.${match[2]}.${match[1]}`;
}

/** EUR ve yaklaşık TL tutarını Türkçe para biçiminde yazar. */
export function formatEuroWithTry(eur: number | null, tryApprox: number | null): string {
  if (!eur || eur <= 0) return '';
  const eurStr = `${eur.toLocaleString('tr-TR')} EUR`;
  if (!tryApprox || tryApprox <= 0) return eurStr;
  return `${eurStr} (~${tryApprox.toLocaleString('tr-TR')} TL)`;
}
