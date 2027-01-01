import tempfile
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scene_timeline import load_scenes, parse_timestamp, validate_scenes


class TimelineTests(unittest.TestCase):
    def test_parse_timestamp(self):
        self.assertEqual(parse_timestamp("02:15"), 135)

    def test_load_scenes(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "timeline.txt"
            path.write_text(
                "00:00 | Opening\n00:06 | Main idea\n",
                encoding="utf-8",
            )
            scenes = load_scenes(path)
            self.assertEqual(len(scenes), 2)
            self.assertEqual(scenes[1].start, 6)

    def test_duration_validation(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "timeline.txt"
            path.write_text(
                "00:00 | Opening\n00:06 | Main idea\n",
                encoding="utf-8",
            )
            scenes = load_scenes(path)
            rows, issues = validate_scenes(scenes, end_time=14)
            self.assertEqual([row[1] for row in rows], [6, 8])
            self.assertEqual(issues, [])

    def test_short_scene_is_reported(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "timeline.txt"
            path.write_text(
                "00:00 | Opening\n00:02 | Main idea\n",
                encoding="utf-8",
            )
            scenes = load_scenes(path)
            _, issues = validate_scenes(scenes, end_time=10)
            self.assertTrue(any("shorter than" in issue for issue in issues))


if __name__ == "__main__":
    unittest.main()
