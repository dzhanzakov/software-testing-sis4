"""
run_all.py - start the target, run Locust headless at several load levels,
write CSVs and a conditions file into results/, then stop the target.

    python run_all.py

Only ever runs against 127.0.0.1 (your own machine).
"""
import json
import math
import platform
import socket
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

LEVELS = [25, 40, 50, 75, 100]   # concurrent users per run
SPAWN_RATE = 10                  # users started per second
MEASURE_SECONDS = 60             # measured window after ramp-up (--reset-stats)
PAUSE_BETWEEN = 5                # seconds, lets the server drain between runs
PORT = 8000
HOST = f"http://127.0.0.1:{PORT}"

ROOT = Path(__file__).parent
RESULTS = ROOT / "results"


def port_in_use() -> bool:
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", PORT)) == 0


def wait_for_target(timeout=10.0):
    end = time.time() + timeout
    while time.time() < end:
        if port_in_use():
            return
        time.sleep(0.2)
    raise RuntimeError("target did not start listening in time")


def main():
    if port_in_use():
        sys.exit(f"Port {PORT} is already in use. Stop any running target.py / "
                 "Locust first, otherwise the results would be measuring the wrong thing.")

    RESULTS.mkdir(exist_ok=True)
    import locust
    conditions = {
        "started": datetime.now().isoformat(timespec="seconds"),
        "machine": platform.processor(),
        "os": platform.platform(),
        "python": sys.version.split()[0],
        "locust": locust.__version__,
        "host": HOST,
        "levels": LEVELS,
        "spawn_rate": SPAWN_RATE,
        "measure_seconds": MEASURE_SECONDS,
        "note": "target and load generator on the same machine",
    }

    target = subprocess.Popen([sys.executable, "target.py"], cwd=ROOT,
                              stdout=subprocess.DEVNULL)
    try:
        wait_for_target()
        for users in LEVELS:
            ramp = math.ceil(users / SPAWN_RATE)
            run_time = ramp + MEASURE_SECONDS
            print(f"--- {users} users: ramp {ramp}s + measure {MEASURE_SECONDS}s", flush=True)
            subprocess.run(
                [sys.executable, "-m", "locust", "-f", "locustfile.py",
                 "--host", HOST, "--headless",
                 "--users", str(users), "--spawn-rate", str(SPAWN_RATE),
                 "--run-time", f"{run_time}s",
                 "--reset-stats",           # stats restart once all users are spawned
                 "--csv", str(RESULTS / f"users_{users:03d}"),
                 "--only-summary"],
                cwd=ROOT, check=True)
            time.sleep(PAUSE_BETWEEN)
    finally:
        target.terminate()
        target.wait(timeout=10)

    conditions["finished"] = datetime.now().isoformat(timespec="seconds")
    (RESULTS / "conditions.json").write_text(json.dumps(conditions, indent=2))
    print("done; now run: python summarize.py")


if __name__ == "__main__":
    main()
