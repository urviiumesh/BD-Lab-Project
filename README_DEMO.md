# Night Market demo

## 90-second run

From `D:\FinTech`:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_game_pipeline_wsl.ps1
python -m streamlit run app/Home.py
```

Open http://localhost:8501.

## Play the round

1. Read the news desk and switch between the two interpretations. Use the beginner guide to look up terms and turn a hypothetical percentage move into index points.
2. Use the Finance Academy in the sidebar to learn the terms. Return to the case and compare the index chart with VIX, Treasury yields or crude oil. Use the investigation prompt to decide what evidence supports your forecast.
3. Type a next-close prediction into the number field. This is deliberately not a multiple-choice quiz.
4. Press **Lock prediction**.
5. Read the reveal for the named event, dates, sources, actual close, signed error, and score. If you miss, use the hint to reconsider your direction or the size of the move before replaying.
6. Press **Next case** to move to a different historical market regime or **Replay case** to test the same evidence again.

## Scoring rules

The score is deterministic and visible in the reveal:

- Absolute close error under 0.50%: 100 accuracy points.
- Under 1.00%: 80 points.
- Under 2.00%: 55 points.
- Under 4.00%: 25 points.
- Otherwise: 0 accuracy points.
- Correct up/down direction: +20 points.
- A streak increments only when the player scores at least 55 points.

The reveal shows your signed error and compares it with a forecast that simply repeats the last close. Replays are practice and do not add to your score.

## What to point out in a review

- The player never uploads data. The case is ready on first load.
- The numbers are real FRED snapshots, not generated demo data.
- The UI hides the target until the player locks the forecast.
- The game is backed by a real local pipeline: Java Hadoop MapReduce → Pig Latin through a Java runner → Java Spark SQL.
- The app is intentionally minimal: one case room, one chart, one prediction action, one reveal.

## Troubleshooting

If the UI is empty after cloning, run the pipeline command again. If WSL2 is not installed, run `wsl --install -d Ubuntu`, restart Windows if requested, then run `setup_wsl.ps1`.
