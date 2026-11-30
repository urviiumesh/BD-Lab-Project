package com.finscope.hadoop;

import java.io.IOException;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.NullWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;

/**
 * Hadoop Java MapReduce stage for the Night Market case file.
 *
 * The mapper keys every real FRED observation by case id. The reducer emits a
 * de-duplicated, ordered case stream for Pig and Spark to consume. Hadoop is
 * doing the actual distributed file processing; this is not a Python wrapper.
 */
public final class CaseMapReduce {
    private CaseMapReduce() {}

    public static final class CaseMapper extends Mapper<LongWritable, Text, Text, Text> {
        private final Text caseKey = new Text();

        @Override
        protected void map(LongWritable offset, Text line, Context context)
                throws IOException, InterruptedException {
            String value = line.toString().trim();
            if (value.isEmpty() || value.startsWith("case_id,")) {
                return;
            }
            int separator = value.indexOf(',');
            if (separator <= 0) {
                context.getCounter("NIGHT_MARKET", "MALFORMED_ROWS").increment(1);
                return;
            }
            caseKey.set(value.substring(0, separator));
            context.write(caseKey, new Text(value));
        }
    }

    public static final class CaseReducer extends Reducer<Text, Text, NullWritable, Text> {
        @Override
        protected void reduce(Text caseId, Iterable<Text> rows, Context context)
                throws IOException, InterruptedException {
            String previous = null;
            for (Text row : rows) {
                String value = row.toString();
                if (!value.equals(previous)) {
                    context.write(NullWritable.get(), row);
                    context.getCounter("NIGHT_MARKET", "ROWS_WRITTEN").increment(1);
                    previous = value;
                } else {
                    context.getCounter("NIGHT_MARKET", "DUPLICATE_ROWS").increment(1);
                }
            }
        }
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            System.err.println("Usage: CaseMapReduce <input> <output>");
            System.exit(2);
        }
        Configuration configuration = new Configuration();
        configuration.set("mapreduce.output.textoutputformat.separator", "");
        Job job = Job.getInstance(configuration, "FinScope Night Market Hadoop Java cases");
        job.setJarByClass(CaseMapReduce.class);
        job.setMapperClass(CaseMapper.class);
        job.setReducerClass(CaseReducer.class);
        job.setMapOutputKeyClass(Text.class);
        job.setMapOutputValueClass(Text.class);
        job.setOutputKeyClass(NullWritable.class);
        job.setOutputValueClass(Text.class);
        job.setNumReduceTasks(1);
        FileInputFormat.addInputPath(job, new Path(args[0]));
        FileOutputFormat.setOutputPath(job, new Path(args[1]));
        System.exit(job.waitForCompletion(true) ? 0 : 1);
    }
}
