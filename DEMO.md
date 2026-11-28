# FinScope demo runbook

This is the shortest reproducible demonstration of the four research capabilities and the local big-data stack.

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start_wsl.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\run_pig_wsl.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\run_spark_batch_wsl.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\replay_wsl.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\run_streaming_wsl.ps1 -Once
python -m streamlit run app/Home.py
```

Then visit:

1. **Markets** to inspect a public Coinbase candle feed and cumulative returns.
2. **Event Impact** to upload a price CSV and align an event date to actual sessions.
3. **Hypothesis Lab** to classify a Pearson/Spearman association on an aligned CSV.
4. **Relationship Explorer** to compare numeric co-movement.
5. **Portfolio Lab** to calculate a hypothetical weighted return path.
6. **Data & Pipeline** to verify the actual evidence artifacts.

For infrastructure verification, inspect HDFS at http://localhost:9870 and YARN at http://localhost:8088 while a Pig or Spark job is running.

