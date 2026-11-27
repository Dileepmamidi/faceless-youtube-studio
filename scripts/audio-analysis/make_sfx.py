#!/usr/bin/env python3
"""Generate the studio's original sound-effect library with FFmpeg. No downloads, no third-party audio.

Every effect is synthesised, faded at both ends (no clicks), kept free of heavy bass, and normalised to a
common peak of -6 dBFS so that gain can be computed per file from its measured peak.
Writes the WAV files and assets/sfx/manifest.json (measured duration, peak, RMS, class and defaults).
"""
import argparse
import json
import math
import os
import sys
import tempfile
import wave
import array
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_lib"))
import audiolib as A  # noqa: E402

TARGET_PEAK = -6.0
SR = 48000

# name: (lavfi source, post filter chain, description, class, event types, fade_in_ms, fade_out_ms)
EFFECTS = {
    "whoosh-soft": ("anoisesrc=d=0.9:c=pink:r=48000:a=0.5:seed=7",
                    "highpass=f=250,lowpass=f=3200,afade=t=in:st=0:d=0.45:curve=qsin,afade=t=out:st=0.45:d=0.45:curve=esin",
                    "Soft airy whoosh for entrances", "functional", ["entrance", "transition"], 30, 200),
    "whoosh-short": ("anoisesrc=d=0.45:c=pink:r=48000:a=0.5:seed=7",
                     "highpass=f=300,lowpass=f=4000,afade=t=in:st=0:d=0.2:curve=qsin,afade=t=out:st=0.2:d=0.25:curve=esin",
                     "Short whoosh for exits and quick cuts", "functional", ["exit", "transition"], 20, 120),
    "click-soft": ("aevalsrc='0.8*sin(2*PI*1800*t)*exp(-t*170)':d=0.06:s=48000",
                   "afade=t=in:st=0:d=0.002,afade=t=out:st=0.03:d=0.03",
                   "Very short soft click", "decorative", ["ui"], 2, 15),
    "pop-soft": ("aevalsrc='sin(2*PI*(900*t-2500*t*t))*exp(-t*38)':d=0.14:s=48000",
                 "afade=t=in:st=0:d=0.003,afade=t=out:st=0.08:d=0.06",
                 "Rounded pop for items appearing", "functional", ["ui", "entrance"], 3, 40),
    "pin-drop": ("aevalsrc='0.7*sin(2*PI*1300*t)*exp(-t*28)+0.5*sin(2*PI*220*t)*exp(-t*45)':d=0.32:s=48000",
                 "highpass=f=120,afade=t=in:st=0:d=0.004,afade=t=out:st=0.18:d=0.14",
                 "Map pin: soft ping with a light body", "functional", ["map-pin"], 5, 120),
    "data-tick": ("aevalsrc='sin(2*PI*1000*t)*exp(-t*110)+gte(t,0.07)*sin(2*PI*1500*(t-0.07))*exp(-(t-0.07)*110)':d=0.2:s=48000",
                  "afade=t=in:st=0:d=0.002,afade=t=out:st=0.12:d=0.08",
                  "Two quick ticks for numbers and data", "functional", ["number"], 3, 40),
    "ui-blip": ("aevalsrc='lt(t,0.06)*sin(2*PI*880*t)*exp(-t*25)+gte(t,0.06)*sin(2*PI*1320*(t-0.06))*exp(-(t-0.06)*30)':d=0.22:s=48000",
                "afade=t=in:st=0:d=0.004,afade=t=out:st=0.12:d=0.1",
                "Two-note interface blip", "functional", ["ui"], 5, 60),
    "paper-slide": ("anoisesrc=d=0.35:c=white:r=48000:a=0.5:seed=7",
                    "highpass=f=1500,lowpass=f=6000,afade=t=in:st=0:d=0.1,afade=t=out:st=0.12:d=0.23",
                    "Paper or card sliding", "decorative", ["transition", "ui"], 40, 150),
    "impact-soft": ("aevalsrc='sin(2*PI*(160*t-140*t*t))*exp(-t*14)+0.4*sin(2*PI*420*t)*exp(-t*30)':d=0.5:s=48000",
                    "highpass=f=80,afade=t=in:st=0:d=0.004,afade=t=out:st=0.25:d=0.25",
                    "Soft low impact with a mid body (no deep bass)", "functional", ["impact"], 5, 150),
    "ambience-air": ("anoisesrc=d=8:c=brown:r=48000:a=0.6:seed=7",
                     "lowpass=f=900,highpass=f=60,afade=t=in:st=0:d=2,afade=t=out:st=6:d=2",
                     "Quiet room-air bed, 8 seconds", "ambience", ["ambience"], 800, 1200),
}

DEFAULTS = {"entrance": "whoosh-soft.wav", "exit": "whoosh-short.wav", "transition": "whoosh-short.wav",
            "number": "data-tick.wav", "map-pin": "pin-drop.wav", "ui": "ui-blip.wav",
            "impact": "impact-soft.wav", "ambience": "ambience-air.wav"}
OFFSETS_DB = {"functional": 12.0, "decorative": 18.0, "ambience": 20.0}


def synth(name, spec, outdir, tmp):
    src, post, *_ = spec
    raw = os.path.join(tmp, name + ".wav")
    chain = post
    A.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", src, "-af", chain,
           "-ac", "2", "-ar", str(SR), "-c:a", "pcm_s16le", raw])
    # measure peak and normalise to TARGET_PEAK
    _, out, _ = A.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", raw, "-f", "s16le", "-ac", "2", "-ar", str(SR), "-"])
    a = array.array("h")
    a.frombytes(out[: len(out) - (len(out) % 2)])
    peak = max(max(a), -min(a)) or 1
    k = (10 ** (TARGET_PEAK / 20.0)) * 32768.0 / peak
    scaled = array.array("h", (max(-32768, min(32767, int(round(x * k)))) for x in a))
    path = os.path.join(outdir, name + ".wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(scaled.tobytes())
    mono = A.decode_mono(path, SR)
    return path, len(mono) / SR, A.peak_dbfs(mono), A.rms_dbfs(mono)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="assets/sfx")
    args = ap.parse_args()
    A.need("ffmpeg")
    os.makedirs(args.out, exist_ok=True)
    manifest = {"version": 1, "normalised_peak_dbfs": TARGET_PEAK, "sample_rate_hz": SR,
                "license": "Original sounds generated by scripts/audio-analysis/make_sfx.py. Released under CC0 1.0 (public domain dedication).",
                "target_offset_db_under_nearby_voice_peak": OFFSETS_DB, "defaults": DEFAULTS, "effects": {}}
    with tempfile.TemporaryDirectory() as tmp:
        for name, spec in EFFECTS.items():
            _, _, desc, cls, types, fi, fo = spec
            path, dur, peak, rms = synth(name, spec, args.out, tmp)
            manifest["effects"][name + ".wav"] = {
                "class": cls, "event_types": types, "description": desc, "duration_s": round(dur, 3),
                "peak_dbfs": round(peak, 2), "rms_dbfs": round(rms, 2), "fade_in_ms": fi, "fade_out_ms": fo}
            print(f"{name + '.wav':20s} {dur:5.2f} s  peak {peak:6.2f} dBFS  rms {rms:6.2f} dBFS  [{cls}]")
    with open(os.path.join(args.out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
    print("wrote", os.path.join(args.out, "manifest.json"))


if __name__ == "__main__":
    main()
