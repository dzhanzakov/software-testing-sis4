# SIS 4 - Simple performance test

Load test of a small local HTTP server, using Locust. Everything runs on `127.0.0.1`.
Never point this at a system you do not own.

## Files

| File | What it is |
|---|---|
| `target.py` | The system under test. Handout version with one change: `WORK_SECONDS` 0.05 -> 0.1 |
| `locustfile.py` | The workload model (70% `GET /items`, 30% `GET /items/[id]`, think time 0.5-1.5 s) |
| `PREDICTION.md` | Prediction and performance requirement, written before the runs |
| `run_all.py` | Starts the target, runs Locust headless at 25/40/50/75/100 users, writes `results/` |
| `summarize.py` | Builds `results/results_table.md` from the Locust CSVs |
| `REPORT.md` | Results, analysis, conclusion |
| `AI_APPENDIX.md` | AI use disclosure |

## Reproduce

Needs Python 3.10+.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python run_all.py        # about 7 minutes; do not run anything heavy meanwhile
python summarize.py
```

`run_all.py` refuses to start if port 8000 is already in use, so a leftover
`target.py` or Locust cannot contaminate a run.

## Test conditions

- Machine: Intel Core i5-12450H, 16 GB RAM, Windows 11. Target and load generator share
  the machine. See `results/conditions.json` for the exact Python/Locust versions and times.
- Data: none. The target is stateless and returns a fixed small JSON body.
- Load profile: closed model, N concurrent virtual users, each looping
  GET /items (70%) or GET /items/42 (30%) with 0.5-1.5 s think time.
- Ramp: 10 users/s. Statistics are reset once all users are spawned (`--reset-stats`),
  so the numbers cover the steady state only.
- Duration: 60 s measured per load level, one run per level, 5 s pause between runs.
- Percentiles come from Locust's own CSV (`*_stats.csv`). They are never averaged
  across runs.
