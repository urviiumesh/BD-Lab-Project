# FinScope 10-minute demonstration

1. Launch with `python -m streamlit run app/Home.py` and leave the sidebar in **demo** mode so every number is reproducible.
2. On Overview, explain normalized performance: each series starts at 100, so the chart compares percentage growth rather than price levels.
3. Open Markets and compare annualized return, volatility, drawdown and Sharpe. Point out that the metrics are historical descriptions.
4. Open Economics. If live public data is reachable, show BLS and Treasury source labels. If not, show the honest empty state; do not substitute unrelated data.
5. Open Event Impact and choose the COVID shock reference. Explain why the window is descriptive rather than causal.
6. Open Hypothesis Lab. Show correlation, regression, sample size and the conservative verdict/caveats.
7. Open Relationship Explorer and discuss how return correlations can cluster.
8. Open Portfolio Lab, adjust weights, and show how diversification changes the path and drawdown.
9. Open Learn Finance and switch Beginner/Advanced to demonstrate progressive disclosure.
10. Finish in Data & Pipeline. Explain that this MVP reports real provider stages and labels HDFS/Pig/Spark as unverified until genuine local jobs run.

## Viva prompts

1. Why normalize prices? To compare percentage growth across different price levels.
2. What is a return? A period-over-period percentage change.
3. Why annualize volatility? To put daily variation on a common yearly scale.
4. What is drawdown? Decline from a prior peak.
5. What does correlation prove? Co-movement in a sample, not causation.
6. Why use event windows? To organize observed movement around a dated reference.
7. What is look-ahead bias? Using information that was unavailable at the decision time.
8. Why show source dates? Macro observations can be revised and markets trade on release timing.
9. Why keep demo mode? For deterministic offline teaching and smoke tests.
10. What would HDFS do? Store raw/processed distributed files.
11. What would Pig do? Express bounded batch transformations in Pig Latin.
12. What would Spark do? Run scalable SQL/dataframe analytics and streaming.
13. Why no fabricated job IDs? Evidence must come from actual runtimes.
14. What is a yield curve? Rates by maturity.
15. Why can bonds fall when yields rise? Existing lower-coupon cash flows become less attractive.
16. What does Sharpe compare? Excess return per unit of return volatility under an assumed risk-free rate.
17. Why are macro joins difficult? Frequencies, calendars, releases and revisions differ.
18. What is a point-in-time dataset? A record of what was known at the historical decision time.
19. Does a high R² make a trading rule? No; it is in-sample explanatory fit.
20. How would you extend FinScope? Add provider adapters and configurations without changing the UI contract.
