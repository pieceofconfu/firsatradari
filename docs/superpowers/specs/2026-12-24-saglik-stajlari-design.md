# Fırsat Radarı — Sağlık Stajları Kategorisi Tasarımı

**Tarih:** 2026-12-24  
**Seçilen Yaklaşım:** Yaklaşım 1 — Hibrit Akıllı Radar (`category` + `location_scope` eksenleri, canlı tarayıcı + doğrulanmış dönemsel katalog)

## Amaç ve Kapsam
- Takipçilerden gelen talep doğrultusunda **Tıp, Hemşirelik/Ebelik, Eczacılık, Diş Hekimliği, FTR, Biyomedikal/Ar-Ge ve Halk Sağlığı** öğrencilerine yönelik **yurt içi ve yurt dışı** sağlık stajlarını tek bir **Sağlık** kategorisi altında toplamak.
- **Ücret politikası:** Burslu/maaşlı uluslararası ilanların (`Tam Fonlu / Ücretsiz`) yanı sıra yurt içi ücretsiz resmi hastane stajları (`Ücretsiz Resmi Staj`) ve öğrencilerin yoğun talep ettiği klinik rotasyon / değişim programları (`Ücretli Program`) şeffaf etiket ve uyarı bandıyla listelenir.

## Veri Modeli ve Tarayıcı Mimarisi
- `Opportunity` şemasına geriye dönük uyumlu 4 alan eklendi: `category` (`Genel` | `Sağlık`), `location_scope` (`Yurt Dışı` | `Yurt İçi`), `health_branches` (`list[str]`), `fee_note` (`str`).
- `FUNDING_STATUSES` içine `Ücretsiz Resmi Staj` ve `Ücretli Program`; `VISA_CATEGORIES` içine `Yurt İçi (Vize Gerekmez)` eklendi.
- `scraper/localizer.py` içine yanlış pozitif korumalı (`equipment health`, `machine health` vb. hariç) sağlık sınıflandırıcısı eklendi.
- `scraper/sources/health_internships.py` iki katmanlı çalışır:
  1. **Canlı API:** YouthWorksHub arama uç noktasından (`medical`, `pharma`, `clinical`, `biomedical`, `nursing`, `public health`) canlı ilan çeker.
  2. **Doğrulanmış Sağlık Kataloğu:** Kariyer Kapısı Ulusal Staj Programı, TÜBİTAK STAR, TÜSEB A1, Koç Üniversitesi Hastanesi, Acıbadem, WHO, TurkMSIC SCOPE/SCORE (yurt içi & yurt dışı), AMO Opportunities ve Work the World.

## Arayüz Güncellemeleri (Mevcut Tasarım Çerçevesi + Taste-Skill)
- `StoryRail`: Gerçek Unsplash sağlık fotoğrafı ve medteal-cobalt halka ile **Sağlık Stajı** hikayesi eklendi.
- `HealthContextPanel`: Sağlık kategorisi seçildiğinde hemen üstte **ücretli ilan uyarı bandı**, tek tıkla **Tümü / Yurt İçi / Yurt Dışı** geçişi, **Sağlık Branşı** seçicisi ve **Ücret Durumu** hapları görünür.
- `OpportunityCard` & `OpportunityModal`: Yurt içi ilanlarda vize/EUR yerine yurt içi staj ve SGK şartları; ücretli ilanlarda ise turuncu **Ücretli Program** rozeti ve detaylı `fee_note` kutusu gösterilir.
