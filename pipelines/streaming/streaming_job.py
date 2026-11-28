"""File-backed Spark Structured Streaming job for HDFS replay/live batches."""
import argparse
import json
import os
import time
from datetime import datetime, timezone

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType, StringType, StructField, StructType


def args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--evidence-output", required=True)
    parser.add_argument("--interval-seconds", type=int, default=5)
    parser.add_argument("--duration-seconds", type=int, default=0)
    parser.add_argument("--once", action="store_true")
    return parser.parse_args()


def write_evidence(path, value):
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, sort_keys=True)


def main():
    config = args()
    spark = (
        SparkSession.builder.appName("FinScopeStructuredStreamingReplay")
        .config("spark.sql.session.timeZone", "UTC")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    schema = StructType(
        [
            StructField("event_id", StringType(), False),
            StructField("symbol", StringType(), False),
            StructField("event_time", StringType(), False),
            StructField("open", DoubleType(), True),
            StructField("high", DoubleType(), True),
            StructField("low", DoubleType(), True),
            StructField("close", DoubleType(), False),
            StructField("volume", DoubleType(), True),
            StructField("source", StringType(), True),
            StructField("data_label", StringType(), True),
        ]
    )
    incoming = (
        spark.readStream.format("csv")
        .option("header", "true")
        .schema(schema)
        .option("maxFilesPerTrigger", 1)
        .load(config.input)
        .withColumn("event_time", F.to_timestamp("event_time"))
        .filter(F.col("event_id").isNotNull())
        .filter(F.col("close") > 0)
        .withWatermark("event_time", "10 minutes")
        .dropDuplicates(["event_id"])
    )
    metrics = (
        incoming.groupBy(F.window("event_time", "1 minute"), "symbol")
        .agg(
            F.count("*").alias("events"),
            F.avg("close").alias("average_close"),
            F.min("close").alias("minimum_close"),
            F.max("close").alias("maximum_close"),
            F.sum("volume").alias("total_volume"),
            F.max("event_time").alias("last_event_time"),
        )
        .select(
            F.col("window.start").alias("window_start"),
            F.col("window.end").alias("window_end"),
            "symbol", "events", "average_close", "minimum_close",
            "maximum_close", "total_volume", "last_event_time",
        )
    )
    writer = metrics.writeStream.format("parquet").outputMode("append").option("path", config.output).option("checkpointLocation", config.checkpoint)
    if config.once:
        query = writer.trigger(availableNow=True).start()
        query.awaitTermination()
    else:
        query = writer.trigger(processingTime=f"{max(1, config.interval_seconds)} seconds").start()
        started = time.time()
        while query.isActive:
            if config.duration_seconds > 0 and time.time() - started >= config.duration_seconds:
                query.stop()
                break
            time.sleep(5)
    progress = query.lastProgress or {}
    evidence = {
        "status": "success" if not query.exception() else "failed",
        "spark_version": spark.version,
        "input": config.input,
        "output": config.output,
        "checkpoint": config.checkpoint,
        "once": config.once,
        "last_progress": progress,
        "exception": str(query.exception()) if query.exception() else None,
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    write_evidence(config.evidence_output, evidence)
    print(json.dumps(evidence, sort_keys=True))
    spark.stop()
    if evidence["status"] != "success":
        raise RuntimeError(evidence["exception"] or "Structured Streaming query failed")


if __name__ == "__main__":
    main()
