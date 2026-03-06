from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class UnifiedPost:
    post_id: str
    source: str
    author: str
    timestamp: datetime
    text: str
    hashtags: list[str] = field(default_factory=list)
    engagement_score: float = 0.0
    media_type: str = "text"
    url: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ClusterScores:
    novelty_score: float
    velocity_score: float
    influencer_score: float
    sentiment_score: float
    viral_potential_score: float


@dataclass(slots=True)
class NarrativeCluster:
    cluster_id: str
    posts: list[UnifiedPost]
    centroid: list[float]
    first_seen: datetime
    last_seen: datetime
    related_terms: list[str] = field(default_factory=list)
    lineage_parent: str | None = None
    source_coverage: set[str] = field(default_factory=set)
    scores: ClusterScores | None = None

    @property
    def cluster_size(self) -> int:
        return len(self.posts)


@dataclass(slots=True)
class NarrativeAlert:
    cluster_id: str
    core_narrative: str
    viral_score: float
    novelty_score: float
    velocity_score: float
    sentiment: dict[str, float]
    cluster_size: int
    first_detected: str
    representative_posts: list[dict[str, Any]]
    related_terms: list[str]
    predicted_growth_stage: str
    lineage_parent: str | None = None
    cross_platform: bool = False
