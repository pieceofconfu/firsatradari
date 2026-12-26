"""Öğretmen ve okul projeleri sınıflandırıcısı, normalizasyon ve parser testleri."""

from __future__ import annotations

from datetime import date
import unittest

from scraper.localizer import detect_category, detect_teacher_tracks
from scraper.models import FxRates, RawOpportunity
from scraper.normalizer import normalize_opportunity
from scraper.sources.teacher_school_projects import (
    get_verified_teacher_school_programs,
    parse_ua_teacher_html,
    parse_ywh_teacher_items,
)


class TestTeacherSchoolProjects(unittest.TestCase):
    def test_detect_category_identifies_teacher_school_and_rejects_false_positives(self) -> None:
        erasmus_school = RawOpportunity(
            source_name="Türkiye Ulusal Ajansı",
            source_url="https://www.ua.gov.tr/ka122-sch",
            title="Erasmus+ KA122-SCH Öğretmen İşbaşı Gözlem ve Okul Projesi",
            description="Okul eğitimi öğretmenleri için yurt dışı kurs ve job shadowing çağrısı.",
        )
        self.assertEqual(detect_category(erasmus_school), "Öğretmen & Okul")
        tracks = detect_teacher_tracks(erasmus_school, "Öğretmen & Okul")
        self.assertIn("Erasmus+ KA1/KA2", tracks)

        false_pos = RawOpportunity(
            source_name="YouthWorksHub",
            source_url="https://example.com/ta",
            title="Teaching English Volunteer Program in Spain",
            description="Short-term ESC volunteering for young people.",
        )
        self.assertNotEqual(detect_category(false_pos), "Öğretmen & Okul")
        self.assertEqual(detect_teacher_tracks(false_pos, "Genel"), [])

    def test_teacher_domestic_and_abroad_normalization_uses_teacher_age_defaults(self) -> None:
        fx = FxRates(try_per_eur=37.5, try_per_usd=35.0)
        domestic = RawOpportunity(
            source_name="TÜBİTAK 4006",
            source_url="https://bilimiz.tubitak.gov.tr/4006",
            title="TÜBİTAK 4006 Bilim Fuarları Okul Projesi",
            description="Öğretmen yürütücülüğünde yurt içi okul bilim fuarı hibesi.",
            country="Türkiye",
            city="81 İl",
            deadline="2027-03-10",
            already_localized=True,
            category="Öğretmen & Okul",
        )
        norm_dom = normalize_opportunity(domestic, fx=fx, today=date(2026, 12, 26))
        self.assertIsNotNone(norm_dom)
        assert norm_dom is not None
        self.assertEqual(norm_dom.category, "Öğretmen & Okul")
        self.assertEqual(norm_dom.location_scope, "Yurt İçi")
        self.assertEqual(norm_dom.visa_category, "Yurt İçi (Vize Gerekmez)")
        self.assertEqual(norm_dom.program_type, "Okul Projesi")
        self.assertEqual(norm_dom.age_min, 22)
        self.assertEqual(norm_dom.age_max, 65)
        self.assertIn("Öğretmen / Eğitimci", norm_dom.education_levels)
        self.assertIn("TÜBİTAK & Yurt İçi", norm_dom.teacher_tracks)

    def test_parse_ywh_teacher_items_and_ua_html(self) -> None:
        sample_ywh = [
            {
                "layout": "opportunity",
                "title": "European School Education Teacher Training Course (Fully Funded)",
                "slug": "77701",
                "excerpt": "Structured training course for school teachers and educators in Finland.",
                "country": "Finland",
                "city": "Helsinki",
                "categorySlug": "erasmus-projects",
                "deadline": "2027-03-01",
            },
            {
                "layout": "opportunity",
                "title": "Teaching English Volunteer in Italy",
                "slug": "77702",
                "excerpt": "Youth volunteering project.",
                "country": "Italy",
                "categorySlug": "esc-projects",
                "deadline": "2027-03-01",
            },
            {
                "layout": "opportunity",
                "title": "Full-Time Teacher Job Vacancy",
                "slug": "77703",
                "excerpt": "Permanent school job.",
                "country": "Germany",
                "categorySlug": "jobs",
                "deadline": "2027-03-01",
            },
        ]
        parsed_ywh = parse_ywh_teacher_items(sample_ywh, today=date(2026, 12, 26))
        self.assertEqual(len(parsed_ywh), 1)
        self.assertEqual(parsed_ywh[0].category, "Öğretmen & Okul")
        self.assertIn("Öğretmen / Eğitimci", parsed_ywh[0].education_levels)

        sample_html = """
        <html><body>
          <a href="/haberler/2027-ka122-sch">2027 Erasmus+ KA122-SCH Okul Eğitimi Çağrısı Açıldı</a>
          <a href="/haberler/kisa">Kısa</a>
          <a href="/haberler/alakasiz">Bina Tadilat İhalesi Duyurusu 2027</a>
        </body></html>
        """
        parsed_ua = parse_ua_teacher_html(sample_html)
        self.assertEqual(len(parsed_ua), 1)
        self.assertEqual(parsed_ua[0].category, "Öğretmen & Okul")
        self.assertEqual(parsed_ua[0].source_url, "https://www.ua.gov.tr/haberler/2027-ka122-sch")
        self.assertIn("Erasmus+ KA1/KA2", parsed_ua[0].teacher_tracks)

    def test_verified_teacher_school_catalog_covers_abroad_and_domestic(self) -> None:
        items = get_verified_teacher_school_programs()
        abroad = [i for i in items if i.location_scope == "Yurt Dışı"]
        domestic = [i for i in items if i.location_scope == "Yurt İçi"]

        self.assertGreaterEqual(len(abroad), 6)
        self.assertGreaterEqual(len(domestic), 4)
        urls = [i.source_url for i in items]
        self.assertEqual(len(urls), len(set(urls)), "Doğrulanmış katalogda yinelenen source_url var!")
        for item in items:
            self.assertEqual(item.category, "Öğretmen & Okul")
            self.assertTrue(item.teacher_tracks, f"teacher_tracks boş: {item.title}")
            self.assertIn("Öğretmen / Eğitimci", item.education_levels)
            self.assertGreaterEqual(item.age_max, 60)


if __name__ == "__main__":
    unittest.main()
