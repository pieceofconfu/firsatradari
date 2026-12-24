"""Uçtan uca pipeline, hata toleransı ve kaynak ayrıştırıcı testleri."""

from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import tempfile
import unittest

from scraper.main import run_pipeline, run_source_safely
from scraper.sources.base import parse_rss_items
from scraper.sources.european_youth_portal import parse_eyp_html
from scraper.sources.salto_youth import parse_salto_rss
from scraper.sources.ulusal_ajans import parse_ulusal_ajans_html


class TestPipelineAndParsers(unittest.TestCase):
    def test_run_source_safely_isolates_exceptions(self) -> None:
        def failing_source():
            raise TimeoutError("Kaynak zaman aşımına uğradı")

        items, status = run_source_safely("broken_source", failing_source)
        self.assertEqual(items, [])
        self.assertEqual(status.status, "error")
        self.assertIn("zaman aşımı", status.error or "")

    def test_offline_pipeline_writes_valid_json_and_preserves_existing_data(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp)
            result = run_pipeline(
                data_dir=data_dir,
                offline=True,
                include_seed=True,
                today_override=date(2026, 12, 22),
            )
            opp_file = data_dir / "opportunities.json"
            social_file = data_dir / "social_feed.json"
            self.assertTrue(opp_file.exists())
            self.assertTrue(social_file.exists())

            saved = json.loads(opp_file.read_text(encoding="utf-8"))
            self.assertGreaterEqual(saved["meta"]["turkey_eligible_count"], 10)
            self.assertEqual(saved["meta"]["eu_only_count"], 1)
            self.assertIn("TSİ", saved["meta"]["last_updated_tsi"])
            self.assertEqual(len(saved["opportunities"]), result["meta"]["total_active"])

            # İkinci çalışmada yeni kaynak gelmese bile mevcut geçerli veriler silinmemeli
            run_pipeline(
                data_dir=data_dir,
                offline=True,
                include_seed=False,
                today_override=date(2026, 12, 22),
            )
            preserved = json.loads(opp_file.read_text(encoding="utf-8"))
            self.assertEqual(len(preserved["opportunities"]), len(saved["opportunities"]))

            # Tarih ilerlediğinde süresi dolan mevcut kayıtlar JSON'dan temizlenmeli
            future_date = date(2028, 1, 1)
            run_pipeline(
                data_dir=data_dir,
                offline=True,
                include_seed=False,
                today_override=future_date,
            )
            pruned = json.loads(opp_file.read_text(encoding="utf-8"))
            self.assertEqual(pruned["opportunities"], [])
            self.assertEqual(pruned["meta"]["total_active"], 0)

    def test_rss_and_html_parsers_extract_opportunities(self) -> None:
        sample_rss = """<?xml version="1.0" encoding="UTF-8"?>
        <rss version="2.0"><channel>
          <item>
            <title>Youth Climate Action Training</title>
            <link>https://www.salto-youth.net/tools/european-training-calendar/training/999</link>
            <description>Deadline: 2027-04-15. Fully funded in Germany.</description>
          </item>
        </channel></rss>"""
        rss_items = parse_rss_items(sample_rss)
        self.assertEqual(len(rss_items), 1)
        salto = parse_salto_rss(sample_rss)
        self.assertEqual(len(salto), 1)
        self.assertEqual(salto[0].deadline, "2027-04-15")

        eyp_html = """<article class="opportunity-card">
          <a href="/solidarity/opportunity/12345">Solidarity in Lisbon</a>
          <p>Deadline 20.03.2027</p>
        </article>"""
        eyp = parse_eyp_html(eyp_html)
        self.assertEqual(len(eyp), 1)
        self.assertEqual(eyp[0].deadline, "2027-03-20")

        ua_html = """<div>
          <a href="/haberler/erasmus-genclik-2027">2027 Erasmus+ Gençlik Değişimi Başvuru Çağrısı Açıldı</a>
          <a href="/iletisim">İletişim</a>
        </div>"""
        ua = parse_ulusal_ajans_html(ua_html)
        self.assertEqual(len(ua), 1)
        self.assertTrue(ua[0].turkey_eligible_override)


if __name__ == "__main__":
    unittest.main()
