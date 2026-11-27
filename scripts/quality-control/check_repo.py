#!/usr/bin/env python3
"""Public-safety scan for the repository. Run before every push to a public remote.

Looks for: secrets and tokens, private keys, personal absolute paths, personal e-mail addresses, files that are too
large, browser or other executables, raw media outside the allowed folders, and committed .env files.
Personal strings (a user name, an e-mail address) are never stored in this script; pass them with --forbid.

Exit code 0 when nothing is found, 1 otherwise.
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".hyperframes"}
TEXT_EXT = {".md", ".txt", ".json", ".csv", ".ps1", ".py", ".html", ".js", ".mjs", ".ts", ".css", ".yml", ".yaml", ".toml",
            ".gitignore", ".gitattributes", ".env", ".example", ".cfg", ".ini", ".sh", ".bat", ""}
BINARY_BAD = {".exe", ".dll", ".msi", ".bat", ".cmd", ".so", ".dylib", ".zip", ".7z", ".rar", ".iso", ".pak"}
MEDIA_EXT = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".mp3", ".wav", ".m4a", ".aac", ".flac", ".png", ".jpg", ".jpeg", ".gif"}
SECRET_PATTERNS = [
    (r"gh[pousr]_[A-Za-z0-9]{30,}", "GitHub token"),
    (r"github_pat_[A-Za-z0-9_]{30,}", "GitHub fine-grained token"),
    (r"AKIA[0-9A-Z]{16}", "AWS access key id"),
    (r"AIza[0-9A-Za-z_\-]{30,}", "Google API key"),
    (r"sk-[A-Za-z0-9]{32,}", "API secret key"),
    (r"xox[baprs]-[A-Za-z0-9-]{10,}", "Slack token"),
    (r"-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----", "private key"),
    (r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{20,}['\"]?", "key-like assignment"),
]
PATH_PATTERNS = [
    (r"[A-Za-z]:\\Users\\(?!<|%|\{|\$|YOUR|your|USER|user|Public|Default)[A-Za-z0-9._ -]+\\", "Windows user path"),
    (r"/Users/(?!<|\$|\{|YOUR|your|USER|user|Shared)[A-Za-z0-9._-]+/", "macOS user path"),
    (r"/home/(?!<|\$|\{|YOUR|your|USER|user)[A-Za-z0-9._-]+/", "Linux user path"),
]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
ALLOWED_EMAIL_DOMAINS = {"users.noreply.github.com", "example.com", "example.org", "isro.gov.in"}


def tracked_or_all(root):
    try:
        out = subprocess.run(["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard"],
                             capture_output=True, text=True, check=True).stdout.splitlines()
        return [root / f for f in out if (root / f).is_file()]
    except Exception:
        files = []
        for dp, dn, fn in os.walk(root):
            dn[:] = [d for d in dn if d not in SKIP_DIRS]
            files += [Path(dp) / f for f in fn]
        return files


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".")
    ap.add_argument("--forbid", default="", help="comma-separated personal strings that must not appear anywhere")
    ap.add_argument("--max-mb", type=float, default=25.0)
    ap.add_argument("--allow-media", default="samples/,assets/sfx/,assets/fonts/,documentation/images/", help="comma-separated folders where media files are allowed")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    forbid = [s.strip().lower() for s in args.forbid.split(",") if s.strip()]
    allow_media = [a.strip().replace("\\", "/") for a in args.allow_media.split(",") if a.strip()]
    findings = []

    files = tracked_or_all(root)
    for f in files:
        rel = f.relative_to(root).as_posix()
        if any(part in SKIP_DIRS for part in f.relative_to(root).parts):
            continue
        ext = f.suffix.lower()
        size = f.stat().st_size
        if size > args.max_mb * 1024 * 1024:
            findings.append((rel, f"file is {size / 1048576:.1f} MB (limit {args.max_mb} MB)"))
        if ext in BINARY_BAD:
            findings.append((rel, f"binary or archive type {ext}"))
        if f.name == ".env" or (f.name.startswith(".env.") and f.name != ".env.example"):
            findings.append((rel, "environment file"))
        if ext in MEDIA_EXT and not any(rel.startswith(a) for a in allow_media):
            findings.append((rel, f"media file outside the allowed folders {allow_media}"))
        if any(k in rel.lower() for k in forbid):
            findings.append((rel, "path contains a forbidden personal string"))
        if ext in TEXT_EXT and size < 5 * 1024 * 1024:
            try:
                text = f.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            low = text.lower()
            for pat, label in SECRET_PATTERNS:
                if re.search(pat, text):
                    findings.append((rel, f"possible {label}"))
            for pat, label in PATH_PATTERNS:
                m = re.search(pat, text)
                if m:
                    findings.append((rel, f"{label}: {m.group(0)}"))
            for m in EMAIL.finditer(text):
                dom = m.group(0).split("@")[1].lower()
                if dom not in ALLOWED_EMAIL_DOMAINS and not dom.endswith(".png") and "[at]" not in m.group(0):
                    findings.append((rel, f"e-mail address {m.group(0)}"))
            for s in forbid:
                if s in low:
                    findings.append((rel, f"contains forbidden personal string '{s}'"))
    seen = set()
    for rel, msg in findings:
        if (rel, msg) in seen:
            continue
        seen.add((rel, msg))
        print(f"FOUND {rel}: {msg}")
    print(f"{len(files)} file(s) scanned, {len(seen)} finding(s)")
    sys.exit(1 if seen else 0)


if __name__ == "__main__":
    main()
