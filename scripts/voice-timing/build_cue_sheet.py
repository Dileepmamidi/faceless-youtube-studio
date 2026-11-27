#!/usr/bin/env python3
"""Build a sound-effect cue sheet from narration timing and visual events.

Inputs
  --voice-map     voice-map.json from analyze_voice.py
  --events        events.csv (scene_id,event_id,visual_event,event_time_s,event_type,importance[,anchor_hint][,effect_file])
  --sfx-manifest  assets/sfx/manifest.json

For every event the script
  1. moves the cue to the nearest safe moment (a pause, just before a speech segment starts, or just after one
     ends) inside --snap-window seconds; if none exists the cue stays put, is marked over-speech and is quietened;
  2. avoids loudness-emphasis segments;
  3. measures the voice peak around the cue and sets the effect gain so its peak lands 12 dB (functional),
     18 dB (decorative) or 20 dB (ambience) under that peak, using each file's own measured peak;
  4. records the ducking the mixer must apply while the voice is present.
"""
import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_lib"))
import audiolib as A  # noqa: E402

COLUMNS = ["cue_id", "scene_id", "event_id", "visual_event", "event_time_s", "cue_time_s", "duration_s", "effect_file",
           "fade_in_ms", "fade_out_ms", "gain_db", "nearby_voice_dbfs", "voice_state", "ducking", "snap_note"]
OFFSETS = {"functional": 12.0, "decorative": 18.0, "ambience": 20.0}
LEAD_BEFORE_SPEECH = 0.08   # a cue may begin this long before a segment starts
AFTER_SPEECH = 0.05         # or this long after one ends
OVER_SPEECH_EXTRA_DB = 6.0
REQUIRED = ["scene_id", "event_id", "visual_event", "event_time_s", "event_type", "importance"]


def overlap(a0, a1, b0, b1):
    return max(0.0, min(a1, b1) - max(a0, b0))


def fit_in_pause(t0, p, body):
    """Start time inside pause p that is closest to t0 and, when the pause is long enough, lets the whole effect
    finish before the next word starts."""
    lo = p["start"] + 0.02
    hi = p["end"] - body - 0.03
    return min(max(t0, lo), hi) if hi >= lo else lo


def speech_overlap(c, length, regions):
    return sum(overlap(c, c + length, r["start"], r["end"]) for r in regions)


def emphasis_overlap(c, length, segments):
    return sum(overlap(c, c + length, s["start"], s["end"]) for s in segments if s.get("flag") == "emphasis")


