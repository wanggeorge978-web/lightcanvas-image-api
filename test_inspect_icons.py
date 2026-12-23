"""Offline checks for inspect_icons.py. Pillow is optional for the rest of the repo."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import inspect_icons as icons

try:
    from PIL import Image
except ImportError:
    Image = None


class Sizes(unittest.TestCase):
    def test_half_pixel_rounds_up(self):
        self.assertEqual(icons.fit(4, 1, 10), (10, 3))
        self.assertEqual(icons.fit(1, 400, 32), (1, 32))

    def test_sample_aspect_ratios(self):
        for w, h, a, b in [(298, 254, 42, 36), (244, 449, 23, 42),
                            (348, 357, 41, 42), (200, 424, 20, 42)]:
            with self.subTest(w=w, h=h):
                self.assertEqual(icons.fit(w, h, 42), (a, b))

    def test_reject_empty_slot_and_invalid_settings(self):
        for args in [(0, 0, [1]), (48, -1, [1]), (48, 24, [1]),
                     (48, 3, []), (48, 3, [0]), (48, 3, [1, 256])]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                icons.validate(*args)


@unittest.skipIf(Image is None, "install Pillow for PNG tests")
class Files(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.p = Path(folder.name) / "demo.png"

    def rows(self, levels):
        result = icons.measure(self.p, 48, 3, levels)
        return result["measurements"]

    def test_threshold_is_inclusive_and_source_unchanged(self):
        im = Image.new("RGBA", (48, 48))
        im.paste((10, 20, 30, 255), (15, 19, 31, 33))
        im.putpixel((47, 47), (15, 15, 15, 4))
        im.save(self.p)
        before = self.p.read_bytes()
        first, second = self.rows([4, 5, 4])
        self.assertEqual(first["bounds"], [15, 19, 33, 29])
        self.assertEqual(second["bounds"], [15, 19, 16, 14])
        self.assertEqual(second["original"], [16, 14])
        self.assertEqual(second["fitted"], [42, 37])
        self.assertEqual(before, self.p.read_bytes())

    def test_palette_transparency_and_empty(self):
        im = Image.new("P", (17, 10), color=0)
        im.putpalette([0, 0, 0, 1, 1, 1])
        im.putpixel((2, 3), 1)
        im.save(self.p, transparency=bytes([0, 99]))
        first, second = self.rows([99, 100])
        self.assertEqual(first["bounds"], [2, 3, 1, 1])
        self.assertIsNone(second["bounds"])
        self.assertIsNone(second["fitted"])

    def test_opaque_png_and_centered_size(self):
        Image.new("RGB", (40, 10)).save(self.p)
        row, = self.rows([255])
        self.assertEqual(row["bounds"], [0, 0, 40, 10])
        self.assertEqual(row["original"], [48, 12])
        self.assertEqual(row["fitted"], [42, 11])

    def test_fully_transparent(self):
        Image.new("RGBA", (10, 10)).save(self.p)
        self.assertIsNone(self.rows([1])[0]["original"])

    def test_skip_bad_file_keep_processing(self):
        bad = self.p.with_name("not-an-image.png")
        bad.write_bytes(b"bad file")
        Image.new("LA", (14, 20), color=(100, 125)).save(self.p)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = icons.main(["--json", "--alpha", "125", "--", str(bad), str(self.p)])
        self.assertEqual(code, 1)
        self.assertIn("not-an-image.png", err.getvalue())
        data = json.loads(out.getvalue())
        self.assertEqual(data["file"], self.p.name)
        self.assertEqual(data["measurements"][0]["fitted"], [29, 42])

    def test_animation_and_oversized_side_rejected(self):
        first = Image.new("RGBA", (8, 8), color="red")
        second = Image.new("RGBA", (8, 8), color="blue")
        first.save(self.p, save_all=True, append_images=[second], duration=100)
        with self.assertRaisesRegex(ValueError, "static PNG"):
            self.rows([1])
        Image.new("L", (8193, 1)).save(self.p)
        with self.assertRaisesRegex(ValueError, "8192"):
            self.rows([1])


if __name__ == "__main__":
    unittest.main()
