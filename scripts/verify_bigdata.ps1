param([switch]$Strict)
Write-Host "FinScope big-data verification (truthful capability check)"
$checks = @(
  @{Name="HDFS"; Cmd="hdfs"},
  @{Name="Pig"; Cmd="pig"},
  @{Name="Spark"; Cmd="spark-submit"}
)
$missing = 0
foreach ($check in $checks) {
  $found = Get-Command $check.Cmd -ErrorAction SilentlyContinue
  if ($found) { Write-Host ("{0}: available at {1}" -f $check.Name, $found.Source) }
  else { Write-Host ("{0}: not installed or not on PATH" -f $check.Name); $missing++ }
}
if ($missing -gt 0 -and $Strict) { exit 1 }
Write-Host "No job is claimed to have run by this check; execute the documented Hadoop/Pig/Spark commands when those runtimes are installed."
