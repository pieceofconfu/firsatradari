"""Kaynak adaptörleri paketi."""

from scraper.sources.european_youth_portal import fetch_european_youth_portal
from scraper.sources.salto_youth import fetch_salto_youth
from scraper.sources.seed_fallback import get_seed_opportunities
from scraper.sources.ulusal_ajans import fetch_ulusal_ajans
from scraper.sources.youth_work_hub import fetch_youth_work_hub

__all__ = [
    "fetch_european_youth_portal",
    "fetch_salto_youth",
    "fetch_ulusal_ajans",
    "fetch_youth_work_hub",
    "get_seed_opportunities",
]
