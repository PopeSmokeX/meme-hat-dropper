from __future__ import annotations

from dataclasses import dataclass

from .embedding import cosine_similarity
from .models import NarrativeCluster


@dataclass
class LineageEvent:
    parent_cluster_id: str
    child_cluster_id: str
    relation: str
    similarity: float


class NarrativeEvolutionTracker:
    def __init__(self, parent_similarity_threshold: float = 0.58) -> None:
        self.parent_similarity_threshold = parent_similarity_threshold
        self.events: list[LineageEvent] = []

    def assign_lineage(self, clusters: dict[str, NarrativeCluster]) -> None:
        items = list(clusters.values())
        for child in items:
            if child.lineage_parent:
                continue
            parent_id = None
            parent_sim = 0.0
            for candidate in items:
                if candidate.cluster_id == child.cluster_id:
                    continue
                if candidate.first_seen >= child.first_seen:
                    continue
                sim = cosine_similarity(candidate.centroid, child.centroid)
                if sim > parent_sim:
                    parent_id, parent_sim = candidate.cluster_id, sim
            if parent_id and parent_sim >= self.parent_similarity_threshold:
                child.lineage_parent = parent_id
                self.events.append(
                    LineageEvent(
                        parent_cluster_id=parent_id,
                        child_cluster_id=child.cluster_id,
                        relation="evolved",
                        similarity=round(parent_sim, 3),
                    )
                )
