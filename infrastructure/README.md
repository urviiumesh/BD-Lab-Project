# Native Windows big-data layer

This directory contains the pinned Hadoop 3.3.6, Pig 0.18.0, Spark 3.5.3 and
JDK 17 configuration used by the PowerShell entry points. The archives are
downloaded into `.tools` by `scripts/setup_local.ps1`; they are intentionally
not committed to Git.

Hadoop runs in one-machine pseudo-distributed mode: NameNode, DataNode,
ResourceManager and NodeManager are separate local JVMs. Hadoop's Windows
native filesystem helper is downloaded only when required by the Windows
distribution. The helper is not a service and is not used as a replacement for
HDFS.

The checked-in `data/sample` rows are a clearly labelled demo fixture. The
setup script also downloads raw public Coinbase candles and US Treasury yield
curve CSV data when network access is available.
