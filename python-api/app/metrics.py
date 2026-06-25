import time
from collections import Counter
from dataclasses import dataclass, field


@dataclass
class MetricsRegistry:
    started_at: float = field(default_factory=time.time)
    counters: Counter[str] = field(default_factory=Counter)
    timings: Counter[str] = field(default_factory=Counter)

    def increment(self, name: str, value: int = 1) -> None:
        self.counters[name] += value

    def observe_ms(self, name: str, milliseconds: float) -> None:
        self.timings[f"{name}_count"] += 1
        self.timings[f"{name}_sum_ms"] += milliseconds

    def render_prometheus(self) -> str:
        uptime = time.time() - self.started_at
        lines = [
            "# HELP engine_uptime_seconds API process uptime.",
            "# TYPE engine_uptime_seconds gauge",
            f"engine_uptime_seconds {uptime:.3f}",
        ]
        for name, value in sorted(self.counters.items()):
            lines.append(f"engine_{name} {value}")
        for name, value in sorted(self.timings.items()):
            lines.append(f"engine_{name} {float(value):.3f}")
        return "\n".join(lines) + "\n"


metrics = MetricsRegistry()

