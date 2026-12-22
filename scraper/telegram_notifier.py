"""İsteğe bağlı ücretsiz Telegram Bot bildirimi (GitHub Secrets ile çalışır)."""

from __future__ import annotations

import logging
import os

import requests


LOGGER = logging.getLogger(__name__)


def push_telegram_digest(posts: list[dict[str, str]], max_posts: int = 3, timeout: int = 10) -> int:
    """TELEGRAM_BOT_TOKEN ve TELEGRAM_CHAT_ID tanımlıysa yeni fırsatları Telegram'a yollar."""
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        LOGGER.info("Telegram sırları tanımlı değil; bildirim adımı atlandı.")
        return 0

    sent = 0
    endpoint = f"https://api.telegram.org/bot{token}/sendMessage"
    for post in posts[:max_posts]:
        message = post.get("telegram_message", "").strip()
        if not message:
            continue
        try:
            resp = requests.post(
                endpoint,
                json={"chat_id": chat_id, "text": message, "parse_mode": "Markdown", "disable_web_page_preview": True},
                timeout=timeout,
            )
            resp.raise_for_status()
            sent += 1
        except Exception as exc:  # noqa: BLE001
            LOGGER.warning("Telegram bildirimi gönderilemedi (%s): %s", post.get("opportunity_id"), exc)

    return sent
