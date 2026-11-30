#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
BUILD="$FINSCOPE_RUNTIME/java-build"
CLASSES="$BUILD/classes"
JAR="$BUILD/finscope-java-pipeline.jar"
mkdir -p "$CLASSES"
rm -rf "$CLASSES"/* "$JAR"
HADOOP_CP="$HADOOP_HOME/share/hadoop/common/*:$HADOOP_HOME/share/hadoop/common/lib/*:$HADOOP_HOME/share/hadoop/hdfs/*:$HADOOP_HOME/share/hadoop/hdfs/lib/*:$HADOOP_HOME/share/hadoop/mapreduce/*:$HADOOP_HOME/share/hadoop/mapreduce/lib/*:$HADOOP_HOME/share/hadoop/yarn/*:$HADOOP_HOME/share/hadoop/yarn/lib/*"
PIG_CP="$PIG_HOME/pig-0.18.0-core-h3.jar:$PIG_HOME/lib/*"
SPARK_CP="$SPARK_HOME/jars/*"
SOURCE_FILES=$(find "$FINSCOPE_ROOT/src/main/java" -name '*.java' -print)
javac -encoding UTF-8 -source 17 -target 17 -cp "$HADOOP_CP:$PIG_CP:$SPARK_CP" -d "$CLASSES" $SOURCE_FILES
jar cf "$JAR" -C "$CLASSES" .
echo "$JAR"
