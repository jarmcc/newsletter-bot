import logging
from dataclasses import asdict
from pathlib import Path
from typing import Any, cast

import feedparser # type: ignore

from path_config import CONFIG_DIR
from .data_manager import load_file_data, overwrite_file_data
from models import Feed

logger = logging.getLogger(__name__)

FEEDS_FILE = CONFIG_DIR / "feeds.json"


def load_feeds(path: Path = FEEDS_FILE) -> list[Feed]:
    logger.debug(f"Loading feeds from {path}")
    data = cast(list[dict[str, Any]], load_file_data(path, default=[]))
    logger.info(f"Loaded {len(data)} feeds from config")
    return [Feed.from_dict(f) for f in data]


def _backfill_site_url(feed: Feed) -> bool:
    if feed.feed_url and feed.site_url is None:
        parsed = cast(Any, feedparser).parse(feed.feed_url)
        feed_info = cast(dict[str, Any], parsed.feed)
        link = feed_info.get("link")
        feed.site_url = link if isinstance(link, str) else None
        if feed.site_url:
            logger.info(f"Backfilled site_url for '{feed.name}'")
            return True
    return False


def backfill_site_urls() -> list[Feed]:
    feeds = load_feeds(FEEDS_FILE)
    changed = False
    for feed in feeds:
        if _backfill_site_url(feed):
            changed = True

    if changed:
        save_feeds(feeds)

    return feeds


def save_feeds(feeds: list[Feed], path: Path = FEEDS_FILE) -> None:
    logger.info(f"Saving {len(feeds)} feeds to {path}")
    overwrite_file_data([asdict(f) for f in feeds], path)
    logger.debug("Feeds saved successfully")