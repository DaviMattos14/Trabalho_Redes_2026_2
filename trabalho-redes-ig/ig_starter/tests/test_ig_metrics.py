import unittest

import numpy as np

from ig_metrics import detect_backoffs


class DetectBackoffsTests(unittest.TestCase):
    def test_detects_ssthresh_change_during_gradual_recovery(self):
        times = np.array([0.0, 0.01, 0.02, 0.03])
        cwnd = np.array([20, 19, 18, 17])
        ssthresh = np.array([100, 100, 10, 10])

        reductions, timeouts = detect_backoffs(times, cwnd, ssthresh)

        np.testing.assert_allclose(reductions, [0.02])
        self.assertEqual(timeouts.size, 0)

    def test_first_defined_ssthresh_is_a_reduction_signal(self):
        times = np.array([0.0, 0.01, 0.02, 0.03])
        cwnd = np.array([10, 10, 9, 9])
        ssthresh = np.array([np.nan, np.nan, 8, 8])

        reductions, _ = detect_backoffs(times, cwnd, ssthresh)

        np.testing.assert_allclose(reductions, [0.02])

    def test_drop_fallback_and_timeout(self):
        times = np.array([0.0, 0.01, 0.02, 0.03])
        cwnd = np.array([10, 8, 2, 2])

        reductions, timeouts = detect_backoffs(times, cwnd, timeout_cwnd=2)

        np.testing.assert_allclose(reductions, [0.02])
        np.testing.assert_allclose(timeouts, [0.02])

    def test_rejects_mismatched_input_lengths(self):
        with self.assertRaises(ValueError):
            detect_backoffs([0.0, 0.01], [10], [10, 10])


if __name__ == "__main__":
    unittest.main()
