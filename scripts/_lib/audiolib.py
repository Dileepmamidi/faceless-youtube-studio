"""Shared audio helpers for the studio scripts. Standard library only; calls ffmpeg and ffprobe."""
import array
import csv
import json
import math
import os
import re
import shutil
import subprocess
import sys

FLOOR_DB = -120.0


def need(tool):
    path = shutil.which(tool)
    if not path:
        sys.exit(f"error: {tool} was not found on PATH. Install FFmpeg (which includes ffprobe) and try again.")
    return path


def run(cmd, check=True):
    """Run a command, return (returncode, stdout bytes, stderr text)."""
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    err = p.stderr.decode("utf-8", errors="replace")
    if check and p.returncode != 0:
        sys.exit(f"error: command failed ({p.returncode}): {' '.join(map(str, cmd[:6]))} ...\n{err[-800:]}")
    return p.returncode, p.stdout, err


def probe(path):
    need("ffprobe")
    _, out, _ = run(["ffprobe", "-v", "error", "-show_entries",
                     "format=duration,size,bit_rate:stream=index,codec_type,codec_name,sample_rate,channels,width,height,r_frame_rate,avg_frame_rate,pix_fmt",
                     "-of", "json", str(path)])
    return json.loads(out.decode("utf-8"))


def duration_of(path):
    info = probe(path)
    return float(info["format"]["duration"])


def channel_count(path):
    streams = [s for s in probe(path)["streams"] if s["codec_type"] == "audio"]
    return int(streams[0].get("channels", 1)) if streams else 1


def mono_filter(path):
    """Downmix arguments that AVERAGE the channels. FFmpeg's default stereo-to-mono matrix adds 3 dB when the
    two channels are identical, which would inflate every measurement."""
    return ["-af", "pan=mono|c0=0.5*c0+0.5*c1"] if channel_count(path) >= 2 else ["-ac", "1"]


def decode_channel(path, sample_rate=16000, index=0):
    """Decode one channel (0 = left, 1 = right) as 32-bit float."""
    need("ffmpeg")
    ch = channel_count(path)
    sel = ["-af", f"pan=mono|c0=c{min(index, ch - 1)}"] if ch >= 2 else ["-ac", "1"]
    _, out, _ = run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path), "-vn"] + sel +
                    ["-ar", str(sample_rate), "-f", "f32le", "-"])
    a = array.array("f")
    a.frombytes(out[: len(out) - (len(out) % 4)])
    if sys.byteorder == "big":
        a.byteswap()
    return a


def decode_mono(path, sample_rate=16000):
    """Decode any audio/video file to mono signed 16-bit samples (channels averaged)."""
    need("ffmpeg")
    _, out, _ = run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path), "-vn"] + mono_filter(path) +
                    ["-ar", str(sample_rate), "-f", "s16le", "-"])
    a = array.array("h")
    a.frombytes(out[: len(out) - (len(out) % 2)])
    if sys.byteorder == "big":
        a.byteswap()
    return a


def decode_mono_float(path, sample_rate=16000):
    """Decode to mono 32-bit float (values may exceed +/-1.0, so stems above 0 dBFS are not clipped)."""
    need("ffmpeg")
    _, out, _ = run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path), "-vn"] + mono_filter(path) +
                    ["-ar", str(sample_rate), "-f", "f32le", "-"])
    a = array.array("f")
    a.frombytes(out[: len(out) - (len(out) % 4)])
    if sys.byteorder == "big":
        a.byteswap()
    return a


def db(x):
    return 20.0 * math.log10(x) if x > 1e-9 else FLOOR_DB


def peak_dbfs(samples, start=0, end=None):
    end = len(samples) if end is None else end
    if end <= start:
        return FLOOR_DB
    seg = samples[start:end]
    m = max(max(seg), -min(seg))
    return db(m / 32768.0)


def rms_dbfs(samples, start=0, end=None):
    end = len(samples) if end is None else end
    if end <= start:
        return FLOOR_DB
    seg = samples[start:end]
    s = sum(x * x for x in seg) / len(seg)
    return 10.0 * math.log10(s / (32768.0 ** 2) + 1e-12)


def envelope(samples, sample_rate, hop_s=0.01, win_s=0.025):
    """Return (rms_db list, peak_db list), one value per hop."""
    hop = max(1, int(sample_rate * hop_s))
    win = max(hop, int(sample_rate * win_s))
    rms, peak = [], []
    n = len(samples)
    for i in range(0, max(1, n - win + 1), hop):
        seg = samples[i:i + win]
        s = sum(x * x for x in seg) / len(seg)
        rms.append(10.0 * math.log10(s / (32768.0 ** 2) + 1e-12))
        peak.append(db(max(max(seg), -min(seg)) / 32768.0))
    return rms, peak


def ebur128(path):
    """Measure integrated loudness (LUFS), loudness range (LU) and true peak (dBTP)."""
    need("ffmpeg")
    _, _, err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af",
                     "ebur128=peak=true", "-f", "null", "-"], check=False)
    tail = err[err.rfind("Summary:"):] if "Summary:" in err else err[-1500:]
    def grab(pat):
        m = re.search(pat, tail)
        return float(m.group(1)) if m else None
    return {"integrated_lufs": grab(r"I:\s+(-?[0-9.]+) LUFS"), "lra_lu": grab(r"LRA:\s+([0-9.]+) LU"),
            "true_peak_dbtp": grab(r"Peak:\s+(-?[0-9.]+) dBFS")}


def read_csv(path):
    # utf-8-sig: PowerShell 5.1 and Excel write a byte-order mark that would otherwise corrupt the first column name
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(f)]


def write_csv(path, fieldnames, rows):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def wav_peak_and_duration(path):
    """Peak (dBFS) and duration (s) of a 16-bit PCM WAV, via ffmpeg decode (works for any WAV)."""
    a = decode_mono(path, sample_rate=48000)
    return peak_dbfs(a), len(a) / 48000.0
