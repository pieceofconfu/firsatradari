"""Program süresi ve başlangıç tarihi ayrıştırma testleri."""

from __future__ import annotations

from datetime import date
import unittest

from scraper.models import FxRates, RawOpportunity
from scraper.normalizer import normalize_opportunity
from scraper.schedule_parser import (
    extract_age_range_from_text,
    extract_duration_from_text,
    extract_start_date_from_text,
    parse_duration_days,
)


class TestScheduleParser(unittest.TestCase):
    def setUp(self) -> None:
        self.today = date(2026, 12, 24)
        self.fx = FxRates(try_per_eur=38.0, try_per_usd=35.0)

    def test_parse_duration_days_turkish_and_english(self) -> None:
        self.assertEqual(parse_duration_days("7 Gün"), (7, 7))
        self.assertEqual(parse_duration_days("7–10 Gün"), (7, 10))
        self.assertEqual(parse_duration_days("20–30 İş Günü"), (20, 30))
        self.assertEqual(parse_duration_days("2–4 Hafta"), (14, 28))
        self.assertEqual(parse_duration_days("3–6 Ay"), (90, 180))
        self.assertEqual(parse_duration_days("1–2 Yıl"), (365, 730))
        self.assertEqual(parse_duration_days("2 weeks"), (14, 14))
        self.assertEqual(parse_duration_days("3 to 6 months"), (90, 180))

    def test_parse_duration_days_invalid_and_empty(self) -> None:
        self.assertEqual(parse_duration_days(""), (None, None))
        self.assertEqual(parse_duration_days("Belirtilmemiş"), (None, None))
        self.assertEqual(parse_duration_days("10–5 Gün"), (None, None))
        self.assertEqual(parse_duration_days("0 Gün"), (None, None))

    def test_extract_duration_ignores_age_ranges_and_reads_ranges(self) -> None:
        # 18-30 years yaş aralığıdır, süre sanılmamalı
        self.assertEqual(
            extract_duration_from_text("Open to youth aged 18-30 years old in Spain."),
            "",
        )
        self.assertEqual(
            extract_duration_from_text("A 10 days youth exchange in Berlin for 18-30 years old."),
            "10 days",
        )
        # Tarih aralığından gün sayısı hesaplama (10-18 June = 9 gün)
        self.assertEqual(
            extract_duration_from_text("Youth camp taking place 10-18 June 2027 in Poland."),
            "9 Gün",
        )

    def test_extract_start_date_context_and_ranges(self) -> None:
        self.assertEqual(
            extract_start_date_from_text(
                "Deadline: 15 May 2027. Start date: 10 June 2027 in Rome.",
                deadline_iso="2027-05-15",
                today=self.today,
            ),
            "2027-06-10",
        )
        self.assertEqual(
            extract_start_date_from_text(
                "Program tarihleri: 15.06.2027 - 24.06.2027 (İstanbul)",
                deadline_iso="2027-05-01",
                today=self.today,
            ),
            "2027-06-15",
        )
        self.assertEqual(
            extract_start_date_from_text(
                "Join our summer school on 12–20 June 2027 in Lisbon!",
                deadline_iso="2027-04-30",
                today=self.today,
            ),
            "2027-06-12",
        )
        self.assertEqual(
            extract_start_date_from_text(
                "Cross-month exchange: 28 June - 5 July 2027 in Vienna.",
                deadline_iso="2027-05-10",
                today=self.today,
            ),
            "2027-06-28",
        )

    def test_extract_start_date_skips_empty_or_implausible_dates(self) -> None:
        self.assertEqual(extract_start_date_from_text("", today=self.today), "")
        self.assertEqual(
            extract_start_date_from_text("Past event 10-15 June 2020.", today=self.today),
            "",
        )

    def test_normalizer_populates_numeric_duration_and_inferred_start_date(self) -> None:
        raw_explicit = RawOpportunity(
            source_name="SALTO-YOUTH",
            source_url="https://salto-youth.net/test-1",
            title="Green Mobility Exchange",
            description="Training takes place 10-18 June 2027 in Valencia.",
            country="Spain",
            deadline="2027-04-01",
        )
        opp = normalize_opportunity(raw_explicit, fx=self.fx, today=self.today)
        self.assertIsNotNone(opp)
        assert opp is not None
        self.assertEqual(opp.start_date, "2027-06-10")
        self.assertEqual(opp.duration_tr, "9 Gün")
        self.assertEqual(opp.duration_min_days, 9)
        self.assertEqual(opp.duration_max_days, 9)
        self.assertFalse(opp.duration_estimated)

        raw_fallback = RawOpportunity(
            source_name="YouthWorksHub",
            source_url="https://youthworkshub.org/test-2",
            title="General Scholarship Call",
            description="Fully funded study opportunity in Europe.",
            country="Germany",
            deadline="2027-05-01",
            program_type_hint="Burs",
        )
        opp2 = normalize_opportunity(raw_fallback, fx=self.fx, today=self.today)
        self.assertIsNotNone(opp2)
        assert opp2 is not None
        self.assertEqual(opp2.start_date, "")
        self.assertEqual(opp2.duration_min_days, 365)
        self.assertEqual(opp2.duration_max_days, 730)
        self.assertTrue(opp2.duration_estimated)

    def test_extract_age_range_and_normalizer_inference(self) -> None:
        self.assertEqual(
            extract_age_range_from_text("Open to students aged 16-24 years old."),
            (16, 24),
        )
        self.assertEqual(
            extract_age_range_from_text("18–26 yaş arası gençler başvurabilir."),
            (18, 26),
        )
        self.assertEqual(
            extract_age_range_from_text("Applicants must be under 35 years."),
            (18, 35),
        )
        self.assertEqual(extract_age_range_from_text(""), (None, None))

        raw = RawOpportunity(
            source_name="OpportunitiesCorners",
            source_url="https://opportunitiescorners.com/age-test",
            title="Youth Leadership Forum",
            description="Open to young leaders aged 17-25 years old.",
            country="Italy",
            deadline="2027-05-01",
        )
        opp = normalize_opportunity(raw, fx=self.fx, today=self.today)
        self.assertIsNotNone(opp)
        assert opp is not None
        self.assertEqual(opp.age_min, 17)
        self.assertEqual(opp.age_max, 25)
        self.assertEqual(opp.age_label, "17-25 yaş")


if __name__ == "__main__":
    unittest.main()
