import { describe, expect, it } from 'vitest';
import { resolveInitialTheme } from '../hooks/useTheme';

describe('useTheme — varsayılan tema seçimi', () => {
  it('kayıtlı tercih yoksa varsayılan olarak aydınlık tema döner', () => {
    expect(resolveInitialTheme(null)).toBe('light');
    expect(resolveInitialTheme('')).toBe('light');
    expect(resolveInitialTheme('invalid')).toBe('light');
  });

  it('kullanıcı açıkça koyu tema seçtiyse dark döner', () => {
    expect(resolveInitialTheme('dark')).toBe('dark');
    expect(resolveInitialTheme('light')).toBe('light');
  });
});
