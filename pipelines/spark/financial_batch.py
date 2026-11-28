"""Spark SQL batch analytics for FinScope market observations.

This job intentionally reads from HDFS and writes Parquet/CSV to HDFS. It does
not use pandas or fabricate observations. The input schema is explicit and the
source/data_label columns are preserved for provenance.
"""
import argparse
import json
from datetime import datetime, timezone

from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType, StringType, StructField, StructType


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--returns-output", required=True)
    parser.add_argument("--correlations-output", required=True)
    parser.add_argument("--summary-output", required=True)
    parser.add_argument("--has-header", choices=["true", "false"], default="true")
    parser.add_argument("--evidence-output")
    return parser.parse_args()


def main():
    args = parse_args()
    spark = (
        SparkSession.builder.appName("FinScopeFinancialBatch")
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
    raw = spark.read.option("header", args.has_header).schema(schema).csv(args.input)
    clean = (
        raw.withColumn("event_time", F.to_timestamp("event_time"))
        .filter(F.col("event_id").isNotNull())
        .filter(F.col("symbol").isNotNull())
        .filter(F.col("event_time").isNotNull())
        .filter(F.col("close") > 0)
        .dropDuplicates(["event_id"])
    )
    window = Window.partitionBy("symbol").orderBy("event_time")
    returns = (
        clean.withColumn("previous_close", F.lag("close").over(window))
        .withColumn(
            "simple_return",
            F.when(F.col("previous_close") > 0, F.col("close") / F.col("previous_close") - F.lit(1.0)),
        )
        .withColumn("event_date", F.to_date("event_time"))
    )
    summary = (
        returns.groupBy("symbol")
        .agg(
            F.count("*").alias("observations"),
            F.count("simple_return").alias("return_observations"),
            F.avg("simple_return").alias("average_daily_return"),
            F.stddev_samp("simple_return").alias("daily_volatility"),
            F.min("close").alias("min_close"),
            F.max("close").alias("max_close"),
            F.sum("volume").alias("total_volume"),
        )
        .withColumn("computed_at_utc", F.lit(datetime.now(timezone.utc).isoformat()))
    )
    symbols = [row["symbol"] for row in returns.select("symbol").distinct().collect()]
    correlation_rows = []
    for index, left_symbol in enumerate(symbols):
        for right_symbol in symbols[index + 1 :]:
            left = returns.filter(F.col("symbol") == left_symbol).select(
                "event_date", F.col("simple_return").alias("left_return")
            )
            right = returns.filter(F.col("symbol") == right_symbol).select(
                "event_date", F.col("simple_return").alias("right_return")
            )
            joined = left.join(right, "event_date", "inner").dropna()
            observations = joined.count()
            correlation = joined.stat.corr("left_return", "right_return") if observations >= 2 else None
            correlation_rows.append((left_symbol, right_symbol, observations, correlation))
    # Spark's public type objects are used here instead of relying on inferred
    # Python integers, which can vary between Spark/Python versions.
    from pyspark.sql.types import LongType

    correlation_schema = StructType(
        [
            StructField("left_symbol", StringType(), False),
            StructField("right_symbol", StringType(), False),
            StructField("overlapping_observations", LongType(), False),
            StructField("pearson_return_correlation", DoubleType(), True),
        ]
    )
    correlations = spark.createDataFrame(correlation_rows, correlation_schema)
    summary.write.mode("overwrite").parquet(args.summary_output)
    returns.write.mode("overwrite").parquet(args.returns_output)
    correlations.write.mode("overwrite").option("header", "true").csv(args.correlations_output)
    result = {
        "status": "success",
        "spark_version": spark.version,
        "input": args.input,
        "input_has_header": args.has_header,
        "rows": clean.count(),
        "symbols": symbols,
        "returns_output": args.returns_output,
        "correlations_output": args.correlations_output,
        "summary_output": args.summary_output,
        "computed_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    if args.evidence_output:
        with open(args.evidence_output, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2, sort_keys=True)
    print(json.dumps(result, sort_keys=True))
    spark.stop()


if __name__ == "__main__":
    main()
