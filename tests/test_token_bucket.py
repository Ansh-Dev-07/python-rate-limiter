import unittest
from concurrent.futures import ThreadPoolExecutor

from ratelimiter import TokenBucket


class FakeClock:
    def __init__(self):
        self.current_time = 100.0

    def __call__(self):
        return self.current_time

    def advance(self, seconds):
        self.current_time += seconds


class TestTokenBucket(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.bucket = TokenBucket(
            capacity=5,
            refill_rate=1,
            clock=self.clock,
        )

    def test_first_request_allowed(self):
        self.assertTrue(self.bucket.allow_request())

    def test_fifth_request_allowed(self):
        for _ in range(4):
            self.bucket.allow_request()
        self.assertTrue(self.bucket.allow_request())

    def test_sixth_request_rejected(self):
        for _ in range(5):
            self.bucket.allow_request()
        self.assertFalse(self.bucket.allow_request().allowed)

    def test_request_allowed_after_refill(self):
        for _ in range(5):
            self.bucket.allow_request()
        self.clock.advance(2)
        self.assertTrue(self.bucket.allow_request())

    def test_tokens_never_exceed_capacity(self):
        for _ in range(3):
            self.bucket.allow_request()
        self.clock.advance(5)
        self.bucket._refill_tokens()
        self.assertLessEqual(
            self.bucket.current_tokens,
            self.bucket.capacity,
        )

    def test_fractional_token_refill(self):
        for _ in range(5):
            self.bucket.allow_request()
        self.clock.advance(0.5)
        self.bucket._refill_tokens()
        self.assertAlmostEqual(self.bucket.current_tokens, 0.5)

    def test_invalid_capacity(self):
        with self.assertRaises(ValueError):
            TokenBucket(capacity=0, refill_rate=1)

    def test_invalid_refill_rate(self):
        with self.assertRaises(ValueError):
            TokenBucket(capacity=5, refill_rate=0)

    def test_concurrency(self):
        with ThreadPoolExecutor(max_workers=20) as executor:
            futures = [executor.submit(self.bucket.allow_request) for _ in range(20)]
        successful_results = sum(future.result().allowed for future in futures)
        self.assertEqual(successful_results, 5)


if __name__ == "__main__":
    unittest.main()
