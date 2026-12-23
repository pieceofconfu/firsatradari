<p align="center">
  <img src="public/brand/logo-full.png" alt="Fırsat Radarı — Öğrenci Yurtdışı Fırsatları" width="440" />
</p>

# Fırsat Radarı 🧭🇹🇷

**Canlı Uygulama:** [https://firsatradari.pieceofconfu.workers.dev](https://firsatradari.pieceofconfu.workers.dev)

Türkiye’deki **lise, üniversite ve yeni mezun gençler** için yurt dışındaki doğrulanmış, **tam fonlu / ücretsiz** Erasmus+, ESC gönüllülük, gençlik değişimi, fonlu staj, yaz okulu ve uluslararası burs fırsatlarını tek yerde toplayan **%100 Türkçe, sıfır maliyetli ve tam otomatik** web platformu.

---

## Uygulama İçi Ekran Görüntüleri

### Ana Sayfa, Canlı Döviz Kuru ve Hızlı Kategoriler
<p align="center">
  <img src="docs/screenshots/home.png" alt="Fırsat Radarı — Ana Sayfa ve Hızlı Kategoriler" width="900" />
</p>

### Türkiye'ye Özel Detaylı Filtreler ve Fırsat Kartları
<p align="center">
  <img src="docs/screenshots/filters-and-cards.png" alt="Fırsat Radarı — Detaylı Filtreler ve Fırsat Kartları" width="900" />
</p>

### Türkçe Fırsat Detay Penceresi ve Tek Tıkla Paylaşım
<p align="center">
  <img src="docs/screenshots/detail-modal.png" alt="Fırsat Radarı — Fırsat Detay Penceresi" width="900" />
</p>

---
## Neler Sunar?

- **Geniş Canlı Kaynak Ağı (300+ Aktif Fırsat):**
  - **YouthWorksHub (`youthworkshub.org`):** `eligibleCountry=Türkiye` filtresiyle Erasmus+, ESC gönüllülük, staj, burs ve fellowship ilanları (gerçek kapak fotoğraflarıyla).
  - **SALTO-YOUTH (Erasmus+):** Çok sayfalı Avrupa Eğitim ve Gençlik Takvimi.
  - **AB-İlan (Türkiye):** Türkiye’ye açık güncel Erasmus+, ESC ve burs duyuruları.
  - **Küresel Gençlik & Burs Portalları:** OpportunitiesCorners, Scholars4Dev, OpportunitiesForYouth, OpportunityDesk, YouthOpportunitiesHub, OYA Opportunities.
- **%100 Türkçe Deneyim ve Türkiye’ye Özel Filtreler:**
  - Eğitim seviyesi (`Lise`, `Üniversite`, `Yeni Mezun`), program türü, fon durumu, **Vize / Yeşil Pasaport uyumu**, ülke, son başvuru (`Son 7 Gün`, `Bu Ay`) ve **Türkiye’ye açık / bölge kısıtlı** ayrımı.
  - Her kartta gerçek kapak fotoğrafı, son başvuru geri sayımı, ücretsiz kalem rozetleri (`Konaklama`, `Ulaşım`, `Yemek`, `Cep Harçlığı`) ve tek tıkla favoriye ekleme (`localStorage`, üyelik gerektirmez).
  - Detay penceresinde 4 sade Türkçe bölüm: *Kimler Başvurabilir?*, *Neler Ücretsiz?*, *Vize / Pasaport ve Türkiye Şartları*, *Nasıl Başvurulur?* + tek tıkla **WhatsApp / Telegram'da Paylaş**.
- **Canlı Döviz Kuru:** `frankfurter.app` üzerinden günlük **EUR/TRY** ve **USD/TRY** kuru otomatik çekilerek ulaşım/harçlık limitlerinin yaklaşık TL karşılıkları gösterilir.
- **Sıfır Aracı Ücreti Rehberi:** Dahili *"Türkiye’den Nasıl Başvurulur?"* sekmesi (ESC, Gönderici Kuruluş, Europass CV, Motivasyon Mektubu, Yeşil/Bordo Pasaport harç muafiyeti).
- **Sıfır Maliyetli Otomasyon ve Yayın Mimarisi:**
  - **GitHub Actions** ([scrape_opportunities.yml](.github/workflows/scrape_opportunities.yml)) günde 2 kez (09:00 ve 21:00 TSİ) çalışır; süresi dolanları siler, tekilleştirir, Türkçeleştirir ve `public/data/opportunities.json` ile hazır sosyal medya akışı `public/data/social_feed.json` dosyalarını günceller.
  - **Cloudflare Workers + Workers Static Assets** ([worker/index.js](worker/index.js)) arayüzü kenar sunuculardan sunar ve `/data/opportunities.json` verisini GitHub'dan önbellekli olarak canlı çeker — yeni ilanlar yeniden deploy gerektirmeden otomatik yayına yansır.

---

## Proje Yapısı

```text
firsatradari/
├── .github/workflows/
│   ├── scrape_opportunities.yml   # Günde 2 kez otomatik tarama + test + commit
│   └── deploy_pages.yml           # Frontend Vitest testleri + Vite derleme artefaktı
├── public/data/
│   ├── opportunities.json         # Güncel, tekilleştirilmiş ve Türkçeleştirilmiş fırsatlar
│   └── social_feed.json           # Hazır Instagram / Telegram / WhatsApp paylaşım metinleri
├── scraper/
│   ├── sources/                   # YouthWorksHub, SALTO-YOUTH, AB-İlan, WP API'leri, EYP, UA
│   ├── fx.py                      # Günlük EUR/TRY & USD/TRY kuru (frankfurter.app)
│   ├── localizer.py               # 0 maliyetli Türkçe yerelleştirme motoru
│   ├── normalizer.py              # Tarih doğrulama, Türkiye uygunluğu ve süre eleme
│   ├── deduplicator.py            # URL ve içerik imzası tekilleştirme
│   ├── social_formatter.py        # Türkçe sosyal medya paylaşım üreticisi
│   ├── telegram_notifier.py       # İsteğe bağlı ücretsiz Telegram Bot bildirimi
│   ├── main.py                    # Hata toleranslı ana orkestratör
│   └── tests/                     # pytest ve unittest uyumlu birim testleri
├── worker/
│   └── index.js                   # Cloudflare Workers Static Assets + canlı JSON önbellek katmanı
└── web/                           # Vite + React + TypeScript + Tailwind CSS + Vitest
```

---

## Yerel Kurulum ve Testler

### Python Tarayıcı ve Birim Testleri
```bash
pip install -r scraper/requirements.txt

# Birim testleri (pytest veya yerleşik unittest):
pytest scraper/tests -v
# veya
python -m unittest discover -s scraper/tests -v

# Canlı kaynakları tara ve JSON dosyalarını güncelle:
python -m scraper.main

# Çevrimdışı örnek veriyle hızlı çalışma:
python -m scraper.main --offline
```

### Web Arayüzü (`web/`) ve Frontend Testleri
*(Node.js 20 LTS gerekir)*
```bash
cd web
npm install
npm test        # Vitest birim testleri
npm run dev     # Yerel geliştirme sunucusu (http://localhost:5173)
npm run build   # Üretim derlemesi (web/dist)
```

---

## İsteğe Bağlı: Ücretsiz Telegram Kanal Bildirimi

GitHub deposunda **Settings → Secrets and variables → Actions** altına şu iki gizli anahtarı eklersen her otomatik taramada öne çıkan fırsatlar Telegram kanalına da gönderilir:
- `TELEGRAM_BOT_TOKEN` (`@BotFather` üzerinden ücretsiz alınır)
- `TELEGRAM_CHAT_ID` (`@kanal_adi` veya sohbet kimliği)
