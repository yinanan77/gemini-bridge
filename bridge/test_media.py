import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import bridge_media as media
import minis_gemini_bridge as bridge


class TestOriginals(unittest.TestCase):
    def test_multipart_preserves_every_byte(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(media, "PART", 512):
            path = Path(tmp) / "客片.mov"
            original = bytes(range(256)) * 5
            path.write_bytes(original)
            item = media.describe(path)
            packages = list(media.archives(path, item))
            self.assertEqual(len(packages), 3)
            self.assertEqual(b"".join(zipfile.ZipFile(io.BytesIO(data)).read("payload")
                                      for _, data in packages), original)
            self.assertEqual(item["sha256"], hashlib.sha256(original).hexdigest())

    def test_contract_hash_and_remote_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "private-name.mp4").write_bytes(b"original bytes")
            contract = dict(task_id="media-check", attempt=1, goal="Describe media", base_branch="main",
                            allowed_write_paths=["out.json"], acceptance=["Both files inspected"],
                            attachments=["private-name.mp4"])
            path = directory / "task.json"
            path.write_text(json.dumps(contract))
            validated = bridge.load_and_validate_contract(str(path))
            snapshot = json.loads(bridge.build_snapshot_document(validated))
            self.assertNotIn("private-name", json.dumps(snapshot))
            self.assertEqual(snapshot["contract_sha256"], validated["contract_sha256"])
            result = dict(task_id="media-check", attempt=1, contract_sha256=validated["contract_sha256"],
                          status="completed", summary="inspected", tests=["read bytes"], artifacts=["out.json"])
            with self.assertRaises(bridge.ValidationError):
                bridge.validate_result_manifest(json.dumps(result), validated)
            result["attachment_receipts"] = [snapshot["attachments"][0]["sha256"]]
            bridge.validate_result_manifest(json.dumps(result), validated)
