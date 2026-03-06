# Real-Time Viral Narrative Detection System

This repository contains a production-oriented Python architecture for early detection of emerging online narratives and memes within the first 10–50 posts.

## Implemented capabilities

- **Unified ingestion layer** for Twitter/X, Reddit, and TikTok payloads.
- **Normalization** into one canonical `UnifiedPost` schema.
- **Deduplication + noise filtering** with exact and near-duplicate detection.
- **Embedding generation** using a dependency-light fallback embedder (with clear production replacement points).
- **Online semantic clustering** for small, fast-forming narrative groups.
- **Trend scoring engine** with novelty, velocity, influencer, sentiment/tone, and viral potential.
- **Narrative evolution tracking** (parent/child lineage detection).
- **Cross-platform propagation boost** in final viral scoring.
- **Dashboard-ready JSON output** with growth-stage predictions (`early`, `growing`, `viral`).

## Architecture map

- `src/viral_narrative/normalization.py`: source-specific normalization
- `src/viral_narrative/filtering.py`: dedupe and spam filtering
- `src/viral_narrative/embedding.py`: embedding + cosine helpers
- `src/viral_narrative/clustering.py`: online semantic clustering
- `src/viral_narrative/scoring.py`: scoring engine
- `src/viral_narrative/evolution.py`: lineage detection
- `src/viral_narrative/pipeline.py`: end-to-end orchestration
- `src/viral_narrative/sources.py`: source connector stubs
- `run_demo.py`: runnable demo producing dashboard JSON

## Run

```bash
python run_demo.py
```

The default connectors are mocked/stubbed so the pipeline can execute without API credentials.

## Production integration notes

1. Replace `SourceCollector` methods with live collectors:
   - Twitter: `snscrape`, `twikit`, or Playwright scraper.
   - Reddit: official API wrapper (PRAW/asyncpraw).
   - TikTok: Playwright-based scraping.
2. Replace `EmbeddingService.embed_text` with OpenAI/Cohere/SentenceTransformer embeddings.
3. Persist normalized posts to MongoDB and vectors to FAISS/Chroma/Weaviate.
4. Execute ingestion every 5–15 minutes and dashboard refresh every 15–30 minutes.
