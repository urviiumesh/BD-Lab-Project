# Architecture

```text
Public APIs / local CSV
        |
        v
data/raw + HDFS /finscope/bronze
        |
        +--> Pig MapReduce --> /finscope/silver/market and market_events
        |                         |
        |                         v
        +--------------------> Spark SQL batch --> /finscope/gold
        |
        +--> replay files --> Spark Structured Streaming
                                  |
                                  +--> watermark + dedup + aggregation
                                  +--> /finscope/gold/stream_metrics
                                  +--> /finscope/checkpoints/stream_metrics

Streamlit UI <--- data/processed/*_evidence.json and provider adapters
```

## Runtime

The runtime is a single WSL2 Ubuntu node. Hadoop provides HDFS and YARN; Pig submits MapReduce jobs to YARN; Spark runs locally against the same HDFS namespace. This is intentionally small enough for a laptop while preserving the data-plane boundaries used in a larger deployment.

## Storage zones

- `bronze`: source-shaped files copied from public or explicitly labelled fixture inputs.
- `silver`: Pig-cleaned records and joined market-event records, partitioned by run id.
- `gold`: Spark returns, correlations, portfolio summaries, and streaming metrics.
- `stream`: replay input files for the Structured Streaming demonstration.
- `checkpoints`: Spark checkpoint state; never delete during a continuing stream.

## Evidence

Each wrapper writes a compact JSON status artifact to `data/processed/`. The Streamlit Data & Pipeline page reads both `data/evidence/` and `data/processed/` and displays only artifacts that exist.

