import unittest

from workload import eager, streaming


class Equivalence(unittest.TestCase):
    def test_invalid(self):
        for implementation in (eager, streaming):
            with self.assertRaises(TypeError):
                implementation(1.5)

    def test_range(self):
        for n in [-1, 0, 1, 2, 13, 12345, 2_000_000]:
            expected = n * (n - 1) * (2 * n - 1) // 6 if n > 0 else 0
            self.assertEqual(eager(n), expected)
            self.assertEqual(streaming(n), expected)


if __name__ == "__main__":
    unittest.main()
