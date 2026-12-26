# Fırsat Radarı — Öğretmen & Okul Projeleri Kategorisi Tasarımı

**Tarih:** 2026-12-26  
**Yaklaşım:** Hibrit Akıllı Radar (`category: "Öğretmen & Okul"` + `location_scope` + `teacher_tracks`, canlı tarayıcı + doğrulanmış dönemsel katalog)

## Amaç ve Kapsam
- Türkiye'deki öğretmenlerin (MEB ve özel okul; okul öncesi, ilkokul, ortaokul, lise, meslek lisesi) talep ettiği **yurt dışı ve yurt içi okul projelerini** tek bir **Öğretmen & Okul** kategorisinde toplamak.
- Hem **bireysel öğretmen bursları/seminerleri** (Fulbright TEA, CERN Türk Öğretmen Programı, Ulusal Ajans TCA) hem de **okul/kurum adına yürütülen projeler** (Erasmus+ KA122-SCH, KA210-SCH, KA122-VET, eTwinning/ESEP, TÜBİTAK 4006/4004/4005/2204, TEKNOFEST) şeffaf biçimde etiketlenir.

## Veri Modeli ve Tarayıcı Mimarisi
- `CATEGORIES` içine `Öğretmen & Okul`, `EDUCATION_LEVELS` içine `Öğretmen / Eğitimci`, `PROGRAM_TYPES` içine `Okul Projesi` eklendi.
- `Opportunity` şemasına geriye dönük uyumlu `teacher_tracks` (`Erasmus+ KA1/KA2`, `eTwinning & Ortaklık`, `Yurt Dışı Kurs / Burs`, `TÜBİTAK & Yurt İçi`) alanı eklendi; öğretmen ilanları için varsayılan yaş aralığı `22–65` olarak ayarlandı.
- `scraper/sources/teacher_school_projects.py` iki katmanlı çalışır:
  1. **Canlı Tarama:** Türkiye Ulusal Ajansı (`ua.gov.tr/haberler/`) okul eğitimi/TCA duyuruları ve YouthWorksHub öğretmen/eğitimci çağrıları.
  2. **Doğrulanmış Katalog:** 7 yurt dışı (Erasmus+ KA122-SCH, KA210-SCH, KA122-VET, eTwinning/ESEP, TCA, Fulbright TEA, CERN) ve 4 yurt içi (TÜBİTAK 4006, 4004/4005, 2204-A/B, TEKNOFEST) program.

## Arayüz Güncellemeleri
- `StoryRail`: Sıcak amber-zümrüt halka ve sınıf fotoğrafıyla **Okul Projeleri** hikayesi eklendi.
- `TeacherContextPanel`: Kategori seçildiğinde bilgilendirme bandı, tek tıkla **Tümü / Yurt Dışı / Yurt İçi** geçişi ve **Proje Türü** hapları gösterilir.
- `FilterBar`, `OpportunityCard`, `OpportunityModal`: Yeni kategori, `Öğretmen / Eğitimci` eğitim seviyesi, `Okul Projesi` türü ve kart/modal rozetleri entegre edildi.
