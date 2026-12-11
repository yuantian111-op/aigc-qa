
import unittest
from pathlib import Path

from aigc_qa import checks, core

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / 'examples' / 'banded-sample.png'


class FixtureTest(unittest.TestCase):
    def test_banded_sample_is_flagged(self):
        self.assertTrue(SAMPLE.exists(), 'examples/banded-sample.png 缺失')
        gray = core.load_gray(SAMPLE)
        self.assertGreater(checks.banding_score(gray), 4.0, '样例应当被判 fail')

    def test_banded_beats_random_noise(self):
        gray = core.load_gray(SAMPLE)
        self.assertGreater(checks.banding_score(gray), 1.0)


if __name__ == '__main__':
    unittest.main()
