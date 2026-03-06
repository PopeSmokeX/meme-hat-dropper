from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .models import UnifiedPost


def _safe_datetime(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, tz=timezone.utc)
    if isinstance(value, str):
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    return datetime.now(tz=timezone.utc)


def normalize_post(source: str, payload: dict[str, Any]) -> UnifiedPost:
    source = source.lower()
    if source == "twitter":
        text = payload.get("tweet_text", "")
        hashtags = payload.get("hashtags", [])
        engagement = payload.get("likes", 0) + payload.get("retweets", 0) + payload.get("replies", 0)
        return UnifiedPost(
            post_id=str(payload.get("id", "")),
            source="twitter",
            author=payload.get("author", "unknown"),
            timestamp=_safe_datetime(payload.get("timestamp")),
            text=text,
            hashtags=hashtags,
            engagement_score=float(engagement),
            media_type=payload.get("media_type", "text"),
            url=payload.get("url", ""),
            metadata=payload,
        )

    if source == "reddit":
        text = " ".join([payload.get("title", ""), payload.get("body", "")]).strip()
        engagement = payload.get("score", 0) + payload.get("comments", 0)
        return UnifiedPost(
            post_id=str(payload.get("id", "")),
            source="reddit",
            author=payload.get("author", "unknown"),
            timestamp=_safe_datetime(payload.get("timestamp")),
            text=text,
            hashtags=[],
            engagement_score=float(engagement),
            media_type="text",
            url=payload.get("url", ""),
            metadata=payload,
        )

    if source == "tiktok":
        text = payload.get("caption", "")
        hashtags = payload.get("hashtags", [])
        engagement = payload.get("views", 0) * 0.01 + payload.get("likes", 0) + payload.get("comments", 0)
        return UnifiedPost(
            post_id=str(payload.get("id", "")),
            source="tiktok",
            author=payload.get("creator_username", "unknown"),
            timestamp=_safe_datetime(payload.get("timestamp")),
            text=text,
            hashtags=hashtags,
            engagement_score=float(engagement),
            media_type=payload.get("media_type", "video"),
            url=payload.get("url", ""),
            metadata=payload,
        )

    raise ValueError(f"unsupported source: {source}")
