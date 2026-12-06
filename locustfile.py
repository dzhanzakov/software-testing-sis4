"""
locustfile.py - one virtual user hitting the SIS 4 target.

Workload model (SIS 4, requirement 2):
  - 70% GET /items, 30% GET /items/42 (task weights 7 and 3).
  - Think time uniform 0.5-1.5 s (mean 1.0 s).
  - Source of the mix and the think time: ASSUMED. I have no analytics; the 7:3
    list-to-detail ratio and the think time are the handout's defaults.

Run it (interactive):
    locust -f locustfile.py --host http://127.0.0.1:8000
Then open http://localhost:8089
Run it (repeatable, all load levels): python run_all.py
"""
from locust import HttpUser, between, task


class PracticeUser(HttpUser):
    # Think time: a real user pauses between actions. Without this, one
    # virtual user generates the load of about twenty real ones.
    wait_time = between(0.5, 1.5)

    @task(7)
    def list_items(self):
        # name= groups requests in the report. Without it, parameterised
        # URLs produce thousands of separate rows.
        self.client.get("/items", name="GET /items")

    @task(3)
    def view_item(self):
        self.client.get("/items/42", name="GET /items/[id]")