def nearby_peak(c, length, segments, fallback, env=None, median_peak=None):
    """Voice peak (dBFS) within 0.5 s of the cue: from the 50 ms peak envelope, so a loud word elsewhere in a
    long segment does not set the level. Falls back to the nearest segment when the window holds no speech."""
    lo, hi = c - 0.5, c + length + 0.5
    if env and median_peak is not None:
        hop = env["hop_s"]
        frames = env["dbfs"][max(0, int(lo / hop)):int(hi / hop) + 1]
        if frames and max(frames) >= median_peak - 30.0:
            return max(frames)
    hits = [s["peak_dbfs"] for s in segments if overlap(lo, hi, s["start"], s["end"]) > 0]
    if hits:
        return max(hits)
    if segments:
        mid = c + length / 2
        near = min(segments, key=lambda s: min(abs(mid - s["start"]), abs(mid - s["end"])))
        return near["peak_dbfs"]
    return fallback


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--voice-map", required=True)
    ap.add_argument("--events", required=True)
    ap.add_argument("--sfx-manifest", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--snap-window", type=float, default=0.35)
    args = ap.parse_args()

    vm = json.load(open(args.voice_map, encoding="utf-8"))
    man = json.load(open(args.sfx_manifest, encoding="utf-8"))
    effects, defaults = man["effects"], man["defaults"]
    segments, pauses, regions = vm["segments"], vm["pauses"], vm["speech_regions"]
    voice_dur = vm["duration_s"]
    W = args.snap_window
    rows_in = A.read_csv(args.events)
    if not rows_in:
        sys.exit("error: the events file has no rows")
    for col in REQUIRED:
        if col not in rows_in[0]:
            sys.exit(f"error: events file is missing the column '{col}'")

    cues, warnings = [], []
    for r in rows_in:
        etype, imp = r["event_type"], r["importance"] or "functional"
        t0 = float(r["event_time_s"])
        fname = r.get("effect_file") or defaults.get(etype)
        if not fname or fname not in effects:
            sys.exit(f"error: event {r['event_id']}: no effect available for type '{etype}' (file: {fname})")
        eff = effects[fname]
        dur = float(eff["duration_s"])
        # decorative if either the event or the effect file is decorative (the checker applies the same rule)
        cls = "ambience" if etype == "ambience" else (
            "decorative" if (imp == "decorative" or eff.get("class") == "decorative") else "functional")
        body = min(dur, 1.0)   # the part of the effect that matters for masking

        if etype == "ambience":
            c, state, note = t0, "bed", "ambience bed: kept at its event time and ducked under speech"
            ov = speech_overlap(c, dur, regions)
        else:
            cands = {round(t0, 3): "kept at event time"}
            for p in pauses:
                if overlap(t0 - W, t0 + W, p["start"], p["end"]) > 0:
                    cands[round(fit_in_pause(t0, p, body), 3)] = "moved into a pause"
            for s in segments:
                c_start = s["start"] - LEAD_BEFORE_SPEECH
                if abs(c_start - t0) <= W:
                    cands[round(c_start, 3)] = "placed just before a segment starts"
                c_end = s["end"] + AFTER_SPEECH
                if abs(c_end - t0) <= W:
                    cands[round(c_end, 3)] = "placed just after a segment ends"
            best = None
            for c, why in cands.items():
                if c < 0:
                    continue
                ov = speech_overlap(c, body, regions)
                emph = emphasis_overlap(c, body, segments)
                score = abs(c - t0) / W + 4.0 * (ov / body) + (5.0 if emph > 0 else 0.0)
                if best is None or score < best[0]:
                    best = (score, c, why, ov, emph)
            _, c, why, ov, emph = best
            frac = ov / body
            if frac > 0.20 or emph > 0:
                # look for the nearest safe moment anywhere, so the editor can retime the visual instead
                far = []
                for p in pauses:
                    cc = fit_in_pause(t0, p, body)
                    if speech_overlap(cc, body, regions) / body <= 0.20 and emphasis_overlap(cc, body, segments) == 0:
                        far.append(cc)
                for s in segments:
                    for cc in (s["start"] - LEAD_BEFORE_SPEECH, s["end"] + AFTER_SPEECH):
                        if cc >= 0 and speech_overlap(cc, body, regions) / body <= 0.20 and emphasis_overlap(cc, body, segments) == 0:
                            far.append(cc)
                hint = ""
                if far:
                    s_t = min(far, key=lambda x: abs(x - t0))
                    hint = f"; nearest safe moment is {s_t:.2f} s ({s_t - t0:+.2f} s), retime the visual to it if the picture allows"
                state = "over-speech"
                note = (f"no safe moment within {W:.2f} s; kept at {c:.2f} s and quietened "
                        f"({frac:.0%} of the effect overlaps speech{', on an emphasised line' if emph > 0 else ''}){hint}")
            else:
                state = "pause"
                for s in segments:
                    if -0.001 <= s["start"] - c <= 0.15:
                        state = "speech-start"
                    if 0 <= c - s["end"] <= 0.12:
                        state = "speech-edge"
                note = why + (f" (moved {c - t0:+.2f} s)" if abs(c - t0) > 0.005 else "")

        if etype == "ambience":
            # a bed lasts many seconds, so it is set against the typical voice level, not one loud word;
            # the mixer then ducks it further while the voice speaks
            voice_peak = vm["median_segment_peak_dbfs"]
        else:
            voice_peak = nearby_peak(c, dur, segments, vm["median_segment_peak_dbfs"], vm.get("peak_envelope"),
                                     vm["median_segment_peak_dbfs"])
        target = voice_peak - OFFSETS[cls] - (OVER_SPEECH_EXTRA_DB if state == "over-speech" else 0.0)
        gain = min(0.0, target - float(eff["peak_dbfs"]))
        ducking = {"pause": "none", "speech-start": "light -4", "speech-edge": "light -4",
                   "over-speech": "strong -8", "bed": "strong -6"}[state]
        cues.append({"scene_id": r["scene_id"], "event_id": r["event_id"], "visual_event": r["visual_event"],
                     "event_time_s": f"{t0:.3f}", "cue_time_s": f"{c:.3f}", "duration_s": f"{dur:.3f}",
                     "effect_file": fname, "fade_in_ms": eff["fade_in_ms"], "fade_out_ms": eff["fade_out_ms"],
                     "gain_db": f"{gain:.1f}", "nearby_voice_dbfs": f"{voice_peak:.1f}", "voice_state": state,
                     "ducking": ducking, "snap_note": note})
        if abs(c - t0) > 0.25:
            warnings.append(f"{r['event_id']}: cue moved {c - t0:+.2f} s from its visual event; check that it still feels in sync")
        if t0 > voice_dur + 1.0:
            warnings.append(f"{r['event_id']}: event time {t0:.1f} s is after the end of the narration ({voice_dur:.1f} s)")

    cues.sort(key=lambda x: float(x["cue_time_s"]))
    for i, q in enumerate(cues, 1):
        q["cue_id"] = f"C{i:02d}"
    for a, b in zip(cues, cues[1:]):
        if a["effect_file"] != "ambience-air.wav" and b["effect_file"] != "ambience-air.wav" and float(b["cue_time_s"]) - float(a["cue_time_s"]) < 0.15:
            warnings.append(f"{a['cue_id']} and {b['cue_id']} start less than 0.15 s apart; consider removing one")
    A.write_csv(args.out, COLUMNS, cues)

    states = {}
    for q in cues:
        states[q["voice_state"]] = states.get(q["voice_state"], 0) + 1
    print(f"{len(cues)} cues written to {args.out}")
    print("voice states:", states)
    print("gain range: %.1f to %.1f dB" % (min(float(q["gain_db"]) for q in cues), max(float(q["gain_db"]) for q in cues)))
    for w in warnings:
        print("warning:", w)


if __name__ == "__main__":
    main()
