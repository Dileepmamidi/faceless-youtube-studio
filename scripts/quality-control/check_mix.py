#!/usr/bin/env python3
"""Verify a finished mix against its cue sheet and voice map.

Checks (each result is PASS, WARN or FAIL):
  loudness     integrated loudness near the target
  true-peak    true peak at or below the ceiling
  clipping     no samples at full scale in the mix
  limiter      how much the final limiter had to pull the loudest voice peaks down (WARN above 2 dB)
  margin       at every cue the effect peak sits far enough under the nearby voice peak. Measured on the stems, in the
               parts of the cue that no other effect overlaps. Minimum: functional 10 dB, decorative 16 dB,
               ambience 18 dB (the design targets are 12, 18 and 20 dB)
  placement    cues marked pause / speech-start / speech-edge do not overlap speech or an emphasised segment
  sync         the effect starts within 30 ms of its cue time (envelope correlation against the effect file)
  dropout      the mix is never more than 3 dB quieter than the voice while the voice is speaking

Exit code 0 when nothing FAILs, 1 otherwise. This is an automated measurement; it does not replace listening.
"""
import argparse
import json
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_lib"))
import audiolib as A  # noqa: E402

SR = 16000
CSR = 4000      # rate used for the sync correlation
MIN_MARGIN = {"functional": 10.0, "decorative": 16.0, "ambience": 18.0}
REPO = Path(__file__).resolve().parents[2]


def pk_db(samples, t0, t1, sr=SR):
    a, b = max(0, int(t0 * sr)), min(len(samples), int(t1 * sr))
    if b <= a:
        return A.FLOOR_DB
    seg = samples[a:b]
    return A.db(max(max(seg), -min(seg)))


def rms_db(samples, t0, t1, sr=SR):
    a, b = max(0, int(t0 * sr)), min(len(samples), int(t1 * sr))
    if b <= a:
        return A.FLOOR_DB
    seg = samples[a:b]
    return 10 * math.log10(sum(x * x for x in seg) / len(seg) + 1e-12)


def overlap(a0, a1, b0, b1):
    return max(0.0, min(a1, b1) - max(a0, b0))


def free_intervals(t, d, others, min_len=0.08):
    """Parts of [t, t+d] not covered by any other cue's interval."""
    pieces = [(t, t + d)]
    for a, b in others:
        nxt = []
        for p0, p1 in pieces:
            if b <= p0 or a >= p1:
                nxt.append((p0, p1))
            else:
                if a > p0:
                    nxt.append((p0, a))
                if b < p1:
                    nxt.append((b, p1))
        pieces = nxt
    return [(a, b) for a, b in pieces if b - a >= min_len]


