from contextlib import redirect_stderr, redirect_stdout
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from clip2text import __main__ as app


class ConversionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.output = self.folder / "vault"

    def convert(self, *files):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return app.main(["-o", str(self.output), *map(str, files)])

    def test_timestamps(self):
        self.assertEqual(app.stamp(65.9), "[01:05]")
        self.assertEqual(app.stamp(3650), "[60:50]")

    def test_ocr_suppresses_consecutive_duplicates(self):
        pages = [["One"], ["One"], [], ["One"]]
        self.assertEqual(app.screen_text([0, 1, 2, 3], pages),
                         "[00:00] One\n[00:03] One")

    def test_literal_markdown(self):
        self.assertEqual(app.literal("~~~\n![[image]]"), "~~~~text\n~~~\n![[image]]\n~~~~")

    def test_preserves_notes(self):
        source = self.folder / "数学.txt"
        source.write_text("积分", encoding="utf-8")
        self.assertEqual(self.convert(source), 0)
        note = self.output / "数学.md"
        note.write_text("personal edit", encoding="utf-8")
        self.assertEqual(self.convert(source), 0)
        self.assertEqual(note.read_text(), "personal edit")
        self.assertIn("积分", (self.output / "数学 (2).md").read_text())

    def test_batch_continues_after_error(self):
        image = self.folder / "slide.png"
        image.touch()
        with patch.object(app, "ocr", return_value=[["Slide 1"]]):
            self.assertEqual(self.convert(self.folder / "missing.mov", image), 1)
        self.assertIn("Slide 1", (self.output / "slide.md").read_text())

    def test_no_blank_output(self):
        source = self.folder / "empty.txt"
        source.touch()
        self.assertEqual(self.convert(source), 1)
        self.assertFalse(self.output.exists())

    def test_audio_only(self):
        clip = self.folder / "lecture.wav"
        clip.touch()
        with patch.object(app, "run", return_value='{"streams":[{"codec_type":"audio"}]}'), \
             patch.object(app, "speech", return_value="[00:01] Hello"), \
             patch.object(app, "ocr") as ocr:
            self.assertEqual(self.convert(clip), 0)
            ocr.assert_not_called()
        self.assertIn("[00:01] Hello", (self.output / "lecture.md").read_text())
