"""Mühendislik teknik stajları sınıflandırıcısı, parser ve doğrulanmış katalog testleri."""

from __future__ import annotations

from datetime import date
import unittest

from scraper.localizer import detect_category, detect_engineering_branches
from scraper.models import ENGINEERING_BRANCHES, FxRates, RawOpportunity
from scraper.normalizer import normalize_opportunity
from scraper.sources.engineering_internships import (
    get_verified_engineering_programs,
    parse_ywh_engineering_items,
)


class TestEngineeringInternships(unittest.TestCase):
    def test_detect_category_and_branches_for_engineering_fields(self) -> None:
        ee = RawOpportunity(
            source_name="YouthWorksHub",
            source_url="https://example.com/ee",
            title="Embedded Systems & Semiconductor Intern at ASML",
            description="Hardware firmware and PCB engineering internship in Netherlands.",
        )
        self.assertEqual(detect_category(ee), "Mühendislik")
        ee_branches = detect_engineering_branches(ee, "Mühendislik")
        self.assertIn("Elektrik-Elektronik", ee_branches)

        ie = RawOpportunity(
            source_name="YouthWorksHub",
            source_url="https://example.com/ie",
            title="Industrial Engineering & Supply Chain Intern",
            description="Lean manufacturing and production optimization in Germany.",
        )
        self.assertEqual(detect_category(ie), "Mühendislik")
        self.assertIn("Endüstri / Üretim", detect_engineering_branches(ie, "Mühendislik"))

        cs = RawOpportunity(
            source_name="YouthWorksHub",
            source_url="https://example.com/cs",
            title="Software Engineering & Machine Learning Intern",
            description="Backend cloud computing and AI research internship.",
        )
        self.assertEqual(detect_category(cs), "Mühendislik")
        cs_branches = detect_engineering_branches(cs, "Mühendislik")
        self.assertIn("Bilgisayar / Yazılım", cs_branches)
        self.assertIn("Veri / Yapay Zeka", cs_branches)

    def test_detect_category_rejects_engineering_false_positives(self) -> None:
        false_pos = RawOpportunity(
            source_name="YouthWorksHub",
            source_url="https://example.com/fp",
            title="Social Engineering Awareness Youth Exchange",
            description="Non-formal education workshop for youth workers.",
        )
        self.assertEqual(detect_category(false_pos), "Genel")
        self.assertEqual(detect_engineering_branches(false_pos, "Genel"), [])

    def test_parse_ywh_engineering_items_filters_jobs_domestic_and_extracts_stipend(self) -> None:
        sample_items = [
            {
                "layout": "opportunity",
                "title": "Bosch Embedded Electronics Intern (€1,600/month)",
                "slug": "51001",
                "excerpt": "Automotive embedded firmware internship in Germany.",
                "country": "Germany",
                "city": "Stuttgart",
                "categorySlug": "internship",
                "deadline": "2027-03-15",
                "thumbnailUrl": "https://cdn.example.com/bosch.jpg",
            },
            {
                "layout": "opportunity",
                "title": "ETH AI Research Intern (CHF 1,800/month)",
                "slug": "51002",
                "excerpt": "Machine learning and computer science internship in Switzerland.",
                "country": "Switzerland",
                "city": "Zurich",
                "categorySlug": "internship",
                "deadline": "2027-03-20",
            },
            {
                "layout": "opportunity",
                "title": "Senior Software Engineer Job",
                "slug": "51003",
                "excerpt": "Full-time job.",
                "country": "Germany",
                "categorySlug": "jobs",
                "deadline": "2027-03-20",
            },
            {
                "layout": "opportunity",
                "title": "Istanbul Software Intern",
                "slug": "51004",
                "excerpt": "Domestic internship in Turkey.",
                "country": "Turkey",
                "categorySlug": "internship",
                "deadline": "2027-03-20",
            },
        ]

        parsed = parse_ywh_engineering_items(sample_items, today=date(2026, 12, 25))
        self.assertEqual(len(parsed), 2)
        self.assertEqual(parsed[0].category, "Mühendislik")
        self.assertEqual(parsed[0].location_scope, "Yurt Dışı")
        self.assertEqual(parsed[0].pocket_money_eur, 1600)
        self.assertIn("Elektrik-Elektronik", parsed[0].engineering_branches)
        self.assertEqual(parsed[1].pocket_money_eur, 1890)
        self.assertIn("Veri / Yapay Zeka", parsed[1].engineering_branches)

    def test_verified_engineering_catalog_covers_all_branches_and_normalizes(self) -> None:
        fx = FxRates(try_per_eur=37.5, try_per_usd=35.0)
        items = get_verified_engineering_programs()
        self.assertGreaterEqual(len(items), 10)

        covered_branches: set[str] = set()
        for raw in items:
            self.assertEqual(raw.category, "Mühendislik")
            self.assertEqual(raw.location_scope, "Yurt Dışı")
            norm = normalize_opportunity(raw, fx=fx, today=date(2026, 12, 25))
            self.assertIsNotNone(norm, f"Normalize edilemedi: {raw.title}")
            assert norm is not None
            self.assertEqual(norm.category, "Mühendislik")
            self.assertEqual(norm.location_scope, "Yurt Dışı")
            self.assertTrue(norm.turkey_eligible)
            self.assertIn("Mühendislik", norm.tags)
            self.assertTrue(norm.engineering_branches)
            covered_branches.update(norm.engineering_branches)

        for branch in ENGINEERING_BRANCHES:
            self.assertIn(branch, covered_branches, f"Eksik mühendislik branşı: {branch}")


if __name__ == "__main__":
    unittest.main()
