#!/usr/bin/env python3
"""Verify a rendered video file. Automated checks only; they do not replace watching and listening.

Checks: container and codec, resolution, frame rate, pixel format, duration, audio stream, black segments,
frozen segments, loudness and true peak. Opening and closing fades are allowed to be dark (--edge-black seconds).
Exit code 0 when nothing FAILs, 1 otherwise.
"""
import argparse
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_lib"))
import audiolib as A  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--codec", default="h264")
    ap.add_argument("--pix-fmt", default="yuv420p")
    ap.add_argument("--duration", type=float, default=None, help="expected duration in seconds")
    ap.add_argument("--duration-tolerance", type=float, default=0.1)
    ap.add_argument("--require-audio", action="store_true", help="fail when there is no audio stream")
    ap.add_argument("--edge-black", type=float, default=1.5, help="black allowed within this many seconds of the start or end")
    ap.add_argument("--target-lufs", type=float, default=None)
    ap.add_argument("--lufs-tolerance", type=float, default=1.5)
    ap.add_argument("--ceiling-dbtp", type=float, default=-1.0)
    ap.add_argument("--report", default=None)
    args = ap.parse_args()

    A.need("ffmpeg")
    info = A.probe(args.video)
    fmt = info["format"]
    vs = [s for s in info["streams"] if s["codec_type"] == "video"]
    au = [s for s in info["streams"] if s["codec_type"] == "audio"]
    dur = float(fmt["duration"])
    res = []

    def add(name, ok, detail, warn=False):
        res.append({"check": name, "status": "PASS" if ok else ("WARN" if warn else "FAIL"), "detail": detail})

    if not vs:
        sys.exit("error: no video stream")
    v = vs[0]
    add("codec", v["codec_name"] == args.codec, f"{v['codec_name']} (expected {args.codec})")
    add("resolution", (v["width"], v["height"]) == (args.width, args.height), f"{v['width']}x{v['height']} (expected {args.width}x{args.height})")
    fr = float(Fraction(v["avg_frame_rate"])) if v.get("avg_frame_rate") not in (None, "0/0") else 0.0
    add("frame rate", abs(fr - args.fps) < 0.01, f"{fr:.3f} fps (expected {args.fps})")
    add("pixel format", v.get("pix_fmt") == args.pix_fmt, f"{v.get('pix_fmt')} (expected {args.pix_fmt})")
    if args.duration is not None:
        add("duration", abs(dur - args.duration) <= args.duration_tolerance, f"{dur:.3f} s (expected {args.duration} +/- {args.duration_tolerance})")
    else:
        add("duration", dur > 0, f"{dur:.3f} s")
    add("audio stream", bool(au) or not args.require_audio, f"{len(au)} audio stream(s)" + (f": {au[0]['codec_name']} {au[0].get('sample_rate')} Hz" if au else ""), warn=not au)

    # black and frozen segments
    _, _, err = A.run(["ffmpeg", "-hide_banner", "-nostats", "-i", args.video, "-an", "-vf",
                       "blackdetect=d=0.1:pix_th=0.10,freezedetect=n=-60dB:d=0.5", "-f", "null", "-"], check=False)
    blacks = [(float(a), float(b)) for a, b in re.findall(r"black_start:([0-9.]+) black_end:([0-9.]+)", err)]
    bad_black = [(a, b) for a, b in blacks if a > args.edge_black and b < dur - args.edge_black]
    add("black frames", not bad_black, f"{len(blacks)} black segment(s); {len(bad_black)} outside the first and last {args.edge_black} s" +
        ("".join(f" [{a:.2f}-{b:.2f}]" for a, b in bad_black)))
    fs = [float(x) for x in re.findall(r"freeze_start: ([0-9.]+)", err)]
    fe = [float(x) for x in re.findall(r"freeze_end: ([0-9.]+)", err)]
    add("frozen frames", not fs, f"{len(fs)} frozen segment(s)" + "".join(f" [{a:.2f}-{(fe[i] if i < len(fe) else dur):.2f}]" for i, a in enumerate(fs)), warn=True)

    loud = None
    if au:
        loud = A.ebur128(args.video)
        tp = loud["true_peak_dbtp"]
        add("true peak", tp is not None and tp <= args.ceiling_dbtp, f"{tp} dBTP (ceiling {args.ceiling_dbtp})")
        if args.target_lufs is not None:
            add("loudness", abs(loud["integrated_lufs"] - args.target_lufs) <= args.lufs_tolerance,
                f"{loud['integrated_lufs']} LUFS (target {args.target_lufs} +/- {args.lufs_tolerance})")
        else:
            add("loudness", True, f"{loud['integrated_lufs']} LUFS (no target set)")

    summary = {s: sum(1 for r in res if r["status"] == s) for s in ("PASS", "WARN", "FAIL")}
    out = {"file": Path(args.video).name, "size_bytes": int(fmt.get("size", 0)), "duration_s": dur, "loudness": loud,
           "overall": "FAIL" if summary["FAIL"] else ("PASS-with-warnings" if summary["WARN"] else "PASS"),
           "summary": summary, "results": res, "note": "Automated checks only. Watching and listening review is separate."}
    if args.report:
        json.dump(out, open(args.report, "w", encoding="utf-8"), indent=1)
    for r in res:
        print(f"{r['status']:5s} {r['check']:14s} {r['detail']}")
    print(f"overall {out['overall']}")
    sys.exit(1 if summary["FAIL"] else 0)


if __name__ == "__main__":
    main()
