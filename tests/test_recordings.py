"""Every committed take matches its manifest: lossless mono 16 kHz PCM16 FLAC with the listed SHA-256."""
import hashlib
import json
import unittest
from pathlib import Path

import soundfile as sf

RECORDINGS = Path(__file__).resolve().parents[1] / "recordings"


class RecordingsTest(unittest.TestCase):
    def test_every_take_matches_its_manifest(self):
        sessions = sorted(RECORDINGS.glob("*/manifest.json"))
        self.assertTrue(sessions)
        for manifest in sessions:
            listed = set()
            for clip in json.loads(manifest.read_text())["clips"]:
                with self.subTest(session=manifest.parent.name, file=clip["file"]):
                    path = manifest.parent / clip["file"]
                    listed.add(path.name)
                    self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), clip["sha256"])
                    info = sf.info(path)
                    self.assertEqual((info.format, info.subtype, info.samplerate, info.channels),
                                     ("FLAC", "PCM_16", 16000, 1))
            with self.subTest(session=manifest.parent.name):
                self.assertEqual({p.name for p in manifest.parent.glob("*.flac")}, listed)


if __name__ == "__main__":
    unittest.main()
