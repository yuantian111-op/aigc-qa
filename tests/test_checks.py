"""最小单元测试：指标方向要对，不依赖任何外部素材。"""
import unittest

import numpy as np

from aigc_qa import checks


def smooth(h=256, w=512):
    x = np.linspace(0.3, 0.7, w, dtype=np.float32)
    return np.tile(x, (h, 1))


def banded(h=256, w=512):
    # 8 bit 量化产生的 1 LSB 台阶，就是真实色带的形态
    x = np.round(np.linspace(0.3, 0.7, w) * 255) / 255
    return np.tile(x.astype(np.float32), (h, 1))


class BandingTest(unittest.TestCase):
    def test_banded_beats_smooth(self):
        s = checks.banding_score(smooth())
        b = checks.banding_score(banded())
        self.assertIsNotNone(s)
        self.assertIsNotNone(b)
        self.assertGreater(b, s * 2)

    def test_too_narrow_returns_none(self):
        self.assertIsNone(checks.banding_score(np.zeros((8, 8), dtype=np.float32)))


class FlatnessTest(unittest.TestCase):
    def test_blank_frame_is_flat(self):
        self.assertLess(checks.flatness(np.full((64, 64), 0.5, dtype=np.float32)), 0.01)

    def test_textured_frame_is_not_flat(self):
        rng = np.random.default_rng(0)
        self.assertGreater(checks.flatness(rng.random((64, 64)).astype(np.float32)), 0.05)


class SignatureTest(unittest.TestCase):
    def test_same_image_distance_zero(self):
        img = np.random.default_rng(1).random((120, 120, 3)).astype(np.float32)
        d = checks.signature_distance(img, img)
        self.assertLess(d, 1e-6)

    def test_different_image_moves(self):
        a = np.zeros((120, 120, 3), dtype=np.float32)
        b = np.ones((120, 120, 3), dtype=np.float32)
        self.assertGreater(checks.signature_distance(a, b), 0.5)


class TimelineTest(unittest.TestCase):
    def test_freeze_run_found(self):
        diffs = [0.01] * 9 + [0.0001] * 12 + [0.01] * 9
        runs = checks.freeze_runs(diffs, ratio=0.15, min_len=6)
        self.assertTrue(runs)

    def test_seam_peak_found(self):
        diffs = [0.006] * 20
        diffs[10] = 0.4
        peaks, med = checks.seam_peaks(diffs, ratio=2.5, floor=0.02)
        self.assertEqual(len(peaks), 1)
        self.assertEqual(peaks[0][0], 11)


if __name__ == '__main__':
    unittest.main()
