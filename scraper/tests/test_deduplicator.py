"""Tekilleştirme (deduplicator) testleri."""

from __future__ import annotations

from datetime import date
import unittest

from scraper.deduplicator import canonicalize_url, deduplicate_opportunities
from scraper.models import FxRates, RawOpportunity
from scraper.normalizer import normalize_opportunity


class TestDeduplicator(unittest.TestCase):
    def setUp(self) -> None:
        self.fx = FxRates(try_per_eur=38.0)
        self.today = date(2026, 12, 22)

    def test_canonicalize_url_strips_www_query_and_slash(self) -> None:
        u1 = canonicalize_url("https://www.Example.org/apply/123/?utm_source=ig&ref=1")
        u2 = canonicalize_url("https://example.org/apply/123")
        self.assertEqual(u1, u2)

    def test_deduplicate_by_url_keeps_richer_entry(self) -> None:
        thin = normalize_opportunity(
            RawOpportunity(
                source_name="Kaynak A",
                source_url="https://youth.europa.eu/opp/42/?utm=1",
                title="Lizbon ESC Gönüllülüğü",
                description="Kısa açıklama",
                country="Portekiz",
                deadline="2027-03-01",
                already_localized=True,
                verified=False,
            ),
            fx=self.fx,
            today=self.today,
        )
        rich = normalize_opportunity(
            RawOpportunity(
                source_name="Avrupa Gençlik Portalı",
                source_url="https://www.youth.europa.eu/opp/42",
                title="Lizbon ESC Gönüllülüğü",
                description="Detaylı açıklama",
                country="Portekiz",
                city="Lizbon",
                deadline="2027-03-01",
                travel_grant_eur=530,
                pocket_money_eur=180,
                already_localized=True,
                verified=True,
            ),
            fx=self.fx,
            today=self.today,
        )
        assert thin is not None and rich is not None
        merged = deduplicate_opportunities([thin, rich])
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0].city, "Lizbon")
        self.assertEqual(merged[0].travel_grant_eur, 530)

    def test_deduplicate_by_content_signature_even_with_different_urls(self) -> None:
        a = normalize_opportunity(
            RawOpportunity(
                source_name="Kaynak 1",
                source_url="https://source1.org/krakow",
                title="Krakow Gençlik Değişimi",
                description="Krakow değişim",
                country="Polonya",
                city="Krakow",
                deadline="2027-02-01",
                program_type_hint="Gençlik Değişimi",
                already_localized=True,
            ),
            fx=self.fx,
            today=self.today,
        )
        b = normalize_opportunity(
            RawOpportunity(
                source_name="Kaynak 2",
                source_url="https://source2.org/copy-krakow",
                title="Krakow Gençlik Değişimi!",
                description="Aynı ilan başka kaynaktan",
                country="Polonya",
                city="Krakow",
                deadline="2027-02-01",
                program_type_hint="Gençlik Değişimi",
                already_localized=True,
            ),
            fx=self.fx,
            today=self.today,
        )
        assert a is not None and b is not None
        merged = deduplicate_opportunities([a, b])
        self.assertEqual(len(merged), 1)


if __name__ == "__main__":
    unittest.main()
