#!/usr/bin/env python3
"""Print Codex's weekly usage and say whether another overnight pass may start.

Codex writes its rate-limit state into its session logs (~/.codex/sessions/**/rollout-*.jsonl)
after each turn. The weekly window is the one with window_minutes == 10080 (7 days).

Usage:
  python3 scripts/codex-weekly-usage.py                 # print the weekly % used
  python3 scripts/codex-weekly-usage.py --limit 70 --reserve 4

Exit codes:
  0  OK to start another pass (used + reserve < limit)
  2  stop: starting another pass could cross the limit
  3  stop: usage could not be read (fail safe: never run blind)
"""
import argparse
import glob
import json
import os
import sys
import time

WEEK_MINUTES = 10080


def latest_weekly(max_files: int = 20):
    files = sorted(glob.glob(os.path.expanduser("~/.codex/sessions/*/*/*/rollout-*.jsonl")),
                   key=os.path.getmtime, reverse=True)[:max_files]
    best = None  # (timestamp_of_file_mtime, used_percent, resets_at)
    for path in files:
        mtime = os.path.getmtime(path)
        with open(path, "rb") as fh:
            for raw in fh:
                if b'"rate_limits"' not in raw:
                    continue
                try:
                    limits = _find_rate_limits(json.loads(raw))
                except ValueError:
                    continue
                for window in (limits or {}).values():
                    if isinstance(window, dict) and window.get("window_minutes") == WEEK_MINUTES:
                        used = window.get("used_percent")
                        if isinstance(used, (int, float)):
                            # keep the LAST reading in the file: earlier lines can predate a weekly reset
                            best = (mtime, float(used), window.get("resets_at"))
        if best:
            return best  # newest file with a reading wins; later lines in it are newer
    return None


def _find_rate_limits(node):
    if isinstance(node, dict):
        if isinstance(node.get("rate_limits"), dict):
            return node["rate_limits"]
        for value in node.values():
            found = _find_rate_limits(value)
            if found:
                return found
    elif isinstance(node, list):
        for value in node:
            found = _find_rate_limits(value)
            if found:
                return found
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=float, default=70.0, help="weekly %% used that must never be crossed (70 = stop at 30%% left)")
    ap.add_argument("--reserve", type=float, default=5.0,
                    help="expected cost of one more pass in weekly %% (use the last pass's measured cost)")
    args = ap.parse_args()

    reading = latest_weekly()
    if not reading:
        print("weekly usage: UNKNOWN (no rate_limits found in ~/.codex/sessions) -> STOP")
        sys.exit(3)
    mtime, used, resets_at = reading
    age_min = (time.time() - mtime) / 60
    resets = time.strftime("%a %d %b %H:%M", time.localtime(resets_at)) if resets_at else "?"
    ok = used + args.reserve < args.limit
    print(f"weekly usage: {used:.1f}% (limit {args.limit:.0f}%, reserve {args.reserve:.1f}%, "
          f"reading {age_min:.0f} min old, resets {resets}) -> {'OK' if ok else 'STOP'}")
    sys.exit(0 if ok else 2)


if __name__ == "__main__":
    main()
