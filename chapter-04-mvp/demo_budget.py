"""Process-wide admission for the small invited demo."""
from threading import Lock
from config import MAX_DEMO_CALLS
from roast import RoastError

class DemoBudget:
    def __init__(self):
        self.calls = 0
        self.lock = Lock()

    def reserve(self):
        with self.lock:
            if self.calls >= MAX_DEMO_CALLS:
                raise RoastError("This demo has reached its call limit. Ask the operator to review usage.")
            self.calls += 1
