"""AB-İlan ve WordPress REST API kaynak ayrıştırıcı testleri."""

from __future__ import annotations

from datetime import date
import unittest

from scraper.sources.ab_ilan import parse_ab_ilan_rss
from scraper.sources.wp_opportunity_feeds import (
    extract_real_deadline,
    is_student_opportunity,
    parse_wp_posts,
)
from scraper.sources.youth_work_hub import parse_ywh_items


class TestLiveParsers(unittest.TestCase):
    def test_ab_ilan_filters_out_domestic_jobs_and_keeps_youth_calls(self) -> None:
        xml = """<?xml version="1.0" encoding="UTF-8"?>
        <rss version="2.0"><channel>
          <item>
            <title>Katılımcı Çağrısı: Yunanistan'da ESC Gönüllülük Projesi</title>
            <link>https://ab-ilan.com/yunanistan-esc/</link>
            <description>Son başvuru: 15.02.2027. Tam fonlu gençlik projesi.</description>
          </item>
          <item>
            <title>Sağlık Bakanlığı 8.939 Sürekli İşçi Alımı Duyurusu</title>
            <link>https://ab-ilan.com/isci-alimi/</link>
            <description>Kamu işçi alımı.</description>
          </item>
        </channel></rss>"""
        items = parse_ab_ilan_rss(xml)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].deadline, "2027-02-15")
        self.assertTrue(items[0].turkey_eligible_override)

    def test_wp_student_filter_and_deadline_extraction(self) -> None:
        today = date(2026, 12, 22)
        self.assertTrue(is_student_opportunity("DAAD Summer Internship 2027 in Germany", "Fully funded"))
        self.assertFalse(is_student_opportunity("Top 10 Scholarships in Europe", "Listicle"))
        self.assertFalse(is_student_opportunity("OpenAI Careers 2027: 893 Global Job Vacancies", "Jobs"))

        d1 = extract_real_deadline("Deadline: January 15, 2027. Apply online.", "2026-12-20", today=today)
        self.assertEqual(d1, "2027-01-15")

        d2 = extract_real_deadline("Apply by 28 February 2027 for full funding.", "2026-12-20", today=today)
        self.assertEqual(d2, "2027-02-28")

        posts = [
            {
                "link": "https://example.org/un-intern",
                "date": "2026-12-22T09:00:00",
                "title": {"rendered": "UNFCCC Climate Internship 2027 in Germany (EUR 992)"},
                "excerpt": {"rendered": "<p>Deadline: February 10, 2027. Fully funded UN internship in Bonn.</p>"},
                "content": {"rendered": "<p>Monthly stipend EUR 992.</p>"},
            },
            {
                "link": "https://example.org/noise",
                "date": "2026-12-22T09:00:00",
                "title": {"rendered": "How NGOs Can Get a Business Email"},
                "excerpt": {"rendered": "<p>Guide</p>"},
                "content": {"rendered": ""},
            },
        ]
        parsed = parse_wp_posts("TestWP", posts, today=today)
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0].country, "germany")
        self.assertEqual(parsed[0].city, "Bonn")
        self.assertEqual(parsed[0].deadline, "2027-02-10")
        self.assertEqual(parsed[0].pocket_money_eur, 992)

    def test_youthworkshub_parser_extracts_turkey_eligible_and_thumbnail(self) -> None:
        today = date(2026, 12, 22)
        items = [
            {
                "id": 42177,
                "slug": "42177",
                "layout": "opportunity",
                "title": "🇪🇸 ESC Volunteering in Spain 🌱 Nature Restoration",
                "excerpt": "ReGenerate the Future in Gran Canaria.",
                "thumbnailUrl": "https://api.youthworkshub.org/media/2026/12/sample.jpg",
                "categorySlug": "esc-projects",
                "country": "Spain",
                "city": "Arteara",
                "deadline": "2027-01-24T00:00:00",
                "postDate": "2026-12-21T20:01:25",
            },
            {
                "id": 99,
                "slug": "99",
                "layout": "article",
                "title": "Blog Article Not Opportunity",
                "deadline": "2027-01-24T00:00:00",
            },
        ]
        parsed = parse_ywh_items(items, program_type_hint="ESC Gönüllülük", today=today)
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0].source_url, "https://youthworkshub.org/42177")
        self.assertEqual(parsed[0].image_url, "https://api.youthworkshub.org/media/2026/12/sample.jpg")
        self.assertTrue(parsed[0].turkey_eligible_override)
        self.assertEqual(parsed[0].deadline, "2027-01-24")


if __name__ == "__main__":
    unittest.main()
