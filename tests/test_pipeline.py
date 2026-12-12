import json
import unittest
import zipfile
from pathlib import Path

from PIL import Image

from scripts.build_wallpaper_package import perspective_coefficients

ROOT = Path(__file__).resolve().parents[1]
SERIES_PATH = ROOT / "workflow" / "series.json"
OUT = ROOT / "deliverables" / "20261212_复古纸艺手记_复刻10张"


class SeriesConfigurationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(SERIES_PATH.read_text(encoding="utf-8"))
        cls.series = cls.data["series"]
        cls.items = cls.data["items"]

    def test_ten_unique_characters_and_titles(self):
        self.assertEqual(len(self.items), 10)
        self.assertEqual(len({item["character"] for item in self.items}), 10)
        self.assertEqual(len({item["title"] for item in self.items}), 10)
        self.assertEqual([item["number"] for item in self.items], [f"{i:02d}" for i in range(1, 11)])

    def test_exact_43_96_sizes(self):
        for key in ("base_size", "hd_size"):
            width, height = self.series[key]
            self.assertEqual(width * 96, height * 43)
        self.assertEqual(tuple(self.series["hd_size"]), tuple(v * 3 for v in self.series["base_size"]))

    def test_public_config_omits_private_drive_id(self):
        self.assertNotIn("reference_drive_file_id", self.series)

    def test_raw_file_names_are_unique(self):
        self.assertEqual(len({item["raw_file"] for item in self.items}), 10)


class PerspectiveTests(unittest.TestCase):
    def test_coefficients_map_destination_corners_to_source(self):
        destination = [(10, 20), (110, 35), (90, 190), (0, 170)]
        source = [(0, 0), (300, 0), (300, 480), (0, 480)]
        a, b, c, d, e, f, g, h = perspective_coefficients(destination, source)
        for (x, y), (expected_u, expected_v) in zip(destination, source):
            denominator = g * x + h * y + 1
            u = (a * x + b * y + c) / denominator
            v = (d * x + e * y + f) / denominator
            self.assertAlmostEqual(u, expected_u, places=6)
            self.assertAlmostEqual(v, expected_v, places=6)


class BuiltDeliveryTests(unittest.TestCase):
    def test_built_images_and_zip_when_present(self):
        if not OUT.exists():
            self.skipTest("Delivery has not been built yet")
        base = sorted((OUT / "01_原尺寸_688x1536").glob("*.png"))
        hd = sorted((OUT / "02_高清_2064x4608").glob("*.jpg"))
        self.assertEqual(len(base), 10)
        self.assertEqual(len(hd), 10)
        for path, expected in [(p, (688, 1536)) for p in base] + [(p, (2064, 4608)) for p in hd]:
            with Image.open(path) as image:
                image.verify()
            with Image.open(path) as image:
                self.assertEqual(image.size, expected)
        archives = list(OUT.glob("*_仅结果.zip"))
        if archives:
            self.assertLess(archives[0].stat().st_size, 100 * 1024 * 1024)
            with zipfile.ZipFile(archives[0]) as archive:
                self.assertIsNone(archive.testzip())
                names = archive.namelist()
                self.assertFalse(any("references/" in name or "scripts/" in name for name in names))


if __name__ == "__main__":
    unittest.main()
