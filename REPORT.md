# SIS 4 - Performance test report

## 1. Target

`target.py` from the handout, with one change: `WORK_SECONDS` 0.05 -> **0.1** (every request
takes twice as long). `WORKERS` stays 5, so the theoretical capacity falls from 100 to
5 / 0.1 = **50 req/s**. The server is stateless and returns a small fixed JSON body for any path.

## 2. Workload model

Closed model: N concurrent virtual users, each looping: pick an operation, wait 0.5-1.5 s
(mean 1.0 s). 70% `GET /items`, 30% `GET /items/42`. **Source: assumed.** I have no analytics;
the 7:3 ratio and the think time are the handout's defaults. Both endpoints cost the same on
this target, so the mix does not affect capacity.

## 3. Performance requirement (fixed in PREDICTION.md before the run)

With **40 concurrent users** on **GET /items**: p95 under **250 ms**, p99 under **400 ms**, error
rate under **1%**, sustained for **60 s**, on **a Windows 11 laptop (i5-12450H, 16 GB) with target
and Locust on the same machine over 127.0.0.1**, with **no stored data (fixed JSON response)**.

## 4. Test conditions

Locust 2.48.0, Python 3.11.9, Windows 11. Headless, spawn rate 10 users/s, statistics reset
after all users were spawned (`--reset-stats`), then 60 s measured per level. One run per level,
5 s pause between runs. Target and load generator on the same machine. Full details:
`results/conditions.json`; raw data: `results/users_*_stats*.csv`.

## 5. Results

All requests, one run per row (from `results/results_table.md`, which reads Locust's CSVs directly):

| Users | Requests | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Mean (ms) | Error rate |
|---|---|---|---|---|---|---|---|
| 25 | 1364 | 22.6 | 101 | 110 | 140 | 105 | 0.00% |
| 40 | 2168 | 35.8 | 101 | 170 | 210 | 117 | 0.00% |
| 50 | 2662 | 44.0 | 130 | 210 | 250 | 137 | 0.00% |
| 75 | 2987 | 49.5 | 520 | 630 | 680 | 519 | 0.00% |
| 100 | 2986 | 49.5 | 1000 | 1100 | 1200 | 1018 | 0.00% |

The mean is shown beside the percentiles, not instead of them.

**Throughput is not offered load.** If nothing queued, N users would offer about N / 1.1 req/s:
about 68 at 75 users and 91 at 100 users. The server completed 49.5 in both cases. The gap
is the queue, and it shows up as latency, not as errors.

**Requirement check (GET /items, 40 users):** p95 170 ms (< 250), p99 220 ms (< 400),
errors 0% (< 1%), 60 s. **Met.** Caveat: this row rests on 1511 requests in one run, so the
p99 is based on about 15 slow samples, and Locust rounds percentiles to two significant digits.

## 6. Prediction vs. result

| Users | Throughput pred / actual | p50 pred / actual | p95 pred / actual | p99 pred / actual |
|---|---|---|---|---|
| 25 | 22 / 22.6 | 105 / 101 | 130 / 110 | 160 / 140 |
| 40 | 36 / 35.8 | 110 / 101 | 200 / 170 | 280 / 210 |
| 50 | 43 / 44.0 | 150 / 130 | 400 / 210 | 550 / 250 |
| 75 | 48 / 49.5 | 550 / 520 | 750 / 630 | 850 / 680 |
| 100 | 48 / 49.5 | 1050 / 1000 | 1300 / 1100 | 1450 / 1200 |

Knee: predicted about 53 users. The data show the throughput bending between 50 and 75 users
and flat from 75 up, so the prediction is consistent, but my levels cannot place the knee more
precisely than "between 50 and 75" (see Conclusion).

**What I got right.** The model (capacity = WORKERS / WORK_SECONDS, then Little's Law) works.
Below the saturation point throughput is within ~3% of predicted. Little's Law R = N / X - Z,
with Z = 1.0 s, reproduces the measured *mean* response time at every level from the measured
throughput: 25 users: 0.106 s predicted vs 105 ms measured; 50: 0.136 vs 137; 75: 0.515 vs 519;
100: 1.02 vs 1018. This is also an internal consistency check on the data.

**Where I was wrong, and why.**

1. *Capacity was slightly under-predicted (48 vs 49.5 measured).* I added about 4 ms of overhead,
   because in the practice run on the 0.05 s target the median was 54 ms. Here the median at
   25 users is 101 ms, i.e. about 1 ms of overhead, and saturated throughput is 99% of the
   theoretical 50. So the 4 ms did not carry over. I did not test why (the practice run used the
   Locust web UI, this one was headless; I did not measure CPU or timer behaviour), so I can
   only say the overhead estimate was taken from a different setup and was wrong for this one.
2. *Tail latencies (p95, p99) were over-predicted, most of all at 50 users: p95 400 vs 210 ms,
   p99 550 vs 250 ms.* My estimate came from textbook open-queue formulas (random arrivals,
   random service times). The real system differs in two ways that both shorten the tail:
   it is a *closed* system (at most N requests can ever be waiting, and a waiting user is not
   generating new load), and the service time is *constant* (`sleep(0.1)`), not random. I also
   guessed that `threading.Semaphore` would wake waiters unfairly and fatten the tail. The data
   do not show that: above the knee p99 is only 1.2-1.3 times the median (680 vs 520 ms at 75
   users). I did not examine the semaphore directly; this is an inference from the percentiles.
3. *Throughput at 50 users (44.0) was close to my 43, but the latency there was much milder than
   I predicted.* At 44 of ~49.5 req/s the server is about 89% busy, and the p95 had only started
   to rise (210 ms, twice the service time). The sharp rise happens between 50 and 75 users.

## 7. Conclusion

**Where is the knee?** Between 50 and 75 users, about 50-55 by calculation: throughput stops
rising at about 49.5 req/s (99% of the theoretical 50, so the 5-slot semaphore is the limit),
and above it each extra user only adds waiting: median 520 ms at 75 users, 1000 ms at 100.
The data show where the knee is *not* (not at or below 40-50 users, not above 75), but I did
not run a level between 50 and 75, so I cannot pin it down further.

**Requirement:** met at 40 users with a wide margin. The same p95/p99 limits would also still
hold at 50 users (210 / 250 ms) and fail at 75 (630 ms p95). So the requirement is satisfied for
loads up to about the knee, and the usable capacity is that of the knee, not of the largest load tested.

**What I would investigate next if this were a real system:**

1. Locate the knee properly: runs at 55, 60, 65 and 70 users, with 3 or more repeats per level
   to get the run-to-run spread. Everything here is a single 60 s run.
2. Confirm the load generator is not the limit: record CPU for Locust and target during the
   runs. Throughput of 99% of theoretical suggests the server is the bottleneck, but I did not measure CPU.
3. Overload behaviour: no errors appeared even at 100 users, only latency up to 1.2 s (max
   1.3 s), because nothing times out or rejects. A real client has a timeout. Add one and see
   at what load errors start, and whether a bounded queue or load shedding would be better
   than unbounded waiting.
4. Find what the "5" is in the real system (thread pool, DB connection pool) and whether it
   can be raised, since it sets the capacity.
5. A longer soak run (30+ min) at about 80% of the knee, to look for drift.

## Limitations

One run per level; 60 s each; same-machine load generator; Locust percentiles are rounded
(two significant digits); the 40-user p99 for `GET /items` rests on about 15 samples; the
stateless target says nothing about data volume effects. The maximum response time at 75 and 100
users (1.3 s) is higher than p99.9 suggests; I did not investigate it, though a pile-up as the
last users spawn is a plausible cause.
