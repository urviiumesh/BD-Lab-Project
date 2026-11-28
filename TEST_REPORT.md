# Test report

Last verified during the local rebuild:

- `python -m pytest -q`: 14 passed.
- `python -m compileall -q app analytics ingestion pipelines tests`: passed.
- Hadoop health: HDFS reports one live DataNode; YARN reports one RUNNING NodeManager.
- Pig: three YARN MapReduce stages completed successfully; market records written to HDFS and joined output generated.
- Spark SQL batch: completed successfully with Spark 3.5.6, reading the latest Pig records path and processing 350 BTC-USD rows.
- Spark Structured Streaming: completed a file replay with three batches, 75 deduplicated state rows, watermarking and an HDFS checkpoint.
- Streamlit: local health endpoint returned `ok`; Overview, Markets, Learn Finance, and Data & Pipeline were opened with browser automation. Data & Pipeline displayed the pipeline evidence artifacts.

Expected non-fatal runtime warnings include missing Hadoop `log4j.properties` and the standard native Hadoop library warning on WSL2. They do not change the successful job statuses.

