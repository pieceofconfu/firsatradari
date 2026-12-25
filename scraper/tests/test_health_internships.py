"""Sağlık kategorisi sınıflandırıcısı, yurt içi/ücretli normalizasyon ve parser testleri."""

from __future__ import annotations

from datetime import date
import unittest

from scraper.localizer import detect_category, detect_health_branches
from scraper.models import FxRates, RawOpportunity
from scraper.normalizer import normalize_opportunity
from scraper.sources.health_internships import (
    get_verified_health_programs,
    parse_ywh_health_items,
)


class TestHealthInternships(unittest.TestCase):
    def test_detect_category_identifies_health_and_rejects_false_positives(self) -> None:
        med = RawOpportunity(
            source_name="YouthWorksHub",
            source_url="https://example.com/1",
            title="Medical Affairs Intern at AstraZeneca",
            description="Clinical trials and pharmaceutical internship in France.",
        )
        self.assertEqual(detect_category(med), "Sağlık")
        branches = detect_health_branches(med, "Sağlık")
        self.assertIn("Tıp", branches)
        self.assertIn("Eczacılık", branches)

        false_pos = RawOpportunity(
            source_name="YouthWorksHub",
            source_url="https://example.com/2",
            title="Manufacturing Dry Etch Intern Micron Equipment Health Monitoring",
            description="Semiconductor machine health monitoring analytics.",
        )
        self.assertNotEqual(detect_category(false_pos), "Sağlık")
        self.assertEqual(detect_category(false_pos), "Mühendislik")
        self.assertEqual(detect_health_branches(false_pos, "Genel"), [])

    def test_domestic_and_paid_health_normalization(self) -> None:
        fx = FxRates(try_per_eur=37.5, try_per_usd=35.0)
        domestic = RawOpportunity(
            source_name="Koç Üniversitesi Hastanesi",
            source_url="https://www.kuh.ku.edu.tr/staj",
            title="Koç Üniversitesi Hastanesi Yaz Stajı",
            description="Hemşirelik ve tıp öğrencileri için yurt içi zorunlu yaz stajı.",
            country="Türkiye",
            city="İstanbul",
            deadline="2027-03-20",
            program_type_hint="Staj",
            funding_status="Ücretsiz Resmi Staj",
            already_localized=True,
            category="Sağlık",
        )
        norm_dom = normalize_opportunity(domestic, fx=fx, today=date(2026, 12, 24))
        self.assertIsNotNone(norm_dom)
        assert norm_dom is not None
        self.assertEqual(norm_dom.category, "Sağlık")
        self.assertEqual(norm_dom.location_scope, "Yurt İçi")
        self.assertEqual(norm_dom.visa_category, "Yurt İçi (Vize Gerekmez)")
        self.assertEqual(norm_dom.funding_status, "Ücretsiz Resmi Staj")

        paid = RawOpportunity(
            source_name="AMO Opportunities",
            source_url="https://www.amopportunities.org/us",
            title="ABD Klinik Gözlemcilik Rotasyonu",
            description="Tıp öğrencileri için 4 haftalık klinik rotasyon.",
            country="ABD",
            city="Chicago",
            deadline="2027-05-01",
            program_type_hint="Staj",
            funding_status="Ücretli Program",
            already_localized=True,
            category="Sağlık",
            fee_note="Program ücreti ortalama $1.600-$3.200 arasındadır.",
        )
        norm_paid = normalize_opportunity(paid, fx=fx, today=date(2026, 12, 24))
        self.assertIsNotNone(norm_paid)
        assert norm_paid is not None
        self.assertEqual(norm_paid.location_scope, "Yurt Dışı")
        self.assertEqual(norm_paid.funding_status, "Ücretli Program")
        self.assertIn("$1.600", norm_paid.fee_note)

    def test_parse_ywh_health_items_filters_jobs_and_false_positives(self) -> None:
        sample_items = [
            {
                "layout": "opportunity",
                "title": "Roche Diagnostics Medical Technology Intern (€2,382/month)",
                "slug": "41313",
                "excerpt": "Biomedical engineering and diagnostics internship in Germany.",
                "country": "Germany",
                "city": "Ulm",
                "categorySlug": "internship",
                "deadline": "2027-02-15",
                "thumbnailUrl": "https://cdn.example.com/roche.jpg",
            },
            {
                "layout": "opportunity",
                "title": "Micron Equipment Health Monitoring Intern",
                "slug": "99999",
                "excerpt": "Dry etch semiconductor equipment health monitoring.",
                "country": "Singapore",
                "categorySlug": "internship",
                "deadline": "2027-02-15",
            },
            {
                "layout": "opportunity",
                "title": "Senior Medical Specialist Job",
                "slug": "88888",
                "excerpt": "Full-time senior job.",
                "country": "Hungary",
                "categorySlug": "jobs",
                "deadline": "2027-02-15",
            },
        ]
        parsed = parse_ywh_health_items(sample_items, today=date(2026, 12, 24))
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0].category, "Sağlık")
        self.assertEqual(parsed[0].pocket_money_eur, 2382)

    def test_verified_health_catalog_covers_domestic_abroad_and_paid(self) -> None:
        items = get_verified_health_programs()
        domestic = [i for i in items if i.location_scope == "Yurt İçi"]
        abroad = [i for i in items if i.location_scope == "Yurt Dışı"]
        paid = [i for i in items if i.funding_status == "Ücretli Program"]

        self.assertGreaterEqual(len(domestic), 5)
        self.assertGreaterEqual(len(abroad), 4)
        self.assertGreaterEqual(len(paid), 3)
        for p in paid:
            self.assertTrue(p.fee_note.strip(), f"Ücretli programda fee_note eksik: {p.title}")


if __name__ == "__main__":
    unittest.main()
