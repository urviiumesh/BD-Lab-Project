package com.finscope.spark;

import org.apache.spark.sql.Dataset;
import org.apache.spark.sql.Row;
import org.apache.spark.sql.SparkSession;
import org.apache.spark.sql.types.DataTypes;
import org.apache.spark.sql.types.StructField;
import org.apache.spark.sql.types.StructType;

import org.apache.spark.sql.expressions.Window;
import org.apache.spark.sql.expressions.WindowSpec;

import static org.apache.spark.sql.functions.abs;
import static org.apache.spark.sql.functions.avg;
import static org.apache.spark.sql.functions.col;
import static org.apache.spark.sql.functions.count;
import static org.apache.spark.sql.functions.max;
import static org.apache.spark.sql.functions.min;
import static org.apache.spark.sql.functions.round;
import static org.apache.spark.sql.functions.sum;
import static org.apache.spark.sql.functions.when;

/**
 * Spark SQL batch stage implemented in Java. It calculates the clue metrics
 * that the Night Market game displays, while keeping the hidden target in a
 * separate output column for the reveal phase.
 */
public final class JavaSparkGameMetrics {
    private JavaSparkGameMetrics() {}

    public static void main(String[] args) {
        if (args.length != 2) {
            System.err.println("Usage: JavaSparkGameMetrics <input> <output>");
            System.exit(2);
        }
        SparkSession spark = SparkSession.builder()
                .appName("FinScope Night Market Java Spark Metrics")
                .config("spark.sql.session.timeZone", "UTC")
                .getOrCreate();
        spark.sparkContext().setLogLevel("WARN");

        StructType schema = new StructType(new StructField[] {
            new StructField("case_id", DataTypes.StringType, false, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("case_title", DataTypes.StringType, false, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("case_intro", DataTypes.StringType, false, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("decision_date", DataTypes.StringType, false, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("history_date", DataTypes.StringType, false, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("history_index", DataTypes.IntegerType, false, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("sp500", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("vix", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("fed_funds", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("return_1d", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("return_5d", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("return_20d", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("vol_5d", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("vol_20d", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("vix_change_5d", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("target_date", DataTypes.StringType, false, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("target_close", DataTypes.DoubleType, false, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("target_return", DataTypes.DoubleType, false, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("target_vix", DataTypes.DoubleType, false, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("target_direction", DataTypes.StringType, false, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("source", DataTypes.StringType, false, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("source_url", DataTypes.StringType, false, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("asset_code", DataTypes.StringType, false, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("asset_label", DataTypes.StringType, false, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("ust10y", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("curve_2s10s", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("wti", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("cpi_yoy", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("unemployment", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            // Added by the Pig stage.
            new StructField("win_low", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("win_high", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("range_pos", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("daily_sigma", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty()),
            new StructField("move_z", DataTypes.DoubleType, true, org.apache.spark.sql.types.Metadata.empty())
        });

        Dataset<Row> input = spark.read()
                // Pig emits a headerless, typed record stream. The schema is
                // explicit so the hidden target stays numeric and auditable.
                .option("header", "false")
                .schema(schema)
                .csv(args[0]);
        Dataset<Row> metrics = input.groupBy(col("case_id"), col("case_title"), col("decision_date"))
                .agg(
                    count("history_date").alias("history_rows"),
                    round(min("sp500"), 4).alias("history_low"),
                    round(max("sp500"), 4).alias("history_high"),
                    round(avg("vix"), 4).alias("average_vix"),
                    round(max("vix"), 4).alias("peak_vix"),
                    round(avg("return_1d"), 8).alias("average_daily_return"),
                    round(max("vol_20d"), 8).alias("peak_annualized_volatility"),
                    round(max(abs(col("return_1d"))), 8).alias("largest_daily_move"),
                    sum(when(col("return_1d").gt(0), 1).otherwise(0)).alias("up_days")
                );

        // Spark window functions: running peak and drawdown inside each case
        // window. The deepest drawdown teaches how far a market had already
        // fallen before the decision close.
        WindowSpec running = Window.partitionBy("case_id").orderBy("history_index")
                .rowsBetween(Window.unboundedPreceding(), Window.currentRow());
        Dataset<Row> drawdowns = input
                .withColumn("running_peak", max("sp500").over(running))
                .withColumn("drawdown", col("sp500").divide(col("running_peak")).minus(1.0))
                .groupBy("case_id")
                .agg(round(min("drawdown"), 8).alias("max_drawdown"));
        metrics = metrics.join(drawdowns, "case_id");

        // Join the aggregate clue metrics back to the last visible row. The
        // target columns remain available for the game reveal after a guess.
        Dataset<Row> lastVisible = input.filter(col("history_index").equalTo(30));
        Dataset<Row> result = lastVisible.join(metrics, new String[] {"case_id", "case_title", "decision_date"}, "left");
        result.write().mode("overwrite").option("header", "true").csv(args[1]);
        System.out.println("JAVA_SPARK_ROWS=" + result.count());
        System.out.println("JAVA_SPARK_CASES=" + result.select("case_id").distinct().count());
        spark.stop();
    }
}
