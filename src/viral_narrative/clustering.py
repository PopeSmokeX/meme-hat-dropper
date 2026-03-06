from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from .embedding import cosine_similarity
from .models import NarrativeCluster, UnifiedPost


class OnlineNarrativeClustering:
    def __init__(self, assign_threshold: float = 0.72, split_hours: int = 18) -> None:
        self.assign_threshold = assign_threshold
        self.split_window = timedelta(hours=split_hours)
        self.clusters: dict[str, NarrativeCluster] = {}

    def _extract_terms(self, posts: list[UnifiedPost], top_k: int = 8) -> list[str]:
        stop = {"the", "and", "for", "with", "that", "this", "from", "you", "your", "are", "was"}
        counts: Counter[str] = Counter()
        for post in posts:
            for token in post.text.lower().split():
                token = token.strip(".,!?()[]{}\"'#")
                if len(token) > 3 and token not in stop:
                    counts[token] += 1
        return [token for token, _ in counts.most_common(top_k)]

    def _best_cluster(self, vector: list[float], ts: datetime) -> tuple[str | None, float]:
        best_id, best_sim = None, -1.0
        ts = ts if ts.tzinfo else ts.replace(tzinfo=timezone.utc)
        for cid, cluster in self.clusters.items():
            if ts - cluster.last_seen > self.split_window:
                continue
            sim = cosine_similarity(vector, cluster.centroid)
            if sim > best_sim:
                best_id, best_sim = cid, sim
        return best_id, best_sim

    def add_post(self, post: UnifiedPost, vector: list[float]) -> NarrativeCluster:
        best_id, best_sim = self._best_cluster(vector, post.timestamp)
        if best_id is None or best_sim < self.assign_threshold:
            cluster_id = str(uuid4())
            cluster = NarrativeCluster(
                cluster_id=cluster_id,
                posts=[post],
                centroid=vector,
                first_seen=post.timestamp,
                last_seen=post.timestamp,
                related_terms=self._extract_terms([post]),
                source_coverage={post.source},
            )
            self.clusters[cluster_id] = cluster
            return cluster

        cluster = self.clusters[best_id]
        cluster.posts.append(post)
        cluster.last_seen = max(cluster.last_seen, post.timestamp)
        cluster.source_coverage.add(post.source)
        n = len(cluster.posts)
        cluster.centroid = [(old * (n - 1) + new) / n for old, new in zip(cluster.centroid, vector)]
        cluster.related_terms = self._extract_terms(cluster.posts)
        return cluster
