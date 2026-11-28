# FinScope contributor notes

## Scope

FinScope is a local financial and economic intelligence laboratory. The supported runtime is Windows with WSL2 Ubuntu running a single-node Hadoop 3.5.0, Pig 0.18.0, and Spark 3.5.6 stack. Docker is intentionally not part of the product workflow.

## Local development

Use the PowerShell wrappers in `scripts/` from the repository root. The first-time setup is `powershell -ExecutionPolicy Bypass -File .\scripts\setup_wsl.ps1`; start services with `start_wsl.ps1`; the UI is `python -m streamlit run app/Home.py`.

## Data integrity

Do not fabricate observations. Provider adapters must preserve source URL, retrieval time, unit, frequency and provider errors. Test fixtures are labelled as demo fixtures. Generated raw data, logs and runtime downloads are ignored by Git.

## Pipeline order

1. `start_wsl.ps1` starts HDFS, YARN and the MapReduce JobHistory server.
2. `run_pig_wsl.ps1` runs Pig cleaning and the market-event join.
3. `run_spark_batch_wsl.ps1` reads Pig's latest cleaned market records.
4. `replay_wsl.ps1` creates local HDFS file-stream batches.
5. `run_streaming_wsl.ps1 -Once` runs Spark Structured Streaming with a durable HDFS checkpoint.

Keep `data/processed/*.json` evidence artifacts current when changing pipeline behavior. Run `python -m pytest -q` before committing.

