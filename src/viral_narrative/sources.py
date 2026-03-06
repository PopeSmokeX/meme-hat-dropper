from __future__ import annotations

"""Source connectors.

These are intentionally lightweight stubs so the system can run in restricted environments.
Replace `fetch_*` methods with real connectors:
- Twitter/X via snscrape, twikit, or Playwright.
- Reddit via official API wrappers.
- TikTok via Playwright scraping.
"""

from datetime import datetime, timezone


class SourceCollector:
    def fetch_twitter(self) -> list[dict]:
        return [
            {
                "id": "tw-1",
                "tweet_text": "nihilistic penguin says the market is fake lol",
                "hashtags": ["#meme", "#penguin"],
                "author": "micro_creator",
                "timestamp": datetime.now(tz=timezone.utc).isoformat(),
                "likes": 17,
                "retweets": 4,
                "replies": 3,
                "media_type": "image",
                "url": "https://x.com/example/1",
            }
        ]

    def fetch_reddit(self) -> list[dict]:
        return [
            {
                "id": "rd-1",
                "title": "Punch the money format is exploding",
                "body": "Seeing edits with absurd soundtrack all morning.",
                "author": "meme_mod",
                "timestamp": datetime.now(tz=timezone.utc).isoformat(),
                "score": 52,
                "comments": 11,
                "url": "https://reddit.com/r/memes/example",
            }
        ]

    def fetch_tiktok(self) -> list[dict]:
        return [
            {
                "id": "tt-1",
                "caption": "punch the money challenge but existential",
                "hashtags": ["#punchthemoney", "#absurd"],
                "views": 1200,
                "likes": 180,
                "comments": 37,
                "creator_username": "trend_scout",
                "timestamp": datetime.now(tz=timezone.utc).isoformat(),
                "media_type": "video",
                "url": "https://tiktok.com/example/1",
            }
        ]
