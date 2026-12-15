"""Offline examples. No API key, packages, network or GPU required."""
import base64
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from lightcanvas import API, Client, ClientError, NoRedirect, SAMPLE

PIXEL = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")
JOB = "a" * 32


def response(data):
    return io.BytesIO(data if isinstance(data, bytes) else json.dumps(data).encode())


class Examples(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / "test.png"
        self.client = Client("unused-offline-key")
        self.client._open = Mock(side_effect=AssertionError("Unexpected HTTP call"))

    def test_standard_only(self):
        self.client._open.side_effect = [response({"id": JOB})]
        job = self.client.create(SAMPLE, aspect="16:9", style="pixel")
        self.assertEqual(job, JOB)
        req = self.client._open.call_args.args[0]
        self.assertEqual(req.full_url, API + "/jobs")
        self.assertEqual(json.loads(req.data), {
            "mode": "text", "quality": "standard", "aspect": "16:9", "style": "pixel", "prompt": SAMPLE,
        })

    def test_remix(self):
        self.out.write_bytes(PIXEL)
        self.client._open.side_effect = [response({"id": JOB})]
        self.client.create("水彩画", photo=self.out, strength="light", crop=25)
        body = json.loads(self.client._open.call_args.args[0].data)
        self.assertEqual(body["mode"], "remix")
        self.assertEqual(body["quality"], "standard")
        self.assertEqual(base64.b64decode(body["image"]), PIXEL)
        self.assertEqual((body["strength"], body["crop"]), ("light", 25))

    @patch("lightcanvas.time.sleep")
    def test_resume_only_reads(self, sleep):
        self.client._open.side_effect = [
            response({"state": s}) for s in ("queued", "running", "done")
        ] + [response(PIXEL)]
        self.client.download(JOB, self.out)
        self.assertEqual(self.out.read_bytes(), PIXEL)
        self.assertEqual(sleep.call_count, 2)
        self.assertEqual([c.args[0].get_method() for c in self.client._open.call_args_list], ["GET"] * 4)
        self.assertEqual(self.client._open.call_args.args[0].full_url, API + "/results/" + JOB)

    def test_reject_before_http(self):
        for value in (" ", "a" * 601):
            with self.assertRaises(ClientError):
                self.client.create(value)
        with self.assertRaises(ClientError):
            self.client.download("../invalid", self.out)
        self.out.write_bytes(b"keep this file")
        with self.assertRaises(ClientError):
            self.client.download(JOB, self.out)
        with self.assertRaises(ClientError):
            self.client.create("example", photo=self.out)
        self.assertEqual(self.out.read_bytes(), b"keep this file")
        self.client._open.assert_not_called()

    def test_no_partial_files(self):
        self.client._open.side_effect = [response({"state": "done"}), response(PIXEL[:-9])]
        with self.assertRaises(ClientError):
            self.client.download(JOB, self.out)
        self.assertFalse(self.out.exists())

    def test_quota_never_falls_back_to_paid(self):
        self.client._open.side_effect = HTTPError(API, 429, "rate", {}, response({"error": "api_daily_limit"}))
        with self.assertRaisesRegex(ClientError, "00:00 UTC"):
            self.client.create("Example")
        self.client._open.assert_called_once()

    def test_timeout_does_not_retry_a_submission(self):
        self.client._open.side_effect = TimeoutError()
        with self.assertRaisesRegex(ClientError, "Check usage"):
            self.client.create("Example")
        self.client._open.assert_called_once()

    def test_no_redirect(self):
        self.assertIsNone(NoRedirect().redirect_request(None, None, 302, "", {}, "https://example.org"))


if __name__ == "__main__":
    unittest.main()
