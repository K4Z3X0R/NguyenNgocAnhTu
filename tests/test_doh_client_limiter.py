"""Bounded DoH client admission, adapted from the reviewed CfDoH token bucket."""
import unittest

from doh_client_limiter import DoHClientLimiter


class DoHClientLimiterTests(unittest.TestCase):
    def test_concurrency_cap_releases_and_reuses_slot(self):
        clock = [0.0]
        limiter = DoHClientLimiter(max_connections=2, max_qps=0, max_clients=4,
                                   now=lambda: clock[0])
        self.assertTrue(limiter.acquire('client-a'))
        self.assertTrue(limiter.acquire('client-a'))
        self.assertFalse(limiter.acquire('client-a'))
        limiter.release('client-a')
        self.assertTrue(limiter.acquire('client-a'))

    def test_token_bucket_refills_without_unbounded_state(self):
        clock = [0.0]
        limiter = DoHClientLimiter(max_connections=0, max_qps=2, max_clients=2,
                                   idle_seconds=10, now=lambda: clock[0])
        self.assertTrue(limiter.acquire('client-a'))
        self.assertTrue(limiter.acquire('client-a'))
        self.assertFalse(limiter.acquire('client-a'))
        clock[0] = 0.5
        self.assertTrue(limiter.acquire('client-a'))
        self.assertEqual(limiter.size(), 1)

    def test_idle_clients_are_swept_and_busy_state_stays_bounded(self):
        clock = [0.0]
        limiter = DoHClientLimiter(max_connections=1, max_qps=0, max_clients=2,
                                   idle_seconds=5, now=lambda: clock[0])
        self.assertTrue(limiter.acquire('client-a'))
        limiter.release('client-a')
        clock[0] = 6.0
        self.assertTrue(limiter.acquire('client-b'))
        limiter.release('client-b')
        self.assertTrue(limiter.acquire('client-c'))
        self.assertLessEqual(limiter.size(), 2)


if __name__ == '__main__':
    unittest.main()

