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


class CutoutFake(Fake):
    from base64 import b64decode
    rgba = b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAAC0lEQVR4nGNgAAIAAAUAAXpeqz8AAAAASUVORK5CYII=")

    def __init__(self):
        super().__init__()
        self.history = []
        self.files = {}
        self.data = self.rgba

    def call(self, endpoint, body=None, *, image=False):
        self.history.append(endpoint)
        if endpoint.startswith("/results/"):
            assert image and endpoint.endswith("/transparent") and body == {}
            if endpoint in self.files:
                raise ClientError("not available", status=self.files[endpoint])
            return self.data
        return super().call(endpoint, body)

    def download(self, job, path):
        self.downloads.append(job)
        path.write_bytes(self.rgba)
        return path


class TransparentTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / "tmp"
        self.client = CutoutFake()
        self.items = batch.parse(ROOT / "game-items.csv")
        self.first = self.out / "transparent" / "tide-potion.png"
        self.url = "/results/" + ("0" * 31) + "1/transparent"
        output = contextlib.redirect_stdout(io.StringIO())
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

    def generate(self, cap=1, source="free", transparent=True):
        return batch.execute(self.items, self.out, self.client, cap=cap, source=source, transparent=transparent)

    def saved(self):
        batch.export_saved(self.items, self.out, self.client)

    def test_submit_and_resume_export_only(self):
        self.generate()
        self.assertEqual(self.client.history, ["/usage", "/jobs", self.url])
        self.assertEqual(self.first.read_bytes(), self.client.rgba)
        self.first.unlink()
        self.client.history.clear()
        self.saved()
        self.saved()
        self.assertEqual(self.client.history, [self.url])
        self.assertEqual(len(self.client.post), 1)
        self.assertEqual(len(self.client.downloads), 1)
        self.assertEqual(self.client.usage["remaining"], 9)

    def test_busy_preserves_original(self):
        self.client.files[self.url] = 429
        with self.assertRaisesRegex(ClientError, "busy"):
            self.generate(cap=3)
        self.assertFalse(self.first.exists())
        self.assertEqual((self.out / "tide-potion.png").read_bytes(), self.client.rgba)
        self.client.files.clear()
        self.saved()
        self.assertTrue(self.first.exists())
        self.assertEqual(len(self.client.post), 1)

    def test_missing_alpha_and_new_job_cap(self):
        self.generate(transparent=False)
        self.assertFalse(self.first.exists())
        self.generate()
        self.assertTrue(self.first.exists())
        self.assertTrue((self.out / "transparent" / "brass-compass.png").is_file())
        self.assertEqual(len(self.client.post), 2)
        self.generate()
        self.generate()
        self.assertEqual(len(self.client.post), 3)
        self.assertEqual(sum(x.endswith("/transparent") for x in self.client.history), 3)

    def test_offline_and_no_files(self):
        batch.execute(self.items, self.out, None, transparent=True)
        batch.export_saved(self.items, self.out, None)
        self.saved()
        self.assertFalse(self.out.exists())
        self.assertEqual(self.client.history, [])

    def test_edit_and_reject_different_alpha(self):
        self.generate()
        self.first.write_bytes(b"modified")
        with self.assertRaisesRegex(ClientError, "differs"):
            self.generate(cap=3)
        self.assertEqual(self.first.read_bytes(), b"modified")
        self.assertEqual(len(self.client.post), 1)

    def test_preflight_rejects_conflicting_output(self):
        self.first.parent.mkdir(parents=True)
        self.first.write_bytes(b"another project")
        with self.assertRaisesRegex(ClientError, "differs"):
            self.generate()
        self.assertEqual(self.client.history, [])

    def test_expired_export_does_not_block_other_saved_files(self):
        self.generate(cap=2, transparent=False)
        self.client.files[self.url] = 410
        self.client.history.clear()
        with self.assertRaisesRegex(ClientError, "Skipped 1"):
            self.saved()
        self.assertFalse(self.first.exists())
        self.assertTrue((self.out / "transparent" / "brass-compass.png").is_file())
        self.assertEqual(len(self.client.history), 2)
        self.assertNotIn("/jobs", self.client.history)

    def test_saved_hd_files_do_not_spend(self):
        self.generate(cap=1, source="pack", transparent=False)
        self.client.history.clear()
        self.saved()
        self.assertTrue(self.first.exists())
        self.assertEqual(self.client.history, [self.url])
        self.assertEqual(len(self.client.post), 1)

    def test_corrupt_or_non_rgba_response(self):
        self.generate(transparent=False)
        valid = self.client.rgba
        for broken in (b"", valid[:50], valid + b"\n", valid[:25] + b"\x02" + valid[26:],
                       valid[:18] + b"\x01" + valid[19:], valid[:52] + b"x" + valid[53:]):
            self.client.data = broken
            with self.assertRaises(ClientError):
                self.saved()
            self.assertFalse(self.first.exists())
        self.assertEqual(len(self.client.post), 1)

    def test_export_only_respects_saved_inputs(self):
        self.generate(transparent=False)
        self.items["tide-potion"]["prompt"] += " edited"
        self.client.history.clear()
        with self.assertRaisesRegex(ClientError, "changed"):
            self.saved()
        self.assertFalse(self.client.history)


if __name__ == "__main__":
    unittest.main()
