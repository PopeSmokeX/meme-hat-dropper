from __future__ import annotations

from datetime import timezone

from .clustering import OnlineNarrativeClustering
from .embedding import EmbeddingService
from .evolution import NarrativeEvolutionTracker
from .filtering import Deduplicator, looks_like_spam
from .models import NarrativeAlert, UnifiedPost
from .normalization import normalize_post
from .scoring import TrendScoringEngine


class ViralNarrativeDetectionSystem:
    def __init__(self, influencer_handles: set[str] | None = None) -> None:
        self.influencer_handles = influencer_handles or set()
        self.dedup = Deduplicator()
        self.embedder = EmbeddingService()
        self.clusterer = OnlineNarrativeClustering()
        self.scoring = TrendScoringEngine()
        self.evolution = NarrativeEvolutionTracker()

    def ingest_raw_posts(self, source: str, payloads: list[dict]) -> list[UnifiedPost]:
        posts = [normalize_post(source, payload) for payload in payloads]
        kept: list[UnifiedPost] = []
        for post in posts:
            if looks_like_spam(post, self.influencer_handles):
                continue
            if self.dedup.is_duplicate(post):
                continue
            kept.append(post)
        return kept

    def process_posts(self, posts: list[UnifiedPost]) -> list[NarrativeAlert]:
        touched_cluster_ids: set[str] = set()

        for post in posts:
            vector = self.embedder.embed_text(post.text)
            cluster = self.clusterer.add_post(post, vector)
            touched_cluster_ids.add(cluster.cluster_id)

        self.evolution.assign_lineage(self.clusterer.clusters)

        alerts: list[NarrativeAlert] = []
        for cid in touched_cluster_ids:
            cluster = self.clusterer.clusters[cid]
            scores, sentiment_mix = self.scoring.score_cluster(cluster)
            stage = self._growth_stage(scores.viral_potential_score, cluster.cluster_size)
            core_narrative = " ".join(cluster.related_terms[:5]) or "emerging narrative"
            rep_posts = sorted(cluster.posts, key=lambda p: p.engagement_score, reverse=True)[:3]
            cross_platform = len(cluster.source_coverage) > 1
            if cross_platform:
                scores.viral_potential_score = min(100.0, round(scores.viral_potential_score + 8, 2))

            alerts.append(
                NarrativeAlert(
                    cluster_id=cluster.cluster_id,
                    core_narrative=core_narrative,
                    viral_score=scores.viral_potential_score,
                    novelty_score=scores.novelty_score,
                    velocity_score=scores.velocity_score,
                    sentiment=sentiment_mix,
                    cluster_size=cluster.cluster_size,
                    first_detected=cluster.first_seen.astimezone(timezone.utc).isoformat(),
                    representative_posts=[
                        {
                            "author": p.author,
                            "source": p.source,
                            "timestamp": p.timestamp.astimezone(timezone.utc).isoformat(),
                            "text": p.text,
                            "engagement": p.engagement_score,
                        }
                        for p in rep_posts
                    ],
                    related_terms=cluster.related_terms,
                    predicted_growth_stage=stage,
                    lineage_parent=cluster.lineage_parent,
                    cross_platform=cross_platform,
                )
            )

        return sorted(alerts, key=lambda a: (a.viral_score, a.novelty_score), reverse=True)

    @staticmethod
    def _growth_stage(viral_score: float, size: int) -> str:
        if viral_score >= 75 or size >= 80:
            return "viral"
        if viral_score >= 45 or size >= 20:
            return "growing"
        return "early"

    @staticmethod
    def to_dashboard_json(alerts: list[NarrativeAlert]) -> list[dict]:
        return [
            {
                "cluster_id": a.cluster_id,
                "core_narrative": a.core_narrative,
                "viral_score": a.viral_score,
                "novelty_score": a.novelty_score,
                "velocity_score": a.velocity_score,
                "sentiment": a.sentiment,
                "cluster_size": a.cluster_size,
                "first_detected": a.first_detected,
                "representative_posts": a.representative_posts,
                "related_terms": a.related_terms,
                "predicted_growth_stage": a.predicted_growth_stage,
                "lineage_parent": a.lineage_parent,
                "cross_platform": a.cross_platform,
            }
            for a in alerts
        ]
