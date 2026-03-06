from __future__ import annotations

import hashlib
import math
import re
from collections import Counter

from .models import UnifiedPost


TOKEN_RE = re.compile(r"[a-zA-Z0-9_']+")


class Deduplicator:
    def __init__(self, min_tokens: int = 4, similarity_threshold: float = 0.93) -> None:
        self.min_tokens = min_tokens
        self.similarity_threshold = similarity_threshold
        self._exact_hashes: set[str] = set()
        self._token_profiles: list[Counter[str]] = []

    def _profile(self, text: str) -> Counter[str]:
        tokens = [t.lower() for t in TOKEN_RE.findall(text)]
        return Counter(tokens)

    @staticmethod
    def _cosine(left: Counter[str], right: Counter[str]) -> float:
        common = set(left) & set(right)
        dot = sum(left[t] * right[t] for t in common)
        left_mag = math.sqrt(sum(v * v for v in left.values()))
        right_mag = math.sqrt(sum(v * v for v in right.values()))
        return 0.0 if not left_mag or not right_mag else dot / (left_mag * right_mag)

    def is_duplicate(self, post: UnifiedPost) -> bool:
        normalized = " ".join(TOKEN_RE.findall(post.text.lower()))
        if len(normalized.split()) < self.min_tokens:
            return False
        digest = hashlib.sha1(normalized.encode("utf-8")).hexdigest()
        if digest in self._exact_hashes:
            return True

        profile = self._profile(normalized)
        for prior in self._token_profiles[-1500:]:
            if self._cosine(profile, prior) >= self.similarity_threshold:
                return True

        self._exact_hashes.add(digest)
        self._token_profiles.append(profile)
        return False


def looks_like_spam(post: UnifiedPost, influencer_handles: set[str]) -> bool:
    if post.author in influencer_handles:
        return False
    if post.engagement_score <= 0 and len(post.text) < 8:
        return True
    if post.text.count("http") > 2:
        return True
    spam_markers = ["free money", "buy now", "dm me", "giveaway spam"]
    lowered = post.text.lower()
    return any(marker in lowered for marker in spam_markers)
