import unittest

from app.metrics import MetricsRegistry


class MetricsRegistryTest(unittest.TestCase):
    def test_renders_prometheus_metrics(self):
        registry = MetricsRegistry()
        registry.increment("records_upserted_total", 3)
        registry.observe_ms("http_request_duration", 12.5)

        rendered = registry.render_prometheus()

        self.assertIn("engine_uptime_seconds", rendered)
        self.assertIn("engine_records_upserted_total 3", rendered)
        self.assertIn("engine_http_request_duration_count 1.000", rendered)
        self.assertIn("engine_http_request_duration_sum_ms 12.500", rendered)


if __name__ == "__main__":
    unittest.main()

