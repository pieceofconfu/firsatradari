import type { Opportunity, ProgramType } from '../types/opportunity';

/**
 * Ülke ve program türüne göre özenle seçilmiş, lisans-dostu yüksek çözünürlüklü
 * Unsplash kapak görselleri (kaynaktan gelen gerçek fotoğraf yoksa veya yüklenemezse kullanılır).
 */
const COUNTRY_PHOTOS: Record<string, string> = {
  PT: 'https://images.unsplash.com/photo-1555881400-74d7acaacd8b?auto=format&fit=crop&w=800&q=75', // Lizbon
  ES: 'https://images.unsplash.com/photo-1539037116277-4db20889f2d4?auto=format&fit=crop&w=800&q=75', // Barselona
  IT: 'https://images.unsplash.com/photo-1552832230-c0197dd311b5?auto=format&fit=crop&w=800&q=75', // İtalya
  DE: 'https://images.unsplash.com/photo-1560969184-10fe8719e047?auto=format&fit=crop&w=800&q=75', // Berlin
  FR: 'https://images.unsplash.com/photo-1502602898657-3e91760cbb34?auto=format&fit=crop&w=800&q=75', // Paris
  NL: 'https://images.unsplash.com/photo-1534351590666-13e3e96b5017?auto=format&fit=crop&w=800&q=75', // Amsterdam
  PL: 'https://images.unsplash.com/photo-1519197924294-4ba991a11128?auto=format&fit=crop&w=800&q=75', // Krakow / Polonya
  CH: 'https://images.unsplash.com/photo-1530122037265-a5f1f91d3b99?auto=format&fit=crop&w=800&q=75', // İsviçre
  BE: 'https://images.unsplash.com/photo-1559113202-c916b8e44373?auto=format&fit=crop&w=800&q=75', // Brüksel
  FI: 'https://images.unsplash.com/photo-1538332576228-eb5b4c4de6f5?auto=format&fit=crop&w=800&q=75', // Helsinki
  SE: 'https://images.unsplash.com/photo-1509356843151-3e7d96241e11?auto=format&fit=crop&w=800&q=75', // Stokholm
  DK: 'https://images.unsplash.com/photo-1513622470522-26c3c8a854bc?auto=format&fit=crop&w=800&q=75', // Kopenhag
  NO: 'https://images.unsplash.com/photo-1513519245088-0e12902e5a38?auto=format&fit=crop&w=800&q=75', // Norveç
  AT: 'https://images.unsplash.com/photo-1516550893923-42d28e5677af?auto=format&fit=crop&w=800&q=75', // Viyana
  GR: 'https://images.unsplash.com/photo-1555993539-1732b0258235?auto=format&fit=crop&w=800&q=75', // Atina
  CZ: 'https://images.unsplash.com/photo-1541849546-216549ae216d?auto=format&fit=crop&w=800&q=75', // Prag
  HU: 'https://images.unsplash.com/photo-1551867633-194f125bddfa?auto=format&fit=crop&w=800&q=75', // Budapeşte
  GB: 'https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?auto=format&fit=crop&w=800&q=75', // Londra
  US: 'https://images.unsplash.com/photo-1485738422979-f5c462d49f74?auto=format&fit=crop&w=800&q=75', // ABD
  JP: 'https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?auto=format&fit=crop&w=800&q=75', // Tokyo
  KR: 'https://images.unsplash.com/photo-1517154421773-0529f29ea451?auto=format&fit=crop&w=800&q=75', // Seul
  CA: 'https://images.unsplash.com/photo-1517935706615-2717063c2225?auto=format&fit=crop&w=800&q=75', // Toronto
  AU: 'https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9?auto=format&fit=crop&w=800&q=75', // Sidney
  SG: 'https://images.unsplash.com/photo-1525625293386-3f8f99389edd?auto=format&fit=crop&w=800&q=75', // Singapur
  MY: 'https://images.unsplash.com/photo-1596422846543-75c6fc197f07?auto=format&fit=crop&w=800&q=75', // Malezya
  TR: 'https://images.unsplash.com/photo-1524231757912-21f4fe3a7200?auto=format&fit=crop&w=800&q=75', // İstanbul / Türkiye
  GL: 'https://images.unsplash.com/photo-1522202176988-66273c2fd55f?auto=format&fit=crop&w=800&q=75', // Uluslararası gençlik
};

const HEALTH_FALLBACK_PHOTO =
  'https://images.unsplash.com/photo-1576091160550-2173dba999ef?auto=format&fit=crop&w=800&q=75';

const ENGINEERING_FALLBACK_PHOTO =
  'https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=800&q=75';

const TEACHER_FALLBACK_PHOTO =
  'https://images.unsplash.com/photo-1509062522246-3755977927d7?auto=format&fit=crop&w=800&q=75';

const PROGRAM_PHOTOS: Record<ProgramType, string> = {
  'ESC Gönüllülük':
    'https://images.unsplash.com/photo-1559027615-cd4628902d4a?auto=format&fit=crop&w=800&q=75',
  'Gençlik Değişimi':
    'https://images.unsplash.com/photo-1529156069898-49953e39b3ac?auto=format&fit=crop&w=800&q=75',
  Burs:
    'https://images.unsplash.com/photo-1541339907198-e08756dedf3f?auto=format&fit=crop&w=800&q=75',
  Staj:
    'https://images.unsplash.com/photo-1521737711867-e3b97375f902?auto=format&fit=crop&w=800&q=75',
  'Yaz Okulu':
    'https://images.unsplash.com/photo-1523240795612-9a054b0db644?auto=format&fit=crop&w=800&q=75',
  'Okul Projesi': TEACHER_FALLBACK_PHOTO,
};

export const HERO_BANNER_IMAGE =
  'https://images.unsplash.com/photo-1523580494863-6f3031224c94?auto=format&fit=crop&w=1000&q=80';

export function getFallbackCoverImage(
  opportunity: Pick<Opportunity, 'country_code' | 'program_type' | 'category'>
): string {
  if (opportunity.category === 'Sağlık') {
    return HEALTH_FALLBACK_PHOTO;
  }
  if (opportunity.category === 'Mühendislik') {
    return ENGINEERING_FALLBACK_PHOTO;
  }
  if (opportunity.category === 'Öğretmen & Okul') {
    return TEACHER_FALLBACK_PHOTO;
  }
  return COUNTRY_PHOTOS[opportunity.country_code] ?? PROGRAM_PHOTOS[opportunity.program_type];
}

export function resolveCoverImage(
  opportunity: Pick<Opportunity, 'image_url' | 'country_code' | 'program_type' | 'category'>
): string {
  const custom = (opportunity.image_url || '').trim();
  if (custom.startsWith('https://')) {
    return custom;
  }
  return getFallbackCoverImage(opportunity);
}
