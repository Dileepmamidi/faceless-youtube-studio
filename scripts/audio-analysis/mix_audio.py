#!/usr/bin/env python3
"""Build the sound-effect bus and the final mix from a cue sheet.

Outputs (in --out-dir)
  voice-norm.wav   the narration with the common gain applied
  sfx-bus.wav      all effects: delayed, faded, gained per cue, ducked under the voice, same common gain
  mix.wav          voice + effects, loudness-normalised with a peak limiter
  mix-report.json  gains and measurements

The narration itself is never edited or re-timed, only scaled by one common gain. No music is added.
"""
import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_lib"))
import audiolib as A  # noqa: E402

SR = 48000


def ffm(args):
    A.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"] + args)


def speech_level_db(path):
    """Average power (dB) of the louder speech frames of a file, used to scale the ducking compressor."""
    s = A.decode_mono(path, 16000)
    rms, _ = A.envelope(s, 16000, hop_s=0.01, win_s=0.025)
    mx = max(rms)
    loud = [10 ** (v / 10) for v in rms if v > mx - 25]
    return 10 * math.log10(sum(loud) / len(loud) + 1e-12)


def duck_amount(txt):
    t = (txt or "none").strip().lower()
    if t.startswith("none") or not t:
        return 0.0
    for tok in t.replace(",", " ").split():
        try:
            return abs(float(tok))
        except ValueError:
            continue
    return 6.0


