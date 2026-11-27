"""Tests for the audio tools: voice analysis, effect library, cue placement, mixing and the mix checker.

Run from the repository root:  python -m unittest discover -s tests -v
Needs FFmpeg and FFprobe on PATH. Uses only synthetic audio generated here (no recordings, no downloads).
"""
import csv
import json
import math
import os
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "scripts"
sys.path.insert(0, str(S / "_lib"))
import audiolib as A  # noqa: E402

HAVE_FFMPEG = shutil.which("ffmpeg") and shutil.which("ffprobe")


def py(script, *args):
    p = subprocess.run([sys.executable, str(S / script), *map(str, args)], capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def make_voice(path, plan, sr=16000, seed=3):
    """Synthetic speech-like audio: harmonic bursts with a 4 Hz syllable wobble, very quiet noise in the gaps."""
    rnd = random.Random(seed)
    total = plan[-1][1] + 1.0
    n = int(total * sr)
    data = [0.0] * n
    for a, b, level in plan:
        for i in range(int(a * sr), min(n, int(b * sr))):
            t = i / sr
            env = 0.65 + 0.35 * math.sin(2 * math.pi * 4 * t) ** 2          # syllables
            edge = min(1.0, (t - a) / 0.02, (b - t) / 0.03)                  # short fades at the ends
            f0 = 140 + 15 * math.sin(2 * math.pi * 0.7 * t)
            s = sum(math.sin(2 * math.pi * f0 * k * t) / k for k in range(1, 6))
            data[i] = level * env * edge * s / 2.2
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", max(-32768, min(32767, int(32767 * x + rnd.uniform(-2, 2))))) for x in data))


# speech 0.2-1.8 | pause 0.7 | 2.5-5.0, comma pause 0.2, 5.2-7.5 | pause 0.9 | 8.4-10.0 (loud, emphasised)
PLAN = [(0.2, 1.8, 0.35), (2.5, 5.0, 0.35), (5.2, 7.5, 0.30), (8.4, 10.0, 0.80)]


@unittest.skipUnless(HAVE_FFMPEG, "FFmpeg not available")
class AudioPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="studio-test-"))
        cls.voice = cls.tmp / "voice.wav"
        make_voice(cls.voice, PLAN)
        cls.map_dir = cls.tmp / "map"
        rc, out, err = py("audio-analysis/analyze_voice.py", cls.voice, "--out", cls.map_dir)
        assert rc == 0, err
        cls.vm = json.load(open(cls.map_dir / "voice-map.json", encoding="utf-8"))
        cls.sfx = cls.tmp / "sfx"
        rc, out, err = py("audio-analysis/make_sfx.py", "--out", cls.sfx)
        assert rc == 0, err
        cls.manifest = json.load(open(cls.sfx / "manifest.json", encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # voice analysis -------------------------------------------------------------------------------------------
    def test_segments_and_pauses_are_found(self):
        segs = self.vm["segments"]
        self.assertEqual(len(segs), 3)
        for seg, (a, b) in zip(segs, [(0.2, 1.8), (2.5, 7.5), (8.4, 10.0)]):
            self.assertAlmostEqual(seg["start"], a, delta=0.12)
            self.assertAlmostEqual(seg["end"], b, delta=0.12)
        kinds = [p["class"] for p in self.vm["pauses"]]
        self.assertEqual(kinds, ["sentence", "comma", "paragraph"])

    def test_loud_segment_is_flagged_as_emphasis(self):
        flags = [s["flag"] for s in self.vm["segments"]]
        self.assertEqual(flags[-1], "emphasis")

    def test_voice_map_measurements_are_sane(self):
        self.assertAlmostEqual(self.vm["duration_s"], 11.0, delta=0.05)
        self.assertLess(self.vm["loudness"]["true_peak_dbtp"], 0.0)
        self.assertGreater(len(self.vm["peak_envelope"]["dbfs"]), 100)

    # effect library --------------------------------------------------------------------------------------------
    def test_effects_are_normalised_and_have_clean_edges(self):
        self.assertEqual(len(self.manifest["effects"]), 10)
        for name, e in self.manifest["effects"].items():
            self.assertAlmostEqual(e["peak_dbfs"], -6.0, delta=0.1, msg=name)
            s = A.decode_mono(self.sfx / name, 48000)
            # a real click is a jump away from silence; a fade-in starts at zero and ramps
            self.assertLess(A.peak_dbfs(s, 0, 2), -45.0, f"{name} starts with a jump")
            self.assertLess(A.peak_dbfs(s, len(s) - 2, len(s)), -45.0, f"{name} ends with a jump")

    def test_effect_library_is_reproducible(self):
        other = self.tmp / "sfx2"
        rc, _, err = py("audio-analysis/make_sfx.py", "--out", other)
        self.assertEqual(rc, 0, err)
        self.assertEqual((other / "whoosh-soft.wav").read_bytes(), (self.sfx / "whoosh-soft.wav").read_bytes())

    # cue placement ---------------------------------------------------------------------------------------------
    def events(self, rows):
        p = self.tmp / "events.csv"
        with open(p, "w", newline="", encoding="utf-8-sig") as f:     # with a BOM, as PowerShell and Excel write it
            w = csv.writer(f)
            w.writerow(["scene_id", "event_id", "visual_event", "event_time_s", "event_type", "importance", "anchor_hint"])
            for r in rows:
                w.writerow(r + [""])
        return p

    def cues(self, rows, name="cues.csv"):
        ev = self.events(rows)
        out = self.tmp / name
        rc, so, err = py("voice-timing/build_cue_sheet.py", "--voice-map", self.map_dir / "voice-map.json", "--events", ev,
                         "--sfx-manifest", self.sfx / "manifest.json", "--out", out)
        self.assertEqual(rc, 0, err + so)
        return A.read_csv(out), out

    def test_cues_land_in_pauses_and_not_over_words(self):
        rows, _ = self.cues([["S1", "E1", "chapter card", "2.10", "transition", "functional"],     # inside the 1.8-2.5 pause
                             ["S1", "E2", "pin", "8.00", "map-pin", "functional"]])                 # inside the 7.5-8.4 pause
        for r in rows:
            self.assertEqual(r["voice_state"], "pause", r)
            self.assertEqual(r["ducking"], "none")

    def test_cue_in_the_middle_of_speech_is_quietened_and_ducked(self):
        rows, _ = self.cues([["S1", "E1", "number", "3.80", "number", "functional"]])
        r = rows[0]
        self.assertEqual(r["voice_state"], "over-speech")
        self.assertTrue(r["ducking"].startswith("strong"))
        self.assertIn("retime", r["snap_note"])

    def test_cue_is_moved_out_of_speech_when_a_pause_is_close(self):
        rows, _ = self.cues([["S1", "E1", "ui", "2.40", "ui", "functional"]])      # 2.40 is 0.1 s before speech
        self.assertNotEqual(rows[0]["voice_state"], "over-speech")
        self.assertLess(float(rows[0]["cue_time_s"]), 2.45)

    def test_gain_depends_on_class_and_on_each_effect_file(self):
        rows, _ = self.cues([["S1", "E1", "a", "2.10", "transition", "functional"],
                             ["S1", "E2", "b", "8.00", "ui", "decorative"],
                             ["S1", "E3", "c", "0.00", "ambience", "decorative"]])
        by = {r["event_id"]: r for r in rows}
        gains = {float(r["gain_db"]) for r in rows}
        self.assertEqual(len(gains), 3, "every effect should get its own gain")
        for r in rows:
            peak = self.manifest["effects"][r["effect_file"]]["peak_dbfs"]
            landed = float(r["gain_db"]) + peak
            under = float(r["nearby_voice_dbfs"]) - landed
            want = 20.0 if r["event_id"] == "E3" else (18.0 if r["event_id"] == "E2" else 12.0)
            self.assertAlmostEqual(under, want, delta=0.2, msg=r["cue_id"])

    def test_events_file_with_a_bom_is_read(self):
        self.cues([["S1", "E1", "x", "2.10", "transition", "functional"]])

    # mix and checker -------------------------------------------------------------------------------------------
    def test_full_mix_passes_the_checker(self):
        rows, cue_path = self.cues([["S1", "E1", "ambience", "0.00", "ambience", "decorative"],
                                    ["S1", "E2", "chapter card", "2.10", "transition", "functional"],
                                    ["S2", "E3", "pin", "8.00", "map-pin", "functional"],
                                    ["S2", "E4", "number on emphasised line", "9.20", "number", "functional"]])
        mix = self.tmp / "mix"
        rc, so, err = py("audio-analysis/mix_audio.py", "--voice", self.voice, "--cues", cue_path, "--sfx-dir", self.sfx, "--out-dir", mix)
        self.assertEqual(rc, 0, err)
        rep = self.tmp / "check.json"
        rc, so, err = py("quality-control/check_mix.py", "--voice", mix / "voice-norm.wav", "--sfx-bus", mix / "sfx-bus.wav", "--mix", mix / "mix.wav",
                         "--cues", cue_path, "--voice-map", self.map_dir / "voice-map.json", "--report", rep, "--sfx-manifest", self.sfx / "manifest.json")
        data = json.load(open(rep, encoding="utf-8"))
        self.assertEqual(rc, 0, so)
        self.assertEqual(data["summary"]["FAIL"], 0)
        loud = data["loudness"]["integrated_lufs"]
        self.assertAlmostEqual(loud, -14.0, delta=1.0)
        # the voice must not have been altered except for one common gain: compare the voice stem with the source
        a, b = A.decode_mono_float(self.voice, 16000), A.decode_mono_float(mix / "voice-norm.wav", 16000)
        n = min(len(a), len(b))
        gain = rep_gain = (sum(abs(x) for x in b[:n]) + 1e-9) / (sum(abs(x) for x in a[:n]) + 1e-9)
        err_rms = math.sqrt(sum((b[i] - a[i] * gain) ** 2 for i in range(0, n, 7)) / (n / 7)) / (math.sqrt(sum((a[i] * gain) ** 2 for i in range(0, n, 7)) / (n / 7)) + 1e-9)
        self.assertLess(err_rms, 0.02, "the narration was altered by more than a common gain")

    def test_checker_catches_effects_that_are_too_loud(self):
        rows, cue_path = self.cues([["S1", "E1", "chapter card", "2.10", "transition", "functional"]], "loud.csv")
        loud = self.tmp / "loud-cues.csv"
        rows[0]["gain_db"] = "-1.0"                                    # effect nearly as loud as the voice
        A.write_csv(loud, list(rows[0].keys()), rows)
        mix = self.tmp / "mix-loud"
        py("audio-analysis/mix_audio.py", "--voice", self.voice, "--cues", loud, "--sfx-dir", self.sfx, "--out-dir", mix)
        rc, so, err = py("quality-control/check_mix.py", "--voice", mix / "voice-norm.wav", "--sfx-bus", mix / "sfx-bus.wav", "--mix", mix / "mix.wav",
                         "--cues", loud, "--voice-map", self.map_dir / "voice-map.json", "--report", self.tmp / "loud.json", "--sfx-manifest", self.sfx / "manifest.json")
        self.assertEqual(rc, 1, "a far-too-loud effect must fail the check")
        self.assertIn("margin", so)

    def test_checker_catches_a_cue_that_is_out_of_sync(self):
        rows, cue_path = self.cues([["S1", "E1", "pin", "8.00", "map-pin", "functional"]], "sync.csv")
        shifted = self.tmp / "shifted.csv"
        rows[0]["cue_time_s"] = f"{float(rows[0]['cue_time_s']) + 0.08:.3f}"       # the mix is built 80 ms late
        A.write_csv(shifted, list(rows[0].keys()), rows)
        mix = self.tmp / "mix-shift"
        py("audio-analysis/mix_audio.py", "--voice", self.voice, "--cues", shifted, "--sfx-dir", self.sfx, "--out-dir", mix)
        rc, so, err = py("quality-control/check_mix.py", "--voice", mix / "voice-norm.wav", "--sfx-bus", mix / "sfx-bus.wav", "--mix", mix / "mix.wav",
                         "--cues", cue_path, "--voice-map", self.map_dir / "voice-map.json", "--report", self.tmp / "shift.json", "--sfx-manifest", self.sfx / "manifest.json")
        self.assertEqual(rc, 1, so)
        self.assertIn("sync", so)


@unittest.skipUnless(HAVE_FFMPEG, "FFmpeg not available")
class VideoChecker(unittest.TestCase):
    def test_check_video_passes_and_fails_correctly(self):
        tmp = Path(tempfile.mkdtemp(prefix="studio-video-"))
        try:
            v = tmp / "t.mp4"
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=2",
                            "-f", "lavfi", "-i", "sine=f=440:d=2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "ultrafast",
                            "-c:a", "aac", "-shortest", str(v)], check=True)
            rc, so, _ = py("quality-control/check_video.py", v, "--duration", 2, "--require-audio")
            self.assertEqual(rc, 0, so)
            rc, so, _ = py("quality-control/check_video.py", v, "--width", 1280, "--height", 720)
            self.assertEqual(rc, 1)
            self.assertIn("resolution", so)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class RepoTools(unittest.TestCase):
    def test_check_repo_finds_problems_and_passes_a_clean_tree(self):
        tmp = Path(tempfile.mkdtemp(prefix="studio-repo-"))
        try:
            (tmp / "ok.md").write_text("Nothing private here. Use <your-workspace> as a placeholder.\n", encoding="utf-8")
            rc, so, _ = py("quality-control/check_repo.py", "--root", tmp)
            self.assertEqual(rc, 0, so)
            token = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
            (tmp / "bad.md").write_text(f"token {token}\nfile C:\\Users\\someone\\Videos\\x.mp4\nmail person{chr(64)}testdomain.invalid\n", encoding="utf-8")
            (tmp / "big.bin").write_bytes(b"0" * (2 * 1024 * 1024))
            (tmp / "tool.exe").write_bytes(b"MZ")
            rc, so, _ = py("quality-control/check_repo.py", "--root", tmp, "--max-mb", 1, "--forbid", "someone")
            self.assertEqual(rc, 1)
            for needle in ("GitHub token", "Windows user path", "e-mail address", "MB (limit", "binary or archive", "forbidden personal string"):
                self.assertIn(needle, so)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_validate_skills(self):
        tmp = Path(tempfile.mkdtemp(prefix="studio-skill-"))
        try:
            good = tmp / "good-skill"
            good.mkdir()
            (good / "SKILL.md").write_text("---\nname: good-skill\ndescription: Does a thing.\n---\n# Good\n", encoding="utf-8")
            rc, so, _ = py("quality-control/validate_skills.py", "--root", tmp)
            self.assertEqual(rc, 0, so)
            bad = tmp / "bad-skill"
            bad.mkdir()
            (bad / "SKILL.md").write_text("---\nname: Other_Name\n---\n# Bad\n", encoding="utf-8")
            rc, so, _ = py("quality-control/validate_skills.py", "--root", tmp)
            self.assertEqual(rc, 1)
            self.assertIn("description", so)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
