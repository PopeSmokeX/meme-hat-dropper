from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta, timezone

from .embedding import cosine_similarity
from .models import ClusterScores, NarrativeCluster


class TrendScoringEngine:
    def __init__(self) -> None:
        self.historical_centroids: list[list[float]] = []
        self.author_impact: dict[str, float] = {}

    def register_author_impact(self, author: str, impact: float) -> None:
        self.author_impact[author] = impact

    def novelty_score(self, cluster: NarrativeCluster) -> float:
        if not self.historical_centroids:
            return 80.0
        max_sim = max(cosine_similarity(cluster.centroid, c) for c in self.historical_centroids)
        novelty = max(0.0, min(100.0, (1 - max_sim) * 100))
        return novelty

    def velocity_score(self, cluster: NarrativeCluster) -> float:
        if cluster.cluster_size <= 1:
            return 10.0
        hours = max(0.25, (cluster.last_seen - cluster.first_seen).total_seconds() / 3600)
        mentions_per_hour = cluster.cluster_size / hours
        unique_authors = len({p.author for p in cluster.posts})
        engagement_total = sum(p.engagement_score for p in cluster.posts)
        accel = min(100.0, mentions_per_hour * 4 + unique_authors * 3 + engagement_total / max(1, cluster.cluster_size))
        return max(0.0, min(100.0, accel))

    def influencer_score(self, cluster: NarrativeCluster) -> float:
        contributors = [self.author_impact.get(p.author, 10.0) for p in cluster.posts]
        if not contributors:
            return 0.0
        top = max(contributors)
        avg = sum(contributors) / len(contributors)
        return max(0.0, min(100.0, 0.6 * top + 0.4 * avg))

    def sentiment_and_tone(self, cluster: NarrativeCluster) -> tuple[float, dict[str, float]]:
        positive_words = {"love", "hype", "win", "lol", "funny", "great"}
        negative_words = {"hate", "crash", "doom", "nihilism", "angry", "bad"}
        tone_words = {"absurd", "chaos", "nihilism", "ironic", "unhinged", "controversy"}

        counts = Counter({"positive": 0, "negative": 0, "neutral": 0})
        tone_hits = 0
        for post in cluster.posts:
            words = set(post.text.lower().split())
            pos = len(words & positive_words)
            neg = len(words & negative_words)
            tone_hits += len(words & tone_words)
            if pos > neg:
                counts["positive"] += 1
            elif neg > pos:
                counts["negative"] += 1
            else:
                counts["neutral"] += 1

        total = max(1, cluster.cluster_size)
        sentiment_mix = {k: round(v / total, 3) for k, v in counts.items()}
        sentiment_score = min(100.0, tone_hits * 8 + sentiment_mix["positive"] * 30 + sentiment_mix["negative"] * 25)
        return sentiment_score, sentiment_mix

    def score_cluster(self, cluster: NarrativeCluster) -> tuple[ClusterScores, dict[str, float]]:
        novelty = self.novelty_score(cluster)
        velocity = self.velocity_score(cluster)
        influencer = self.influencer_score(cluster)
        sentiment_score, sentiment_mix = self.sentiment_and_tone(cluster)

        viral = (0.35 * novelty) + (0.35 * velocity) + (0.2 * influencer) + (0.1 * sentiment_score)
        scores = ClusterScores(
            novelty_score=round(novelty, 2),
            velocity_score=round(velocity, 2),
            influencer_score=round(influencer, 2),
            sentiment_score=round(sentiment_score, 2),
            viral_potential_score=round(max(0.0, min(100.0, viral)), 2),
        )
        cluster.scores = scores
        return scores, sentiment_mix

    def update_historical(self, clusters: list[NarrativeCluster], now: datetime | None = None) -> None:
        now = now or datetime.now(tz=timezone.utc)
        freshness_window = now - timedelta(days=5)
        self.historical_centroids.extend(c.centroid for c in clusters if c.last_seen < freshness_window)
        self.historical_centroids = self.historical_centroids[-5000:]
