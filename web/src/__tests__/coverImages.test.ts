import { describe, expect, it } from 'vitest';
import { getFallbackCoverImage, resolveCoverImage } from '../utils/coverImages';

describe('coverImages — fırsat kapak görseli çözümü', () => {
  it('geçerli https kaynak görseli varsa onu tercih eder', () => {
    const url = resolveCoverImage({
      image_url: 'https://api.youthworkshub.org/media/2026/12/sample.jpg',
      country_code: 'ES',
      program_type: 'ESC Gönüllülük',
    });
    expect(url).toBe('https://api.youthworkshub.org/media/2026/12/sample.jpg');
  });

  it('görsel yoksa ülke koduna göre güvenli yedek fotoğraf döner', () => {
    const url = resolveCoverImage({
      image_url: '',
      country_code: 'PT',
      program_type: 'ESC Gönüllülük',
    });
    expect(url).toContain('images.unsplash.com');
    expect(url).toBe(getFallbackCoverImage({ country_code: 'PT', program_type: 'ESC Gönüllülük' }));
  });

  it('bilinmeyen ülkede program türüne göre yedek fotoğraf döner', () => {
    const url = resolveCoverImage({
      country_code: 'XX',
      program_type: 'Burs',
    });
    expect(url).toContain('images.unsplash.com');
  });
});
