import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import update


class ApiTest(unittest.TestCase):
    def test_only_release_metadata_uses_the_workflow_token(self):
        with patch.dict("os.environ", {"GH_TOKEN": "fixture"}), patch.object(update, "urlopen") as open_url:
            update.fetch(f"https://api.github.com/repos/{update.REPO}/releases/latest")
            self.assertEqual(open_url.call_args.args[0].get_header("Authorization"), "Bearer fixture")
            update.fetch("https://github.com/example/download")
            self.assertFalse(open_url.call_args.args[0].has_header("Authorization"))


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "formula.rb"
        self.path.write_text(
            f'  url "https://github.com/{update.REPO}/releases/download/v1.0.0/{update.BINARY}", using: :nounzip\n'
            '  version "1.0.0"\n'
            f'  sha256 "{"0" * 64}"\n'
        )
        self.old = self.path.read_text()
        self.digest = hashlib.sha256(b"binary").hexdigest()
        self.release = {
            "tag_name": "v1.1.0",
            "assets": [
                {"name": update.BINARY, "digest": "sha256:" + self.digest},
                {"name": update.BINARY + ".sha256"},
            ],
        }
        self.enterContext(patch.object(update, "FORMULA", self.path))
        self.enterContext(patch.object(update, "fetch", self.fetch))

    def fetch(self, url):
        if url.endswith("/latest"):
            return json.dumps(self.release).encode()
        if url.endswith(".sha256"):
            return self.digest.encode()
        return b"binary"

    def test_published_release_updates_once(self):
        update.update("v1.1.0")
        result = self.path.read_text()
        self.assertIn("/download/v1.1.0/", result)
        self.assertIn('version "1.1.0"', result)
        self.assertIn(self.digest, result)
        update.update("v1.1.0")
        self.assertEqual(self.path.read_text(), result)

    def test_missing_asset_fails_the_release_job(self):
        self.release["assets"].pop()
        with self.assertRaisesRegex(ValueError, "Missing"):
            update.update()
        self.assertEqual(self.path.read_text(), self.old)

    def test_stale_latest_cannot_publish_the_wrong_version(self):
        with self.assertRaisesRegex(ValueError, "Expected"):
            update.update("v1.2.0")
        self.assertEqual(self.path.read_text(), self.old)

    def test_checksum_mismatch_preserves_formula(self):
        self.release["assets"][0]["digest"] = "sha256:" + "1" * 64
        with self.assertRaisesRegex(ValueError, "checksum"):
            update.update()
        self.assertEqual(self.path.read_text(), self.old)

    def test_repeat_checks_download_and_sidecar(self):
        update.update()
        published = self.path.read_bytes()
        for suffix in (update.BINARY, ".sha256"):
            with self.subTest(suffix=suffix), patch.object(
                update, "fetch", lambda url: b"bad" if url.endswith(suffix) else self.fetch(url)
            ):
                with self.assertRaisesRegex(ValueError, "checksum"):
                    update.update()
                self.assertEqual(self.path.read_bytes(), published)

    def test_repeat_rejects_stale_url_and_duplicate_fields(self):
        update.update()
        published = self.path.read_text()
        for invalid in (published.replace("/v1.1.0/", "/v1.0.0/"),
                        published + '  version "1.1.0"\n',
                        published + '  sha256 "' + self.digest + '"\n'):
            self.path.write_text(invalid)
            with self.assertRaises(ValueError):
                update.update()
            self.assertEqual(self.path.read_text(), invalid)

    def test_older_release_cannot_downgrade(self):
        self.release["tag_name"] = "v0.9.9"
        with self.assertRaisesRegex(ValueError, "downgrade"):
            update.update()
        self.assertEqual(self.path.read_text(), self.old)

    def test_same_version_cannot_replace_bytes(self):
        self.release["tag_name"] = "v1.0.0"
        with self.assertRaisesRegex(ValueError, "without a new version"):
            update.update()
        self.assertEqual(self.path.read_text(), self.old)

    def test_release_change_during_download_preserves_formula(self):
        def changed(url):
            data = self.fetch(url)
            if url.endswith(update.BINARY):
                self.release["tag_name"] = "v1.2.0"
            return data

        with patch.object(update, "fetch", changed), self.assertRaisesRegex(ValueError, "changed"):
            update.update("v1.1.0")
        self.assertEqual(self.path.read_text(), self.old)
