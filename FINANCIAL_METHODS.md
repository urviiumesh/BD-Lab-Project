# Financial methods

## Returns

Simple return is `P_t / P_(t-1) - 1`. The application computes returns from observed prices and keeps the first observation missing rather than treating it as zero. Cumulative return compounds the observed simple returns.

## Event study

The Event Impact page maps an event date to the nearest available market sessions and displays the observed price path within a selected pre/post window. It intentionally does not label the move causal. A defensible event study also needs a benchmark, a clearly specified estimation window, competing events, and an appropriate expected-return model.

## Hypothesis testing

The Hypothesis Lab supports Pearson and Spearman association tests on an uploaded aligned dataset. It reports sample size, p-value and a classification that accounts for direction, minimum observations and statistical evidence. Correlation is not causation, and monthly macro observations must not be copied across daily rows without an explicit modeling decision.

## Portfolio lab

Portfolio Lab applies user-entered weights to uploaded aligned return columns and compounds the resulting weighted return series. It is a research calculator: it does not include fees, slippage, taxes, liquidity constraints or a suitability assessment.

