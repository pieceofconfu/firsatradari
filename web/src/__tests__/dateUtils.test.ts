import { describe, expect, it } from 'vitest';
import {
  formatDateTR,
  formatDeadlineCountdownTR,
  formatEuroWithTry,
  getDaysRemaining,
  isOpportunityExpired,
} from '../utils/dateUtils';

describe('dateUtils — Türkçe tarih ve geri sayım biçimlendirme', () => {
  const refDate = new Date('2026-12-22T10:00:00Z');

  it('kalan gün sayısını doğru hesaplar', () => {
    expect(getDaysRemaining('2026-12-22', refDate)).toBe(0);
    expect(getDaysRemaining('2026-12-27', refDate)).toBe(5);
    expect(getDaysRemaining('2026-12-20', refDate)).toBe(-2);
    expect(getDaysRemaining('hatalı-tarih', refDate)).toBeNull();
  });

  it('Türkçe geri sayım etiketlerini ve aciliyet seviyelerini üretir', () => {
    expect(formatDeadlineCountdownTR('2026-12-21', refDate)).toMatchObject({
      label: 'Süresi doldu',
      urgency: 'expired',
    });
    expect(formatDeadlineCountdownTR('2026-12-22', refDate)).toMatchObject({
      label: 'Son gün!',
      urgency: 'urgent',
    });
    expect(formatDeadlineCountdownTR('2026-12-23', refDate)).toMatchObject({
      label: 'Son 1 gün',
      urgency: 'urgent',
    });
    expect(formatDeadlineCountdownTR('2026-12-27', refDate)).toMatchObject({
      label: '5 gün kaldı',
      urgency: 'urgent',
    });
    expect(formatDeadlineCountdownTR('2027-01-12', refDate)).toMatchObject({
      label: '21 gün kaldı',
      urgency: 'soon',
    });
    expect(formatDeadlineCountdownTR('2027-03-01', refDate)).toMatchObject({
      label: '69 gün kaldı',
      urgency: 'normal',
    });
  });

  it('süresi dolmuş ilanları doğru tespit eder', () => {
    expect(isOpportunityExpired('2026-12-21', refDate)).toBe(true);
    expect(isOpportunityExpired('2026-12-22', refDate)).toBe(false);
    expect(isOpportunityExpired('2026-12-23', refDate)).toBe(false);
    expect(isOpportunityExpired('hatalı-tarih', refDate)).toBe(false);
  });

  it('ISO tarihi GG.AA.YYYY biçimine çevirir', () => {
    expect(formatDateTR('2027-01-25')).toBe('25.01.2027');
    expect(formatDateTR('')).toBe('Belirtilmemiş');
  });

  it('EUR ve yaklaşık TL bilgisini biçimlendirir', () => {
    const formatted = formatEuroWithTry(500, 18750);
    expect(formatted).toContain('500 EUR');
    expect(formatted).toContain('TL');
    expect(formatEuroWithTry(null, null)).toBe('');
  });
});
