"""Kaynak adaptörleri paketi."""

from scraper.sources.ab_ilan import fetch_ab_ilan
from scraper.sources.engineering_internships import (
    fetch_engineering_internships,
    get_verified_engineering_programs,
)
from scraper.sources.european_youth_portal import fetch_european_youth_portal
from scraper.sources.health_internships import fetch_health_internships, get_verified_health_programs
from scraper.sources.salto_youth import fetch_salto_youth
from scraper.sources.seed_fallback import get_seed_opportunities
from scraper.sources.teacher_school_projects import (
    fetch_teacher_school_projects,
    get_verified_teacher_school_programs,
)
from scraper.sources.ulusal_ajans import fetch_ulusal_ajans
from scraper.sources.wp_opportunity_feeds import fetch_wp_opportunity_feeds
from scraper.sources.youth_work_hub import fetch_youth_work_hub

__all__ = [
    "fetch_ab_ilan",
    "fetch_engineering_internships",
    "fetch_european_youth_portal",
    "fetch_health_internships",
    "fetch_salto_youth",
    "fetch_teacher_school_projects",
    "fetch_ulusal_ajans",
    "fetch_wp_opportunity_feeds",
    "fetch_youth_work_hub",
    "get_seed_opportunities",
    "get_verified_engineering_programs",
    "get_verified_health_programs",
    "get_verified_teacher_school_programs",
]
