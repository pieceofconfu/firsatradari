# FırsatRadarı 🧭🇹🇷

Türkiye’deki **lise, üniversite ve yeni mezun gençler** için doğrulanmış, **%100 ücretsiz / tam fonlu** yurt dışı fırsatlarını (Erasmus+, ESC Gönüllülük, Gençlik Değişimi, Fonlu Staj, Yaz Okulu ve Uluslararası Burslar) tek bir yerde toplayan **0 maliyetli, tam otomatik ve %100 Türkçe** web platformu.

## Öne Çıkan Özellikler

- **%100 Türkçe Deneyim:** Ham İngilizce ilan metinleri yerine kural tabanlı yerelleştirme motoruyla üretilen doğal Türkçe başlıklar, özetler ve 4 bölümlü detay ekranı (*Kimler Başvurabilir?*, *Neler Ücretsiz?*, *Vize / Pasaport ve Türkiye Şartları*, *Nasıl Başvurulur?*).
- **Türkiye’ye Özel Akıllı Filtreler:** Eğitim seviyesi (`Lise`, `Üniversite`, `Yeni Mezun`), program türü, fon durumu, **vize / Yeşil Pasaport notu**, ülke, son başvuru (`Son 7 Gün`, `Bu Ay`) ve **Türkiye’ye açık / Sadece AB ayrımı**.
- **Güncel Döviz Notu:** Ücretsiz `frankfurter.app` API’si üzerinden ulaşım ve cep harçlığı limitlerinin yaklaşık TL karşılıkları.
- **Sıfır Aracı Ücreti Rehberi:** Dahili *"Türkiye’den Nasıl Başvurulur?"* sekmesi (ESC, Gönderici Kuruluş, Europass CV, Motivasyon Mektubu, Yeşil/Bordo Pasaport harç muafiyeti).
- **Günde 2 Kez Otomatik Tarama:** GitHub Actions (`cron: '0 6,18 * * *'`) ile günde 2 kez tarama, süresi dolanları temizleme, tekilleştirme ve paylaşıma hazır Instagram/Telegram/WhatsApp içerikleri (`public/data/social_feed.json`).
- **Sıfır Sunucu & Sıfır Veritabanı Maliyeti:** Statik JSON + Vite/React/Tailwind; GitHub Pages, Cloudflare Pages veya Vercel üzerinde tamamen ücretsiz çalışır.

## Canlı Taranan Kaynaklar

- **AB-İlan (Türkiye)** — Erasmus+, ESC gönüllülük, gençlik değişimi ve burs duyuruları
- **SALTO-YOUTH (Erasmus+)** — Avrupa Eğitim ve Gençlik Takvimi (çok sayfalı tarama)
- **Avrupa Gençlik Portalı (ESC)** — Avrupa Dayanışma Programı gönüllülük fırsatları
- **Türkiye Ulusal Ajansı** — Resmi Erasmus+ / ESC çağrıları
- **Küresel Gençlik ve Burs Portalları (Açık JSON REST API):** OpportunitiesForYouth, OpportunitiesCorners, OpportunityDesk, Scholars4Dev, YouthOpportunitiesHub, OYA Opportunities
- **Canlı Döviz Kuru:** `frankfurter.app` (EUR/TRY ve USD/TRY)

## Proje Yapısı

```text
firsatradari/
├── .github/workflows/
│   ├── scrape_opportunities.yml   # Günde 2 kez otomatik tarama + commit
│   └── deploy_pages.yml           # GitHub Pages otomatik yayını
├── public/data/
│   ├── opportunities.json         # Normalize ve yerelleştirilmiş fırsat verisi
│   └── social_feed.json           # Hazır Instagram / Telegram / WhatsApp metinleri
├── scraper/
│   ├── sources/                   # EYP/ESC, SALTO-YOUTH, Ulusal Ajans, YouthWorkHub, Seed
│   ├── fx.py                      # Ücretsiz EUR/TRY & USD/TRY kuru (frankfurter.app)
│   ├── localizer.py               # 0 maliyetli Türkçe yerelleştirme motoru
│   ├── normalizer.py              # Doğrulama, Türkiye uygunluğu, tarih eleme
│   ├── deduplicator.py            # URL ve içerik imzası tekilleştirme
│   ├── social_formatter.py        # Sosyal medya içerik üretici
│   ├── telegram_notifier.py       # İsteğe bağlı ücretsiz Telegram Bot gönderimi
│   ├── main.py                    # Hata toleranslı ana orkestratör
│   └── tests/                     # pytest & unittest uyumlu testler
└── web/                           # Vite + React + TypeScript + Tailwind CSS + Vitest
```

---

## Yerel Kurulum ve Çalıştırma

### 1. Python Tarayıcı & Testler

```bash
pip install -r scraper/requirements.txt

# Tüm Python testlerini çalıştır (pytest veya yerleşik unittest):
pytest scraper/tests -v
# veya
python -m unittest discover -s scraper/tests -v

# Çevrimdışı başlangıç verisini yeniden üret:
python -m scraper.main --offline

# Canlı kaynaklardan tarama yap (ağ bağlantısı ile):
python -m scraper.main
```

### 2. Web Uygulaması (`web/`) & Frontend Testleri

Node.js 18+ (tercihen 20 LTS) kurulu olmalıdır:

```bash
cd web
npm install

# Frontend birim testlerini (Vitest) çalıştır:
npm test

# Geliştirme sunucusunu başlat:
npm run dev

# Üretim derlemesi al (web/dist):
npm run build
```

---

## 0 Maliyetli Yayınlama Rehberi (Deployment)

### Adım 1: GitHub Deposu Oluşturma ve İzinler

```bash
git init
git add .
git commit -m "feat: FırsatRadarı ilk sürüm"
git branch -M main
git remote add origin https://github.com/<KULLANICI_ADIN>/firsatradari.git
git push -u origin main
```

1. GitHub deponda **Settings → Actions → General → Workflow permissions** bölümüne gir.
2. **Read and write permissions** seçeneğini işaretle ve **Save** düğmesine bas (günde 2 kez otomatik taramanın `public/data/*.json` dosyalarını commit edebilmesi için gereklidir).
3. **Actions → FırsatRadarı Otomatik Tarama** iş akışından **Run workflow** ile ilk manuel testi çalıştır.

### Adım 2 (Seçenek A): GitHub Pages ile Ücretsiz Yayın

1. GitHub deponda **Settings → Pages** bölümüne gir.
2. **Source** alanını **GitHub Actions** olarak seç.
3. `deploy_pages.yml` iş akışı `main` dalına her gönderimde (veya veri güncellendiğinde) `web/dist` klasörünü otomatik yayınlar.
   *(Not: `scrape_opportunities.yml` içindeki commit mesajından `[skip ci]` etiketini kaldırırsan, günde 2 kez yapılan veri güncellemesi doğrudan GitHub Pages'i de tetikler.)*

### Adım 2 (Seçenek B): Cloudflare Pages / Vercel ile Ücretsiz Yayın

- **Root directory:** `web`
- **Build command:** `npm run build`
- **Output directory:** `dist`
- GitHub Actions `public/data/opportunities.json` dosyasını güncellediğinde site otomatik olarak tazelenir.

### İsteğe Bağlı: Ücretsiz Telegram Kanal Bildirimi

GitHub deposunda **Settings → Secrets and variables → Actions** altına iki secret eklemen yeterlidir:
- `TELEGRAM_BOT_TOKEN`: `@BotFather` üzerinden ücretsiz oluşturulan bot anahtarı
- `TELEGRAM_CHAT_ID`: Kanalın `@kanal_adi` veya sayısal sohbet kimliği