def env4k(x, step=4):
    """Rectified, smoothed envelope at 4 kHz (about 1 ms resolution)."""
    return [sum(abs(v) for v in x[i:i + step]) / step for i in range(0, len(x) - step + 1, step)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--voice", required=True, help="the voice stem used in the mix (voice-norm.wav)")
    ap.add_argument("--sfx-bus", required=True)
    ap.add_argument("--mix", required=True)
    ap.add_argument("--cues", required=True)
    ap.add_argument("--voice-map", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--sfx-manifest", default=str(REPO / "assets" / "sfx" / "manifest.json"))
    ap.add_argument("--sfx-dir", default=None, help="folder with the effect files (default: next to the manifest)")
    ap.add_argument("--target-lufs", type=float, default=-14.0)
    ap.add_argument("--lufs-tolerance", type=float, default=1.0)
    ap.add_argument("--ceiling-dbtp", type=float, default=-1.0)
    args = ap.parse_args()

    sfx_dir = args.sfx_dir or os.path.dirname(os.path.abspath(args.sfx_manifest))
    cues = A.read_csv(args.cues)
    vm = json.load(open(args.voice_map, encoding="utf-8"))
    effects = json.load(open(args.sfx_manifest, encoding="utf-8"))["effects"]
    regions, segments = vm["speech_regions"], vm["segments"]
    voice = A.decode_mono_float(args.voice, SR)
    bus = A.decode_mono_float(args.sfx_bus, SR)
    mix = A.decode_mono_float(args.mix, SR)
    bus_c = A.decode_mono_float(args.sfx_bus, CSR)
    results = []

    def add(check, status, detail, cue=""):
        results.append({"check": check, "cue": cue, "status": status, "detail": detail})

    loud = A.ebur128(args.mix)
    I, tp = loud["integrated_lufs"], loud["true_peak_dbtp"]
    add("loudness", "PASS" if abs(I - args.target_lufs) <= args.lufs_tolerance else "FAIL",
        f"integrated {I} LUFS (target {args.target_lufs} +/- {args.lufs_tolerance})")
    add("true-peak", "PASS" if tp <= args.ceiling_dbtp else "FAIL", f"true peak {tp} dBTP (ceiling {args.ceiling_dbtp})")
    clipped = 0
    for ch in range(min(2, A.channel_count(args.mix))):
        clipped += sum(1 for x in A.decode_channel(args.mix, SR, ch) if abs(x) >= 0.9995)
    add("clipping", "PASS" if clipped == 0 else "FAIL", f"{clipped} samples at full scale")
    vpk, mpk = pk_db(voice, 0, len(voice) / SR), pk_db(mix, 0, len(mix) / SR)
    red = vpk - mpk
    add("limiter", "PASS" if red <= 2.0 else "WARN",
        f"loudest voice peak {vpk:.1f} dBFS before the limiter, {mpk:.1f} dBFS after ({max(0.0, red):.1f} dB of limiting)"
        + ("" if red <= 2.0 else "; consider a lower loudness target such as -16 LUFS to leave the voice less limited"))

    intervals = [(float(c["cue_time_s"]), float(c["cue_time_s"]) + float(c["duration_s"])) for c in cues]
    is_bed = [effects.get(c["effect_file"], {}).get("class") == "ambience" for c in cues]
    for n, c in enumerate(cues):
        cid, eff = c["cue_id"], c["effect_file"]
        t, d = float(c["cue_time_s"]), float(c["duration_s"])
        cls = effects.get(eff, {}).get("class", "functional")
        # other effects hide this one only if they are not a quiet bed; a bed under an effect only makes the
        # measured peak slightly higher, which keeps the margin check on the safe side
        others = [iv for k, iv in enumerate(intervals) if k != n and (not is_bed[k] or cls == "ambience")]

        # margin: effect peak in the parts of the cue that no other effect covers, against the voice peak around them
        free = free_intervals(t, d, others, min_len=min(0.08, d * 0.5))
        if not free:
            add("margin", "WARN", f"{eff}: fully overlapped by other effects, margin not measurable", cid)
        else:
            worst = None
            # a bed is judged against the typical voice level (median segment peak in the voice stem), not one loud word
            typical = sorted(pk_db(voice, s["start"], s["end"]) for s in segments)[len(segments) // 2] if segments else A.FLOOR_DB
            for a, b in free:
                sfx_pk = pk_db(bus, a, b)
                voice_pk = typical if cls == "ambience" else pk_db(voice, a - 0.5, b + 0.5)
                if voice_pk < -60 and segments and cls != "ambience":
                    near = min(segments, key=lambda s: min(abs(a - s["start"]), abs(a - s["end"])))
                    voice_pk = pk_db(voice, near["start"], near["end"])
                m = voice_pk - sfx_pk
                if worst is None or m < worst[0]:
                    worst = (m, sfx_pk, voice_pk)
            m, sfx_pk, voice_pk = worst
            need = MIN_MARGIN[cls]
            add("margin", "PASS" if m >= need else "FAIL",
                f"{eff}: effect peak {sfx_pk:.1f} dBFS, voice peak {voice_pk:.1f} dBFS, margin {m:.1f} dB (need {need:.0f}, class {cls})", cid)

        # placement
        body = min(d, 1.0)
        ov = sum(overlap(t, t + body, r["start"], r["end"]) for r in regions)
        emph = sum(overlap(t, t + body, s["start"], s["end"]) for s in segments if s.get("flag") == "emphasis")
        state = c["voice_state"]
        if state in ("pause", "speech-start", "speech-edge"):
            ok = ov / body <= 0.25 and emph == 0
            add("placement", "PASS" if ok else "FAIL",
                f"{state}: {ov / body:.0%} of the effect overlaps speech" + (", on an emphasised segment" if emph else ""), cid)
        elif state == "over-speech":
            add("placement", "WARN", f"over speech by design ({ov / body:.0%} overlap); quietened and ducked, retime the visual if possible", cid)
        else:
            add("placement", "PASS", "ambience bed", cid)

        # sync: correlate the first 150 ms of the effect's envelope against the bus envelope around the cue time
        if cls != "ambience":
            path = os.path.join(sfx_dir, eff)
            if not os.path.isfile(path):
                add("sync", "WARN", f"effect file {eff} not found next to the manifest; sync not verified", cid)
                continue
            e_full = A.decode_mono_float(path, CSR)
            tm = env4k(e_full[: int(0.15 * CSR)])
            tm = [v for v in tm]
            m_t = sum(tm) / len(tm)
            tz = [v - m_t for v in tm]
            tn = math.sqrt(sum(v * v for v in tz)) or 1.0
            bus_env = env4k(bus_c)                        # 1 ms steps
            c0 = int(round(t * 1000))
            best = (-2.0, 0)
            for lag in range(-100, 101):
                i0 = c0 + lag
                if i0 < 0 or i0 + len(tm) > len(bus_env):
                    continue
                seg = bus_env[i0:i0 + len(tm)]
                ms = sum(seg) / len(seg)
                sz = [v - ms for v in seg]
                sn = math.sqrt(sum(v * v for v in sz))
                if sn < 1e-9:
                    continue
                r = sum(a * b for a, b in zip(tz, sz)) / (tn * sn)
                if r > best[0]:
                    best = (r, lag)
            r, lag = best
            if r < 0.5:
                add("sync", "WARN", f"onset could not be verified (correlation {r:.2f}); the effect may be masked by other sounds", cid)
            else:
                add("sync", "PASS" if abs(lag) <= 30 else "FAIL", f"effect onset {lag:+d} ms from the cue time (correlation {r:.2f})", cid)

    bad = 0
    for r in regions:
        if r["end"] - r["start"] < 0.2:
            continue
        if rms_db(mix, r["start"], r["end"]) < rms_db(voice, r["start"], r["end"]) - 3.0:
            bad += 1
    add("dropout", "PASS" if bad == 0 else "FAIL", f"{bad} speech regions where the mix is more than 3 dB quieter than the voice")

    summary = {s: sum(1 for r in results if r["status"] == s) for s in ("PASS", "WARN", "FAIL")}
    overall = "FAIL" if summary["FAIL"] else ("PASS-with-warnings" if summary["WARN"] else "PASS")
    json.dump({"overall": overall, "summary": summary, "loudness": loud, "results": results,
               "note": "Automated measurement only. Listening review is still required."},
              open(args.report, "w", encoding="utf-8"), indent=1)
    for r in results:
        if r["status"] != "PASS":
            print(f"{r['status']:5s} {r['check']:10s} {r['cue']:4s} {r['detail']}")
    print(f"overall {overall}; summary {summary}; wrote {args.report}")
    sys.exit(1 if summary["FAIL"] else 0)


if __name__ == "__main__":
    main()
