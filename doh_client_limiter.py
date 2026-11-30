"""Bounded per-client admission for the public DoH HTTP boundary."""
import time


class DoHClientLimiter:
    """Token bucket plus concurrent-request cap with bounded client state."""

    def __init__(self, max_connections=16, max_qps=50, max_clients=4096,
                 idle_seconds=120, now=time.monotonic):
        self.max_connections = max(0, int(max_connections))
        self.max_qps = max(0, float(max_qps))
        self.max_clients = max(1, int(max_clients))
        self.idle_seconds = max(1.0, float(idle_seconds))
        self.now = now
        self.state = {}

    def _sweep(self, ts):
        for client, entry in list(self.state.items()):
            if entry["connections"] == 0 and ts - entry["last_seen"] > self.idle_seconds:
                self.state.pop(client, None)

    def _entry(self, client, ts):
        entry = self.state.get(client)
        if entry is None:
            if len(self.state) >= self.max_clients:
                self._sweep(ts)
            if len(self.state) >= self.max_clients:
                return None
            entry = {"connections": 0, "tokens": self.max_qps,
                     "last_refill": ts, "last_seen": ts}
            self.state[client] = entry
        return entry

    def acquire(self, client):
        client = client or "unknown"
        ts = self.now()
        entry = self._entry(client, ts)
        if entry is None:
            return False
        entry["last_seen"] = ts
        if self.max_connections and entry["connections"] >= self.max_connections:
            return False
        if self.max_qps:
            elapsed = max(0.0, ts - entry["last_refill"])
            entry["tokens"] = min(self.max_qps, entry["tokens"] + elapsed * self.max_qps)
            entry["last_refill"] = ts
            if entry["tokens"] < 1.0:
                return False
            entry["tokens"] -= 1.0
        entry["connections"] += 1
        return True

    def release(self, client):
        entry = self.state.get(client or "unknown")
        if entry is not None:
            entry["connections"] = max(0, entry["connections"] - 1)
            entry["last_seen"] = self.now()

    def size(self):
        return len(self.state)

