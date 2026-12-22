"""Tüm kaynak adaptörleri için ortak, hata izoleli HTTP ve RSS yardımcıları."""

from __future__ import annotations

from datetime import date, timedelta
import re
import xml.etree.ElementTree as ET

import requests


USER_AGENT = "FirsatRadariBot/1.0 (+https://github.com/firsatradari; free Turkish student opportunity aggregator)"
DEFAULT_TIMEOUT = 15


def safe_get(url: str, timeout: int = DEFAULT_TIMEOUT) -> requests.Response:
    """Standart başlıklar ve zaman aşımıyla güvenli HTTP GET isteği yapar."""
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml,application/json;q=0.9,*/*;q=0.8",
        "Accept-Language": "tr-TR,tr;q=0.9,en;q=0.8",
    }
    response = requests.get(url, headers=headers, timeout=timeout)
    response.raise_for_status()
    return response


def parse_rss_items(xml_text: str, limit: int = 15) -> list[dict[str, str]]:
    """Standart RSS/Atom akışından başlık, bağlantı, açıklama ve tarih alanlarını çıkarır."""
    if not xml_text.strip():
        return []

    root = ET.fromstring(xml_text)
    items: list[dict[str, str]] = []

    for node in root.findall(".//item")[:limit]:
        title = (node.findtext("title") or "").strip()
        link = (node.findtext("link") or "").strip()
        desc = (node.findtext("description") or "").strip()
        pub_date = (node.findtext("pubDate") or "").strip()
        if title and link:
            items.append({"title": title, "link": link, "description": desc, "pub_date": pub_date})

    if items:
        return items

    # Atom fallback
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    for entry in root.findall(".//atom:entry", ns)[:limit]:
        title = (entry.findtext("atom:title", "", ns) or "").strip()
        link_el = entry.find("atom:link", ns)
        link = (link_el.attrib.get("href", "") if link_el is not None else "").strip()
        summary = (entry.findtext("atom:summary", "", ns) or "").strip()
        if title and link:
            items.append({"title": title, "link": link, "description": summary, "pub_date": ""})

    return items


def extract_deadline_from_text(text: str, default_days_ahead: int = 30) -> str:
    """Metin içinde geçen ilk geçerli tarih desenini YYYY-MM-DD olarak yakalar."""
    iso_match = re.search(r"\b(202\d-\d{2}-\d{2})\b", text or "")
    if iso_match:
        return iso_match.group(1)

    eu_match = re.search(r"\b(\d{2})[./](\d{2})[./](202\d)\b", text or "")
    if eu_match:
        return f"{eu_match.group(3)}-{eu_match.group(2)}-{eu_match.group(1)}"

    fallback = date.today() + timedelta(days=default_days_ahead)
    return fallback.isoformat()
