"""Offline contract tests. No credentials, network calls or real charges."""
import contextlib
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest

import batch
from lightcanvas import ClientError, PNG

ROOT = Path(__file__).resolve().parent
DATA = PNG + b"local fixture" + b"IEND\xaeB\x60\x82"


class Fake:
    def __init__(self):
        self.post = []
        self.downloads = []
        self.usage = dict(eligible=True, remaining=10, hd_source="pack", hd_unit_mills=4)
        self.submit_error = None
        self.download_error = None

    def call(self, endpoint, body=None):
        if endpoint == "/usage":
            return self.usage
        assert endpoint == "/jobs"
        self.post.append(body)
        if self.submit_error:
            raise self.submit_error
        self.usage["remaining"] -= 1
        return {"id": f"{len(self.post):032x}"}

    def download(self, job, path):
        self.downloads.append(job)
        if self.download_error:
            raise self.download_error
        path.write_bytes(DATA)
        return path


class BatchTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.out = Path(d.name) / "test"
        self.client = Fake()
        self.rows = batch.parse(ROOT / "game-items.csv")
        self.log = io.StringIO()
        output = contextlib.redirect_stdout(self.log)
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

    def run_list(self, **kw):
        batch.execute(self.rows, self.out, self.client, **kw)

    def test_three_workflows(self):
        for file, shape in (("game-items", "1:1"), ("product-sets", "4:3"), ("episode-covers", "16:9")):
            items = batch.parse(ROOT / (file + ".csv"))
            self.assertEqual(3, len(items))
            self.assertTrue(all(row["aspect"] == shape for row in items.values()))

    def test_preview_writes_nothing(self):
        batch.execute(self.rows, self.out, None)
        self.assertFalse(self.out.exists())

    def test_completed_and_lost_file(self):
        self.run_list(cap=1)
        self.assertEqual(1, len(self.client.post))
        self.run_list()
        self.run_list()
        self.assertEqual(3, len(self.client.post))
        self.assertTrue(all(row["quality"] == "standard" for row in self.client.post))
        for name in self.rows:
            self.assertEqual(DATA, (self.out / (name + ".png")).read_bytes())
            receipt = json.loads((self.out / (name + ".json")).read_text())
            self.assertEqual({"signature", "job", "sha256"}, set(receipt))
        (self.out / "brass-compass.png").unlink()
        self.run_list()
        self.assertEqual(3, len(self.client.post))
        self.assertEqual(4, len(self.client.downloads))

    def test_consume_only_remaining_free(self):
        self.client.usage["remaining"] = 1
        with self.assertRaisesRegex(ClientError, "daily limit"):
            self.run_list()
        self.assertEqual(1, len(self.client.post))
        self.assertEqual("standard", self.client.post[0]["quality"])
        self.client.usage["remaining"] = 10
        self.run_list()
        self.assertEqual(3, len(self.client.post))

    def test_ineligible_stops(self):
        self.client.usage["eligible"] = False
        with self.assertRaises(ClientError):
            self.run_list()
        self.assertFalse(self.client.post)

    def test_download_interrupted(self):
        self.client.download_error = ClientError("timeout")
        with self.assertRaises(ClientError):
            self.run_list()
        self.client.download_error = None
        self.run_list()
        self.assertEqual(3, len(self.client.post))
        self.assertEqual(self.client.downloads[0], self.client.downloads[1])

    def test_uncertain_submission_stays_locked(self):
        self.client.submit_error = ClientError("connection lost")
        with self.assertRaises(ClientError):
            self.run_list()
        self.client.submit_error = None
        with self.assertRaisesRegex(ClientError, "interrupted submission"):
            self.run_list()
        self.assertEqual(1, len(self.client.post))

    def test_rejected_can_be_resubmitted(self):
        self.client.submit_error = ClientError("busy", status=429)
        with self.assertRaises(ClientError):
            self.run_list()
        self.client.submit_error = None
        self.run_list(cap=1)
        self.assertEqual(1, len(self.client.downloads))

    def test_invalid_csv(self):
        path = self.out.parent / "invalid.csv"
        for name in ("../../x", "nul", "COM1", "A", "x.png", "=1", "x/y", "tide-potion"):
            with path.open("w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(batch.FIELDS)
                writer.writerow(("tide-potion", "a", "1:1", "auto"))
                writer.writerow((name, "b", "1:1", "photo"))
            with self.assertRaises(ClientError):
                batch.parse(path)

    def test_changed_input_or_corrupted_file(self):
        self.run_list(cap=1)
        file = self.out / "tide-potion.png"
        file.write_bytes(b"partial")
        with self.assertRaisesRegex(ClientError, "differs"):
            self.run_list()
        file.write_bytes(DATA)
        self.rows["tide-potion"]["prompt"] = "different"
        with self.assertRaisesRegex(ClientError, "changed"):
            self.run_list()
        self.assertEqual(1, len(self.client.post))

    def test_hd_needs_cap_and_no_fallback(self):
        for opts in (dict(source="pack"), dict(source="wallet", cap=2), dict(source="pack", cap=0)):
            with self.assertRaises(ClientError):
                self.run_list(**opts)
        self.assertFalse(self.client.post)
        self.run_list(source="pack", cap=1)
        self.assertEqual(1, len(self.client.post))
        self.assertEqual("pack", self.client.post[0]["expected_source"])
        self.assertEqual("hd", self.client.post[0]["quality"])
        self.client.usage["hd_source"] = "wallet"
        with self.assertRaises(ClientError):
            self.run_list(source="pack", cap=2)
        self.assertEqual(1, len(self.client.post))

    def test_wallet_price_check(self):
        self.client.usage.update(hd_source="wallet", hd_unit_mills=5)
        with self.assertRaisesRegex(ClientError, "price changed"):
            self.run_list(source="wallet", cap=1)
        self.assertFalse(self.client.post)
        self.client.usage["hd_unit_mills"] = 4
        self.run_list(source="wallet", cap=2)
        self.assertEqual(["wallet", "wallet"], [item["expected_source"] for item in self.client.post])
        self.assertIn("0.008", self.log.getvalue())


if __name__ == "__main__":
    unittest.main()
