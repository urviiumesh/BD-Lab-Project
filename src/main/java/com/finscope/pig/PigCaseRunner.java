package com.finscope.pig;

import org.apache.pig.Main;

/**
 * Java entry point for Pig. Pig Latin remains the declarative transformation,
 * but it is launched from Java on the same local Java 17 runtime as Hadoop.
 */
public final class PigCaseRunner {
    private PigCaseRunner() {}

    public static void main(String[] args) throws Exception {
        if (args.length != 3) {
            System.err.println("Usage: PigCaseRunner <input> <output> <pig-script>");
            System.exit(2);
        }
        Main.main(new String[] {
            "-x", "mapreduce",
            "-param", "INPUT=" + args[0],
            "-param", "OUTPUT=" + args[1],
            "-f", args[2]
        });
    }
}
