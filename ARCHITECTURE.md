# Architecture

```mermaid
flowchart LR
  P[Public providers] --> A[Provider adapters]
  A --> S[Shared date/symbol/value schema]
  S --> M[Analytics functions]
  M --> U[Streamlit research desk]
  S -. optional academic path .-> H[HDFS]
  H --> PG[Pig batch]
  PG --> SP[Spark batch / streaming]
  SP --> U
```

The delivered MVP runs the provider and analytics path locally. HDFS, Pig and Spark remain explicit optional extension points, with a verification script that reports binary availability rather than fabricating successful execution.
