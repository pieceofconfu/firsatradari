export interface GuideSectionItem {
  id: string;
  title: string;
  summary: string;
  bullets: string[];
  tip: string;
  officialLinks?: { label: string; url: string }[];
}

export const TURKEY_APPLICATION_GUIDE: GuideSectionItem[] = [
  {
    id: 'esc-nedir',
    title: '1. ESC (Avrupa Dayanışma Programı) ve Erasmus+ Nedir?',
    summary:
      'Türkiye, Erasmus+ ve ESC programlarında "Program Ülkesi" statüsündedir. Bu sayede 18–30 yaş arasındaki Türk gençler Avrupa ülkelerinde 2 haftadan 12 aya kadar tamamen ücretsiz gönüllülük veya 5–14 günlük gençlik değişimlerine katılabilir.',
    bullets: [
      'Konaklama, yemek, gidiş-dönüş uçak bileti (mesafe bandına göre 275€–820€), sağlık sigortası ve ESC projelerinde aylık cep harçlığı Avrupa Birliği bütçesinden karşılanır.',
      'Resmi dil sınavı (IELTS/TOEFL) veya yüksek not ortalaması şartı aranmaz; temel iletişim düzeyinde İngilizce ve motivasyon yeterlidir.',
      'Hiçbir resmi ESC veya Erasmus+ projesi senden "kayıt ücreti", "danışmanlık bedeli" veya "depozito" istemez.',
    ],
    tip: 'İlk kez yurt dışına çıkıyorsan 7–10 günlük Erasmus+ Gençlik Değişimi veya 2 aylık Kısa Dönem ESC projeleri harika bir başlangıçtır.',
    officialLinks: [
      { label: 'Avrupa Gençlik Portalı (Resmi ESC)', url: 'https://youth.europa.eu/solidarity_en' },
      { label: 'Türkiye Ulusal Ajansı', url: 'https://www.ua.gov.tr/' },
    ],
  },
  {
    id: 'gonderici-kurulus',
    title: '2. Gönderici Kuruluş (Sending Organization) Nasıl Ücretsiz Bulunur?',
    summary:
      'ESC gönüllülük projelerine Türkiye’den giderken seni destekleyecek, sigorta ve vize evraklarında rehberlik edecek Türkiye merkezli akredite bir "Gönderici Kuruluş" gerekir.',
    bullets: [
      'Avrupa Gençlik Portalı kuruluş veri tabanında ülke olarak "Türkiye" ve etiket olarak "Supporting (Destekleyen)" seçerek tüm akredite dernekleri görebilirsin.',
      'Gençlik dernekleri, belediyelerin gençlik merkezleri ve üniversite koordinatörlükleri bu desteği AB hibesiyle tamamen ücretsiz verir.',
      'İlana başvururken henüz bir gönderici kuruluşun yoksa "Kabul sonrası Türkiye’den akredite bir dernek ile eşleşeceğim" notunu düşmen çoğu projede kabul edilir.',
    ],
    tip: 'Kabul almadan önce 2–3 aktif Türk gençlik derneğine e-posta atıp gönderici kuruluş olmayı kabul edip etmediklerini sorarak zaman kazan.',
    officialLinks: [
      {
        label: 'Akredite Türk Gönderici Kuruluşlar Listesi',
        url: 'https://youth.europa.eu/volunteering/organisations_en',
      },
    ],
  },
  {
    id: 'europass-cv-motivasyon',
    title: '3. Europass CV ve Etkili Motivasyon Mektubu Hazırlama',
    summary:
      'Avrupa projelerinde süslü tasarımlardan çok okunabilir, sade bir Europass CV ve projeye özel yazılmış samimi bir motivasyon mektubu fark yaratır.',
    bullets: [
      'Europass resmi sitesinden ücretsiz ve 1–2 sayfayı geçmeyen İngilizce CV oluştur; gönüllülük, kulüp faaliyetleri ve hobilerini mutlaka ekle.',
      'Kopyala-yapıştır motivasyon mektubu gönderme: "Neden bu proje?", "Bu temaya ne katabilirim?" ve "Döndüğümde Türkiye’de ne paylaşacağım?" sorularını 3 kısa paragrafta yanıtla.',
      'İngilizcen mükemmel olmak zorunda değil; açık, dürüst ve hevesli bir dil, kusursuz ama soğuk bir metinden her zaman daha çok seçilir.',
    ],
    tip: 'Dosyalarını "Ad_Soyad_CV.pdf" ve "Ad_Soyad_Motivation_Letter.pdf" şeklinde temiz adlandır.',
    officialLinks: [
      { label: 'Ücretsiz Resmi Europass CV Oluşturucu', url: 'https://europa.eu/europass/en' },
    ],
  },
  {
    id: 'pasaport-vize',
    title: '4. Yeşil ve Bordo Pasaport + Vize Süreci (Harç Muafiyeti)',
    summary:
      'Türkiye’den başvuran öğrencilerin en çok çekindiği konu pasaport ve vizedir; ancak öğrenci harç muafiyeti ve resmi davet mektupları süreci ciddi biçimde kolaylaştırır.',
    bullets: [
      'Öğrenci Pasaportu (25 yaş altı): 25 yaşını doldurmamış aktif lise/üniversite öğrencileri Bordo Pasaport için pasaport harcı ödemez, yalnızca defter bedeli öder.',
      'Yeşil (Hususi) Pasaport: 90 güne kadar olan kısa dönem Erasmus+ değişimleri, yaz okulları ve kısa dönem ESC projelerinde Schengen ülkelerine vizesiz giriş avantajı sağlar.',
      'Bordo Pasaport ile Vize: Uzun dönem ESC ve burslarda ev sahibi kurum resmi davet/sponsorluk mektubu gönderir; ESC projelerinde vize ücreti ve oturum izni masrafları proje bütçesinden iade edilir.',
    ],
    tip: 'Bordo pasaportun varsa vize randevusu sürelerini göz önüne alarak proje başlangıcından en az 2–3 ay önce açılan ilanlara öncelik ver.',
  },
  {
    id: 'dolandiricilik-uyarisi',
    title: '5. Sıfır Aracı Ücreti Kuralı — Güvenli Başvuru Kontrol Listesi',
    summary:
      'Sosyal medyada "Erasmus+ / ESC garantili yerleştirme" adı altında binlerce TL isteyen ticari acentelere karşı dikkatli ol.',
    bullets: [
      'Resmi Avrupa Birliği (Erasmus+, ESC), DAAD, CERN, GKS ve devlet bursları başvuru için hiçbir aracı ajansa ihtiyaç duymaz.',
      'Başvuru bağlantısının resmi kurum alan adında (`europa.eu`, `salto-youth.net`, `ua.gov.tr`, üniversite veya hükümet siteleri) olduğundan emin ol.',
      'FırsatRadarı’ndaki her kart seni doğrudan resmi başvuru sayfasına yönlendirir; aracısız ve ücretsizdir.',
    ],
    tip: 'Bir ilan senden "vize garantisi" veya "ön kayıt danışmanlığı" için ücret istiyorsa o resmi bir AB/kamu fırsatı değildir.',
  },
];
