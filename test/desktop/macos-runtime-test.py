"""Offline coverage for the macOS runtime archive cache."""
import hashlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import urllib.error

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "macos"))
import prepare

URL = "https://example.invalid/runtime.tar"
PAYLOAD = b"complete archive"
HASH = hashlib.sha256(PAYLOAD).hexdigest()


def response(data):
    body = io.BytesIO(data)
    body.headers = {"Content-Length": str(len(PAYLOAD))}
    return body


class DownloadTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.cache = Path(directory.name)
        self.target = self.cache / "runtime.tar"

    @patch("prepare.time.sleep")
    @patch("prepare.urllib.request.urlopen")
    def test_transient_failure_and_truncation(self, get, sleep):
        get.side_effect = [TimeoutError(), response(PAYLOAD[:3]), response(PAYLOAD)]
        prepare.fetch(URL, HASH, self.target)
        self.assertEqual(self.target.read_bytes(), PAYLOAD)
        self.assertEqual(list(self.cache.iterdir()), [self.target])
        self.assertEqual(sleep.call_count, 2)

    @patch("prepare.time.sleep")
    @patch("prepare.urllib.request.urlopen")
    def test_retries_are_bounded(self, get, sleep):
        get.side_effect = urllib.error.HTTPError(URL, 503, "Busy", {}, None)
        with self.assertRaises(urllib.error.HTTPError):
            prepare.fetch(URL, HASH, self.target)
        self.assertEqual(get.call_count, 3)
        self.assertEqual(sleep.call_count, 2)
        self.assertEqual(list(self.cache.iterdir()), [])

    @patch("prepare.urllib.request.urlopen")
    def test_permanent_error(self, get):
        get.side_effect = urllib.error.HTTPError(URL, 404, "Missing", {}, None)
        with self.assertRaises(urllib.error.HTTPError):
            prepare.fetch(URL, HASH, self.target)
        self.assertEqual(get.call_count, 1)
        self.assertEqual(list(self.cache.iterdir()), [])

    @patch("prepare.urllib.request.urlopen")
    def test_wrong_hash_does_not_replace_cache(self, get):
        self.target.write_bytes(b"previous")
        get.return_value = response(PAYLOAD)
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            prepare.fetch(URL, "0" * 64, self.target)
        self.assertEqual(get.call_count, 1)
        self.assertEqual(self.target.read_bytes(), b"previous")
        self.assertEqual(list(self.cache.iterdir()), [self.target])


if __name__ == "__main__":
    unittest.main()
