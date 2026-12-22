"""Normalizer, Türkiye uygunluğu ve süresi dolmuş tarih eleme testleri."""

from __future__ import annotations

from datetime import date
import unittest

from scraper.models import FxRates, RawOpportunity
from scraper.normalizer import (
    evaluate_turkey_eligibility,
    is_expired,
    normalize_opportunity,
    parse_iso_date,
)


class TestNormalizer(unittest.TestCase):
    def setUp(self) -> None:
        self.fx = FxRates(try_per_eur=38.0, try_per_usd=35.0)
        self.today = date(2026, 12, 22)

    def test_parse_dates_and_expired_pruning(self) -> None:
        self.assertEqual(parse_iso_date("2027-01-15"), date(2027, 1, 15))
        self.assertEqual(parse_iso_date("15.01.2027"), date(2027, 1, 15))
        self.assertEqual(parse_iso_date("15/01/2027"), date(2027, 1, 15))
        self.assertIsNone(parse_iso_date("geçersiz-tarih"))

        # Dün -> süresi dolmuş
        self.assertTrue(is_expired("2026-12-21", today=self.today))
        # Bugün -> son gün, hala aktif
        self.assertFalse(is_expired("2026-12-22", today=self.today))
        # Yarın -> aktif
        self.assertFalse(is_expired("2026-12-23", today=self.today))

    def test_expired_and_invalid_opportunities_return_none(self) -> None:
        expired_raw = RawOpportunity(
            source_name="SALTO",
            source_url="https://salto-youth.net/old",
            title="Old Youth Exchange",
            description="Already closed",
            country="Germany",
            deadline="2026-12-01",
        )
        self.assertIsNone(normalize_opportunity(expired_raw, fx=self.fx, today=self.today))

        empty_title = RawOpportunity(
            source_name="SALTO",
            source_url="https://salto-youth.net/empty",
            title="   ",
            description="No title",
            deadline="2027-02-01",
        )
        self.assertIsNone(normalize_opportunity(empty_title, fx=self.fx, today=self.today))

    def test_turkey_eligibility_separates_eu_only_from_turkey_open(self) -> None:
        eu_only_raw = RawOpportunity(
            source_name="EU Portal",
            source_url="https://europa.eu/eu-only",
            title="EU Traineeship",
            description="Open to EU citizens only.",
            country="Belgium",
            deadline="2027-03-01",
        )
        eligible, scope = evaluate_turkey_eligibility(eu_only_raw, "Staj")
        self.assertFalse(eligible)
        self.assertEqual(scope, "Sadece AB")

        tr_open_raw = RawOpportunity(
            source_name="EYP",
            source_url="https://youth.europa.eu/tr-ok",
            title="ESC Youth Solidarity",
            description="Open for Programme Countries",
            country="Portugal",
            deadline="2027-03-01",
            eligible_countries=["Turkey", "Portugal"],
        )
        eligible2, scope2 = evaluate_turkey_eligibility(tr_open_raw, "ESC Gönüllülük")
        self.assertTrue(eligible2)
        self.assertEqual(scope2, "Türkiye'ye Açık")

    def test_normalize_opportunity_produces_complete_record(self) -> None:
        raw = RawOpportunity(
            source_name="DAAD",
            source_url="https://daad.de/rise",
            title="DAAD Research Internship",
            description="Fully funded summer internship for international students.",
            country="Germany",
            city="Munich",
            deadline="2027-01-25",
            start_date="2027-06-15",
            duration="3 months",
            travel_grant_eur=500,
            pocket_money_eur=900,
        )
        opp = normalize_opportunity(raw, fx=self.fx, today=self.today)
        self.assertIsNotNone(opp)
        assert opp is not None
        self.assertEqual(opp.country_tr, "Almanya")
        self.assertEqual(opp.city, "Münih")
        self.assertEqual(opp.program_type, "Staj")
        self.assertTrue(opp.turkey_eligible)
        self.assertEqual(opp.travel_grant_try_approx, 19000)
        self.assertEqual(opp.pocket_money_try_approx, 34200)


if __name__ == "__main__":
    unittest.main()
