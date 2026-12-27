"""CPU invariants for Horizon Atmosphere. Run with python test_build.py."""
import unittest
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from build import build, transform


class Regression(unittest.TestCase):
    def test_ceiling(self):
        for start, step in product((0, 383, 384, 385, 450), (-5, -1, 0, 1, 5)):
            original, fast = [], []
            for i in range(1, 100):
                y = start + step * i
                if y <= 384:
                    original.append(i)
            for i in range(1, 100):
                y = start + step * i
                if y > 384:
                    if step >= 0:
                        break
                    continue
                fast.append(i)
            self.assertEqual(original, fast)

    def test_noise_bounds(self):
        for i, j in product(range(97), range(129)):
            partial, falloff = i / 128, j / 128
            if (partial + 0.1875) * falloff < 0.3749:
                self.assertLess((partial + 0.1875) * 12 * falloff, 4.5)
            if partial * falloff > 0.45844:
                self.assertGreater(partial * 12 * falloff, 5.5)

    def test_reject_unknown_fog(self):
        with self.assertRaises(ValueError):
            transform(b"unrecognized")

    def test_java_rejects_repacked_input(self):
        with TemporaryDirectory() as folder:
            src = Path(folder) / "repacked.zip"
            dst = Path(folder) / "output.zip"
            with ZipFile(src, "w") as pack:
                pack.writestr("license.txt", b"")
            with self.assertRaisesRegex(ValueError, "official Derivative"):
                build(src, dst, "java")
            self.assertFalse(dst.exists())

    def test_reject_unknown_target(self):
        with self.assertRaisesRegex(ValueError, "Unknown target"):
            build(Path("source.zip"), Path("output.zip"), "unknown")

    def test_reject_incomplete_pack(self):
        with TemporaryDirectory() as folder:
            src = Path(folder) / "input.zip"
            dst = Path(folder) / "output.zip"
            with ZipFile(src, "w") as pack:
                pack.writestr("unexpected", b"")
            with self.assertRaises(ValueError):
                build(src, dst)
            self.assertFalse(dst.exists())


if __name__ == "__main__":
    unittest.main()
