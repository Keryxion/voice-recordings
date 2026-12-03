import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "recorder"))
import server


def pcm(seconds):
    return (np.random.default_rng(1).standard_normal(int(seconds * server.RATE)) * 3000).astype("<i2")


class RecorderTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.directory = Path(self.tmp.name) / "recordings" / "session"
        server.open_session(self.directory, "desk microphone")

    def test_a_two_minute_take_is_saved_losslessly(self):
        audio = pcm(120)
        session = server.save_clip(self.directory, 0, audio.tobytes())
        clip = session["clips"][0]
        self.assertEqual(clip["seconds"], 120)
        decoded, rate = sf.read(self.directory / clip["file"], dtype="int16")
        self.assertEqual(rate, 16000)
        self.assertTrue(np.array_equal(decoded, audio))
        self.assertEqual(json.loads((self.directory / "manifest.json").read_text()), session)

    def test_a_take_longer_than_its_limit_is_refused(self):
        limit = server.TAKES[2]["max_seconds"]
        with self.assertRaises(ValueError):
            server.save_clip(self.directory, 2, pcm(limit + 5).tobytes())

    def test_a_take_from_a_dead_microphone_is_refused(self):
        with self.assertRaises(ValueError):
            server.save_clip(self.directory, 0, np.zeros(server.RATE * 5, dtype="<i2").tobytes())
        self.assertEqual(json.loads((self.directory / "manifest.json").read_text())["clips"], [])

    def test_saving_again_keeps_the_first_take(self):
        first = server.save_clip(self.directory, 0, pcm(2).tobytes())
        again = server.save_clip(self.directory, 0, pcm(3).tobytes())
        self.assertEqual(again, first)

    def test_redo_keeps_the_original_aside(self):
        server.save_clip(self.directory, 0, pcm(2).tobytes())
        archive = Path(self.tmp.name) / "retakes"
        session = server.retake_clip(self.directory, 0, archive)
        self.assertEqual(session["clips"], [])
        self.assertEqual(len(list((archive / "session").glob("*.flac"))), 1)
        self.assertEqual(len(server.save_clip(self.directory, 0, pcm(3).tobytes())["clips"]), 1)


class EnrolmentTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.directory = Path(self.tmp.name) / "session"
        self.takes = server.ROOT / "takes/hey-arya-enrolment.json"

    def test_the_enrolment_list_is_short_labelled_takes(self):
        meta, takes = server.load_takes(self.takes)
        self.assertEqual(meta["purpose"], "training-enrolment")
        self.assertTrue(all(t["max_seconds"] <= 5 and t["instruction"] for t in takes))
        self.assertTrue(any(t["positive"] for t in takes) and any(not t["positive"] for t in takes))
        self.assertTrue(all("Hey Arya" in t["positive_for"] for t in takes if t["text"] == "Hey Arya."))

    def test_clips_carry_their_take_labels(self):
        server.open_session(self.directory, "desk", self.takes)
        session = server.save_clip(self.directory, 0, pcm(2).tobytes())
        self.assertEqual(session["purpose"], "training-enrolment")
        self.assertEqual(session["takes"], "takes/hey-arya-enrolment.json")
        self.assertEqual(session["clips"][0]["positive_for"], ["Hey Arya", "Arya"])

    def test_a_take_list_cannot_change_mid_session(self):
        server.open_session(self.directory, "desk", self.takes)
        with self.assertRaisesRegex(ValueError, "pass that --takes"):
            server.open_session(self.directory)


if __name__ == "__main__":
    unittest.main()
