from __future__ import annotations

import json

from src.viral_narrative import SourceCollector, ViralNarrativeDetectionSystem


def main() -> None:
    collector = SourceCollector()
    system = ViralNarrativeDetectionSystem(influencer_handles={"micro_creator", "trend_scout"})
    system.scoring.register_author_impact("micro_creator", 68)
    system.scoring.register_author_impact("trend_scout", 74)

    all_posts = []
    for source, payloads in [
        ("twitter", collector.fetch_twitter()),
        ("reddit", collector.fetch_reddit()),
        ("tiktok", collector.fetch_tiktok()),
    ]:
        all_posts.extend(system.ingest_raw_posts(source, payloads))

    alerts = system.process_posts(all_posts)
    dashboard_payload = system.to_dashboard_json(alerts)
    print(json.dumps(dashboard_payload, indent=2))


if __name__ == "__main__":
    main()
