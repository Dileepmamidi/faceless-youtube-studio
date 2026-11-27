#!/usr/bin/env python3
"""Measure a narration recording and write a voice map.

Outputs (in --out):
  voice-map.json      loudness, noise floor, speech regions, pauses, sentence-like segments, peak envelope
  voice-segments.csv  one row per segment (start, end, duration, peak, rms, emphasis flag)

What this measures is sound, not words. A pause is not always a sentence end, and loudness is only a proxy
for emphasis. Confirm with a transcript or by listening before relying on any single boundary.
"""
import argparse
import json
import os
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_lib"))
import audiolib as A  # noqa: E402

SR = 16000
HOP = 0.01


def pct(sorted_vals, p):
    return sorted_vals[min(len(sorted_vals) - 1, int(p * len(sorted_vals)))]


def smooth(vals, n):
    """Moving average over n hops (simple, keeps length)."""
    out, acc = [], 0.0
    q = []
    for v in vals:
        q.append(v)
        acc += v
        if len(q) > n:
            acc -= q.pop(0)
        out.append(acc / len(q))
    return out


def detect_regions(rms, thr_hi, thr_lo, min_pause_hops, min_speech_hops):
    """Hysteresis speech detection; gaps shorter than min_pause are bridged."""
    regions, active, start = [], False, 0
    for i, v in enumerate(rms):
        if not active and v >= thr_hi:
            active, start = True, i
        elif active and v < thr_lo:
            # tentatively end; confirmed only if the quiet stretch lasts >= min_pause
            j = i
            while j < len(rms) and rms[j] < thr_lo:
                j += 1
            if j - i >= min_pause_hops or j >= len(rms):
                regions.append((start, i))
                active = False
    if active:
        regions.append((start, len(rms)))
    return [(a, b) for a, b in regions if b - a >= min_speech_hops]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-pause", type=float, default=0.18, help="shortest gap counted as a pause (s)")
    ap.add_argument("--sentence-pause", type=float, default=0.40, help="pause length that starts a new segment (s)")
    ap.add_argument("--paragraph-pause", type=float, default=0.90, help="pause length treated as paragraph level (s)")
    args = ap.parse_args()

    if not os.path.isfile(args.audio):
        sys.exit(f"error: file not found: {args.audio}")
    os.makedirs(args.out, exist_ok=True)

    info = A.probe(args.audio)
    audio_streams = [s for s in info["streams"] if s["codec_type"] == "audio"]
    if not audio_streams:
        sys.exit("error: no audio stream in this file")
    samples = A.decode_mono(args.audio, SR)
    dur = len(samples) / SR
    rms, peak = A.envelope(samples, SR, hop_s=HOP, win_s=0.025)
    rms_s = smooth(rms, 5)

    ordered = sorted(rms_s)
    noise_floor = pct(ordered, 0.10)
    top = pct(ordered, 0.95)
    # A synthetic voice has digital silence (-120 dB), so never trust a floor below -80 dB.
    floor_ref = max(noise_floor, -80.0)
    spread = max(1.0, top - floor_ref)
    thr_hi = max(floor_ref + max(10.0, 0.35 * spread), top - 38.0)   # relative to the floor and to the speech level
    thr_hi = min(thr_hi, top - 12.0)                                  # never so high that quiet speech is lost
    thr_lo = thr_hi - 3.0

    min_pause_hops = int(round(args.min_pause / HOP))
    regions = detect_regions(rms_s, thr_hi, thr_lo, min_pause_hops, int(round(0.08 / HOP)))
    if not regions:
        sys.exit("error: no speech detected. Check the file, or lower the noise threshold by trimming silence.")

    speech_regions = [{"start": round(a * HOP, 3), "end": round(b * HOP, 3)} for a, b in regions]
    pauses = []
    for (a0, b0), (a1, b1) in zip(regions, regions[1:]):
        d = (a1 - b0) * HOP
        cls = "paragraph" if d >= args.paragraph_pause else ("sentence" if d >= args.sentence_pause else "comma")
        pauses.append({"start": round(b0 * HOP, 3), "end": round(a1 * HOP, 3), "duration": round(d, 3), "class": cls})

    # segments: speech regions joined across pauses shorter than sentence-pause
    groups, cur = [], [regions[0]]
    for prev, nxt in zip(regions, regions[1:]):
        if (nxt[0] - prev[1]) * HOP >= args.sentence_pause:
            groups.append(cur)
            cur = [nxt]
        else:
            cur.append(nxt)
    groups.append(cur)

    segs = []
    for i, g in enumerate(groups, 1):
        a, b = g[0][0], g[-1][1]
        s0, s1 = int(a * HOP * SR), int(b * HOP * SR)
        seg_rms_vals = [v for (ra, rb) in g for v in rms[ra:rb]]
        # average power over speech frames only
        mean_pow = sum(10 ** (v / 10) for v in seg_rms_vals) / max(1, len(seg_rms_vals))
        seg_rms = 10 * __import__("math").log10(mean_pow + 1e-12)
        segs.append({"id": i, "start": round(a * HOP, 3), "end": round(b * HOP, 3), "duration": round((b - a) * HOP, 3),
                     "peak_dbfs": round(A.peak_dbfs(samples, s0, s1), 2), "rms_dbfs": round(seg_rms, 2)})

    rms_vals = [s["rms_dbfs"] for s in segs]
    med = statistics.median(rms_vals)
    sd = statistics.pstdev(rms_vals) if len(rms_vals) > 1 else 0.0
    for s in segs:
        z = 0.0 if sd < 0.25 else (s["rms_dbfs"] - med) / sd
        s["z"] = round(z, 2)
        s["flag"] = "emphasis" if z >= 1.0 else ("soft" if z <= -1.0 else "")

    loud = A.ebur128(args.audio)
    lead = speech_regions[0]["start"]
    trail = round(dur - speech_regions[-1]["end"], 3)
    # 50 ms peak envelope so later tools never need to re-read the audio
    step = int(0.05 / HOP)
    env50 = [round(max(peak[i:i + step]), 1) for i in range(0, len(peak), step)]

    vm = {
        "file": os.path.basename(args.audio),
        "duration_s": round(dur, 3),
        "sample_rate_hz": int(audio_streams[0].get("sample_rate", 0) or 0),
        "channels": int(audio_streams[0].get("channels", 0) or 0),
        "loudness": loud,
        "noise_floor_db": round(noise_floor, 1),
        "speech_threshold_db": round(thr_hi, 1),
        "global_peak_dbfs": round(A.peak_dbfs(samples), 2),
        "median_segment_peak_dbfs": round(statistics.median([s["peak_dbfs"] for s in segs]), 2),
        "median_segment_rms_dbfs": round(med, 2),
        "leading_silence_s": lead,
        "trailing_silence_s": trail,
        "params": {"min_pause_s": args.min_pause, "sentence_pause_s": args.sentence_pause, "paragraph_pause_s": args.paragraph_pause},
        "speech_regions": speech_regions,
        "pauses": pauses,
        "segments": segs,
        "peak_envelope": {"hop_s": 0.05, "dbfs": env50},
        "notes": "Measured from sound only. Pauses are not always sentence ends; emphasis flags are loudness outliers (|z| >= 1). Confirm with a transcript or by listening.",
    }
    with open(os.path.join(args.out, "voice-map.json"), "w", encoding="utf-8") as f:
        json.dump(vm, f, indent=1)
    A.write_csv(os.path.join(args.out, "voice-segments.csv"),
                ["id", "start", "end", "duration", "peak_dbfs", "rms_dbfs", "z", "flag"], segs)

    kinds = {k: sum(1 for p in pauses if p["class"] == k) for k in ("comma", "sentence", "paragraph")}
    print(f"{vm['file']}: {dur:.1f} s, integrated {loud['integrated_lufs']} LUFS, true peak {loud['true_peak_dbtp']} dBTP")
    print(f"noise floor {noise_floor:.1f} dB, speech threshold {thr_hi:.1f} dB")
    print(f"{len(speech_regions)} speech regions, {len(segs)} segments, pauses {kinds}")
    print(f"emphasis segments: {sum(1 for s in segs if s['flag'] == 'emphasis')}, soft: {sum(1 for s in segs if s['flag'] == 'soft')}")
    print(f"wrote {os.path.join(args.out, 'voice-map.json')} and voice-segments.csv")


if __name__ == "__main__":
    main()
