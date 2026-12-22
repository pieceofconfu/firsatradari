"""Sosyal medya içerik üretici (Instagram, Telegram, WhatsApp) testleri."""

from __future__ import annotations

from datetime import date
import unittest

from scraper.models import FxRates, RawOpportunity
from scraper.normalizer import normalize_opportunity
from scraper.social_formatter import (
    build_social_feed,
    format_instagram_caption,
    format_telegram_message,
    format_whatsapp_message,
)


class TestSocialFormatter(unittest.TestCase):
    def setUp(self) -> None:
        fx = FxRates(try_per_eur=38.0)
        today = date(2026, 12, 22)
        self.tr_opp = normalize_opportunity(
            RawOpportunity(
                source_name="EYP",
                source_url="https://youth.europa.eu/esc-1",
                title="Lizbon Gençlik ESC",
                description="Tam fonlu gönüllülük",
                country="Portekiz",
                city="Lizbon",
                deadline="2027-01-25",
                duration="6 Ay",
                program_type_hint="ESC Gönüllülük",
                funding_items=["Konaklama", "Ulaşım", "Yemek", "Cep Harçlığı"],
                travel_grant_eur=500,
                pocket_money_eur=180,
                already_localized=True,
                turkey_eligible_override=True,
            ),
            fx=fx,
            today=today,
        )
        self.eu_opp = normalize_opportunity(
            RawOpportunity(
                source_name="EU",
                source_url="https://europa.eu/only-eu",
                title="Sadece AB Stajı",
                description="AB vatandaşlarına özel",
                country="Fransa",
                city="Paris",
                deadline="2027-01-20",
                already_localized=True,
                turkey_eligible_override=False,
            ),
            fx=fx,
            today=today,
        )
        assert self.tr_opp is not None and self.eu_opp is not None

    def test_captions_include_turkish_fields_and_formatted_date(self) -> None:
        ig = format_instagram_caption(self.tr_opp)
        self.assertIn("Lizbon Gençlik ESC", ig)
        self.assertIn("25.01.2027", ig)
        self.assertIn("#FırsatRadarı", ig)
        self.assertIn("500€", ig)

        tg = format_telegram_message(self.tr_opp)
        self.assertIn("*Lizbon Gençlik ESC*", tg)
        self.assertIn("https://youth.europa.eu/esc-1", tg)

        wa = format_whatsapp_message(self.tr_opp)
        self.assertIn("Son başvuru: 25.01.2027", wa)
        self.assertIn("FırsatRadarı", wa)

    def test_social_feed_excludes_eu_only_listings(self) -> None:
        feed = build_social_feed([self.eu_opp, self.tr_opp], generated_at_tsi="22.12.2026 14:30 TSİ")
        self.assertEqual(feed["post_count"], 1)
        self.assertEqual(feed["posts"][0]["opportunity_id"], self.tr_opp.id)


if __name__ == "__main__":
    unittest.main()
