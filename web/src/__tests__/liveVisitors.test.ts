import { describe, expect, it } from 'vitest';
import {
  formatLiveVisitorsLabel,
  normalizeOnlineCount,
} from '../hooks/useLiveVisitors';

describe('useLiveVisitors — canlı ziyaretçi sayacı yardımcıları', () => {
  it('geçersiz veya sıfır değerleri en az 1 olarak normalleştirir', () => {
    expect(normalizeOnlineCount(0)).toBe(1);
    expect(normalizeOnlineCount(-5)).toBe(1);
    expect(normalizeOnlineCount(undefined)).toBe(1);
    expect(normalizeOnlineCount(Number.NaN)).toBe(1);
    expect(normalizeOnlineCount(14.9)).toBe(14);
  });

  it('samimi Türkçe genç gezgin etiketini biçimlendirir', () => {
    expect(formatLiveVisitorsLabel(1)).toBe('1 genç gezgin!');
    expect(formatLiveVisitorsLabel(27)).toBe('27 genç gezgin!');
    expect(formatLiveVisitorsLabel(0)).toBe('1 genç gezgin!');
  });
});
