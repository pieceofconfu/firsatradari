"""Turkish localization ve sözlük eşleme testleri."""

from __future__ import annotations

import unittest

from scraper.localizer import (
    build_details_tr,
    detect_education_levels,
    detect_funding_status,
    detect_program_type,
    localize_city,
    localize_duration,
    localize_funding_badges,
    localize_title,
    maybe_enrich_with_free_llm,
    resolve_country,
    resolve_visa_category,
)
from scraper.models import FxRates, RawOpportunity


class TestLocalizer(unittest.TestCase):
    def test_resolve_country_known_and_unknown(self) -> None:
        code, name_tr, flag, schengen = resolve_country("Germany")
        self.assertEqual((code, name_tr, flag, schengen), ("DE", "Almanya", "🇩🇪", True))

        code_tr, name_tr2, _, _ = resolve_country("Portekiz")
        self.assertEqual((code_tr, name_tr2), ("PT", "Portekiz"))

        code_fb, name_fb, flag_fb, _ = resolve_country("UnknownLand")
        self.assertEqual((code_fb, name_fb, flag_fb), ("EU", "Avrupa (Çeşitli Ülkeler)", "🇪🇺"))

    def test_localize_city_and_duration(self) -> None:
        self.assertEqual(localize_city("Lisbon"), "Lizbon")
        self.assertEqual(localize_city("Vienna"), "Viyana")
        self.assertEqual(localize_city(""), "Çeşitli Şehirler")

        self.assertEqual(localize_duration("6 months", "ESC Gönüllülük"), "6 Ay")
        self.assertEqual(localize_duration("2 to 4 weeks", "Yaz Okulu"), "2 – 4 Hafta")
        self.assertEqual(localize_duration("", "Gençlik Değişimi"), "7–10 Gün")

    def test_detect_program_type_and_funding(self) -> None:
        raw = RawOpportunity(
            source_name="EYP",
            source_url="https://youth.europa.eu/1",
            title="European Solidarity Corps Climate Volunteering",
            description="Fully funded accommodation, travel, food and pocket money included.",
            country="Portugal",
            city="Lisbon",
            deadline="2027-05-01",
        )
        ptype = detect_program_type(raw)
        self.assertEqual(ptype, "ESC Gönüllülük")

        badges = localize_funding_badges(raw, ptype)
        self.assertEqual(badges, ["Konaklama", "Ulaşım", "Yemek", "Cep Harçlığı"])
        self.assertEqual(detect_funding_status(raw, badges), "Tam Fonlu / Ücretsiz")

        tr_raw = RawOpportunity(
            source_name="EYP",
            source_url="https://youth.europa.eu/tr-badge",
            title="Türkçe Rozet Testi",
            description="Kısa test",
            funding_items=["Konaklama", "Ulaşım", "Yemek", "Cep Harçlığı"],
            deadline="2027-05-01",
        )
        self.assertIn("Cep Harçlığı", localize_funding_badges(tr_raw, "ESC Gönüllülük"))

        # 'UNESCO' veya 'description' içindeki 'esc' alt dizesi yanlışlıkla ESC Gönüllülük olmamalı
        unesco_raw = RawOpportunity(
            source_name="Scholars4Dev",
            source_url="https://example.org/unesco-scholarship",
            title="UNESCO Graduate Scholarship 2027",
            description="Full description of master scholarship.",
            deadline="2027-05-01",
        )
        self.assertEqual(detect_program_type(unesco_raw), "Burs")

        title_tr = localize_title(raw, "Portekiz", "Lizbon", ptype)
        self.assertIn("Portekiz", title_tr)
        self.assertIn("Gönüllülük", title_tr)
        self.assertNotIn("Volunteering", title_tr)

    def test_visa_and_education_detection_edge_cases(self) -> None:
        raw = RawOpportunity(
            source_name="Test",
            source_url="https://example.org/youth",
            title="High school youth exchange in Spain",
            description="Open for 16-20 year old students. Partial funding with participation fee.",
            country="Spain",
            deadline="2027-04-01",
            age_min=16,
            age_max=20,
        )
        levels = detect_education_levels(raw, 16, 20, "Gençlik Değişimi")
        self.assertIn("Lise", levels)

        visa_cat, green_ok, visa_paid = resolve_visa_category(raw, True, "Gençlik Değişimi")
        self.assertEqual(visa_cat, "Yeşil Pasaport Avantajlı")
        self.assertTrue(green_ok)
        self.assertFalse(visa_paid)
        self.assertEqual(detect_funding_status(raw, ["Konaklama"]), "Kısmi Destekli")

    def test_build_details_tr_contains_four_sections_and_tl_conversion(self) -> None:
        raw = RawOpportunity(
            source_name="EYP",
            source_url="https://youth.europa.eu/2",
            title="Digital Youth ESC",
            description="Volunteering project in Rome",
            country="Italy",
            city="Rome",
            deadline="2027-03-01",
        )
        fx = FxRates(try_per_eur=40.0, try_per_usd=36.0)
        details = build_details_tr(
            raw,
            country_tr="İtalya",
            city_tr="Roma",
            program_type="ESC Gönüllülük",
            age_label="18-30 yaş",
            education_levels=["Üniversite"],
            language_req="Temel İngilizce",
            turkey_eligible=True,
            funding_badges=["Konaklama", "Ulaşım", "Yemek", "Cep Harçlığı"],
            travel_grant_eur=300,
            pocket_money_eur=180,
            pocket_money_period="aylık",
            fx=fx,
            green_passport_friendly=True,
            visa_cost_covered=True,
            sending_org_required=True,
            sending_org_note="Evet gerekir",
        )
        self.assertIn("Türkiye'de ikamet eden", details.who_can_apply)
        self.assertIn("300 EUR", details.whats_free)
        self.assertIn("12.000 TL", details.whats_free)
        self.assertIn("Yeşil (Hususi) Pasaport", details.visa_and_turkey_terms)
        self.assertIn("Gönderici Kuruluş", details.how_to_apply)

    def test_optional_llm_hook_is_noop_without_env(self) -> None:
        called = False

        def dummy_enricher(text: str) -> str:
            nonlocal called
            called = True
            return text + " (enriched)"

        result = maybe_enrich_with_free_llm("Türkçe özet", enricher=dummy_enricher)
        self.assertEqual(result, "Türkçe özet")
        self.assertFalse(called)


if __name__ == "__main__":
    unittest.main()