def build_graph(cues, sfx_dir, total, level_db, allow_duck):
    ch, buses = [], {}
    for i, c in enumerate(cues, 1):
        dur = float(c["duration_s"])
        fi = max(0.0, float(c["fade_in_ms"] or 0) / 1000)
        fo = max(0.0, float(c["fade_out_ms"] or 0) / 1000)
        fi, fo = min(fi, dur / 2), min(fo, dur / 2)
        delay = int(round(float(c["cue_time_s"]) * SR))
        chain = (f"[{i}:a]aformat=sample_fmts=fltp:sample_rates={SR}:channel_layouts=stereo,atrim=0:{dur:.4f},asetpts=PTS-STARTPTS,"
                 f"afade=t=in:st=0:d={fi:.4f},afade=t=out:st={max(0.0, dur - fo):.4f}:d={fo:.4f},"
                 f"volume={float(c['gain_db']):.2f}dB,adelay=delays={delay}S:all=1[c{i}]")
        ch.append(chain)
        amt = duck_amount(c.get("ducking")) if allow_duck else 0.0
        buses.setdefault(amt, []).append(f"[c{i}]")
    specs = sorted(buses)
    n_duck = sum(1 for s in specs if s > 0)
    # one copy of the voice for the mix, one key signal for each ducked bus
    labels = ["[vmix]"] + [f"[vk{k}]" for k in range(1, n_duck + 1)]
    lines = [f"[0:a]apad=whole_dur={total:.4f},atrim=0:{total:.4f},asplit={n_duck + 1}" + "".join(labels)]
    lines += ch
    outs, k = [], 0
    for amt in specs:
        j = len(outs) + 1
        group = "".join(buses[amt])
        m = len(buses[amt])
        mixed = f"{group}amix=inputs={m}:normalize=0,apad=whole_dur={total:.4f},atrim=0:{total:.4f}" if m > 1 else f"{group}apad=whole_dur={total:.4f},atrim=0:{total:.4f}"
        if amt > 0:
            k += 1
            thr_db = level_db - 12.0
            ratio = 1.0 / max(0.08, 1.0 - amt / 12.0)
            thr = min(1.0, max(0.001, 10 ** (thr_db / 20)))
            lines.append(f"{mixed}[d{j}]")
            lines.append(f"[d{j}][vk{k}]sidechaincompress=threshold={thr:.5f}:ratio={min(ratio, 20):.2f}:attack=10:release=250:makeup=1[b{j}]")
        else:
            lines.append(f"{mixed}[b{j}]")
        outs.append(f"[b{j}]")
    if len(outs) == 1:
        lines.append(f"{outs[0]}anull[sfx]")
    else:
        lines.append("".join(outs) + f"amix=inputs={len(outs)}:normalize=0[sfx]")
    lines.append("[sfx]asplit=2[sfxout][sfxmix]")
    lines.append("[vmix][sfxmix]amix=inputs=2:normalize=0:duration=longest[mixraw]")
    return ";\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--voice", required=True)
    ap.add_argument("--cues", required=True)
    ap.add_argument("--sfx-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--target-lufs", type=float, default=-14.0)
    ap.add_argument("--ceiling-db", type=float, default=-1.5, help="limiter ceiling (dBFS); true peak is verified separately")
    ap.add_argument("--no-duck", action="store_true", help="skip ducking (not recommended)")
    args = ap.parse_args()
    A.need("ffmpeg")
    cues = A.read_csv(args.cues)
    if not cues:
        sys.exit("error: the cue sheet is empty")
    for c in cues:
        p = os.path.join(args.sfx_dir, c["effect_file"])
        if not os.path.isfile(p):
            sys.exit(f"error: effect file not found: {p}")
    os.makedirs(args.out_dir, exist_ok=True)
    voice_dur = A.duration_of(args.voice)
    total = max(voice_dur, max(float(c["cue_time_s"]) + float(c["duration_s"]) for c in cues) + 0.05)

    with tempfile.TemporaryDirectory() as tmp:
        v48 = os.path.join(tmp, "voice48.wav")
        # A plain "-ac 2" upmix of a mono voice lowers it by 3 dB, which would shrink the margin the cue gains assume.
        # Copy the mono channel to both sides at full level instead.
        chans = [s for s in A.probe(args.voice)["streams"] if s["codec_type"] == "audio"][0].get("channels", 2)
        upmix = ["-af", "pan=stereo|c0=c0|c1=c0"] if int(chans) == 1 else ["-ac", "2"]
        ffm(["-i", args.voice, "-vn"] + upmix + ["-ar", str(SR), "-c:a", "pcm_f32le", v48])
        level = speech_level_db(v48)
        graph = build_graph(cues, args.sfx_dir, total, level, not args.no_duck)
        sfx_raw, mix_raw = os.path.join(tmp, "sfx-raw.wav"), os.path.join(tmp, "mix-raw.wav")
        cmd = ["-i", v48]
        for c in cues:
            cmd += ["-i", os.path.join(args.sfx_dir, c["effect_file"])]
        if len(graph) <= 24000:
            cmd += ["-filter_complex", graph]             # works on every FFmpeg version
        else:
            gfile = os.path.join(tmp, "graph.txt")        # very long graphs: FFmpeg 7+ file syntax
            open(gfile, "w", encoding="utf-8").write(graph)
            cmd += ["-/filter_complex", gfile]
        cmd += ["-map", "[sfxout]", "-c:a", "pcm_f32le", sfx_raw, "-map", "[mixraw]", "-c:a", "pcm_f32le", mix_raw]
        ffm(cmd)
        raw = A.ebur128(mix_raw)
        gain = args.target_lufs - raw["integrated_lufs"]
        lin = 10 ** (args.ceiling_db / 20)
        voice_out = os.path.join(args.out_dir, "voice-norm.wav")
        sfx_out = os.path.join(args.out_dir, "sfx-bus.wav")
        mix_out = os.path.join(args.out_dir, "mix.wav")
        result = None
        for attempt in range(3):
            ffm(["-i", v48, "-af", f"volume={gain:.3f}dB,apad=whole_dur={total:.4f},atrim=0:{total:.4f}", "-c:a", "pcm_f32le", voice_out])
            ffm(["-i", sfx_raw, "-af", f"volume={gain:.3f}dB", "-c:a", "pcm_f32le", sfx_out])
            ffm(["-i", voice_out, "-i", sfx_out, "-filter_complex",
                 f"[0:a][1:a]amix=inputs=2:normalize=0:duration=longest,alimiter=limit={lin:.5f}:attack=5:release=60:level=0[m]",
                 "-map", "[m]", "-c:a", "pcm_s24le", mix_out])
            result = A.ebur128(mix_out)
            err = args.target_lufs - result["integrated_lufs"]
            if abs(err) <= 0.5:
                break
            gain += err
    report = {"voice": os.path.basename(args.voice), "cues": len(cues), "duration_s": round(total, 3),
              "speech_level_db": round(level, 1), "ducking": "off" if args.no_duck else "on",
              "unity_mix_loudness": raw, "applied_gain_db": round(gain, 2),
              "final_mix": result, "target_lufs": args.target_lufs, "limiter_ceiling_dbfs": args.ceiling_db}
    json.dump(report, open(os.path.join(args.out_dir, "mix-report.json"), "w"), indent=1)
    print(f"mix: {result['integrated_lufs']} LUFS integrated (target {args.target_lufs}), true peak {result['true_peak_dbtp']} dBTP, gain {gain:+.1f} dB")
    print("wrote voice-norm.wav, sfx-bus.wav, mix.wav and mix-report.json in", args.out_dir)


if __name__ == "__main__":
    main()
