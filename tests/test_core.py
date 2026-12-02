import unittest
import numpy as np

from src.data import FILE, BINS_FILE, load_bins, load, verify
from src.metrics import angles, metrics, signed_error, targets
from src.preprocessing import bin_partitions, neuron_order, partitions, standardise


class CircularTests(unittest.TestCase):
    def test_full_rotation(self):
        np.testing.assert_allclose(signed_error([359, 1, 200], [1, 359, 20], 360),
                                   [-2, 2, -180])
        label = [0, 1, 179, 180, 359]
        np.testing.assert_allclose(angles(targets(label, 360), period=360), label)

    def test_boundary_and_period(self):
        np.testing.assert_allclose(signed_error([1, 179, 200, 90], [179, 1, 20, 0]),
                                   [2, -2, 0, -90])
        v = targets([0, 45, 179, 200])
        np.testing.assert_allclose(angles(v), [0, 45, 179, 20])
        self.assertEqual(angles([0, 0]), 0)
        with self.assertRaises(ValueError):
            signed_error([[1]], [1])

    def test_summary(self):
        m = metrics([0, 6, 178], [0, 0, 0])
        self.assertAlmostEqual(m["mae_deg"], 8/3)
        self.assertAlmostEqual(m["rmse_deg"], np.sqrt(40/3))
        self.assertEqual(m["median_deg"], 2)
        self.assertEqual(m["within_5"], 2/3)
        self.assertEqual(m["within_15"], 1)


class DesignTests(unittest.TestCase):
    def test_angle_bin_split(self):
        splits = bin_partitions(2201)
        self.assertEqual(tuple(map(len, splits)), (216, 72, 72))
        np.testing.assert_array_equal(np.sort(np.concatenate(splits)), np.arange(360))
        for group, count in zip(splits, (6, 2, 2)):
            np.testing.assert_array_equal(np.sort((group + 180) % 360), group)
            np.testing.assert_array_equal(np.bincount(group // 10), np.full(36, count))

    @unittest.skipUnless(BINS_FILE.exists(), "download the averaged Neuromatch file")
    def test_angle_bin_archive(self):
        x, y = load_bins()
        np.testing.assert_array_equal(y, np.arange(360))
        self.assertEqual(x.shape, (360, 23589))

    def test_partitions_and_subsets(self):
        a, b, d = partitions(100, dict(train_end=.7, validation_end=.85, gap=5))
        self.assertEqual((a[-1], b[0], b[-1], d[0], d[-1]), (69, 75, 84, 90, 99))
        order = neuron_order(47, 13)
        np.testing.assert_array_equal(order[:10], neuron_order(47, 13)[:10])
        self.assertEqual(len(set(order)), 47)

    def test_training_only_scaling(self):
        a, (b,) = standardise(np.array([[0., 8], [2., 8], [1000., 9]]),
                              [0, 1], [[2]])
        np.testing.assert_allclose(a, [[-1, 0], [1, 0]])
        np.testing.assert_allclose(b, [[999, 1]])

    def test_corrupt_file(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder:
            p = Path(folder) / "example"
            p.write_bytes(b"invalid archive")
            with self.assertRaises(ValueError):
                verify(p)

    @unittest.skipUnless(FILE.exists(), "download the official recording for integration test")
    def test_recording(self):
        x, y = load()
        self.assertEqual(x.shape, (4442, 11311))
        self.assertTrue(np.all((y >= 0) & (y < 180)))
        self.assertEqual(len(y), len(x))
