#!/usr/bin/env python3
"""Report how the Silakka54's L1 (Space, or Shift when held) decided, from the key-timing logs that Hammerspoon's
user/keytiming.lua writes (~/Library/Logs/keytiming/<day>.log).

1. L1's Shifts: a Shift the firmware decided on comes with the letter it held back, a few ms apart.
   Each is put down to the rule that made it, with the L1 timing that implies:
   b: the letter came up first and L1 outlasted it by the linger time (the letter's down and up come flushed
      too): L1 let go after the letter by shift up - shift down + the linger;
   a: L1 still down at the chord term (the tapping term for h j k l), or the letter went down after it:
      L1 held at least shift up - shift down + that term.
2. Misfires: such a capital right after a letter, nothing between; corrected if a Backspace follows soon.
3. Misses: L1's space (its down and up flushed together) and a lowercase letter, soon Backspaced and typed again
   as that capital.
4. A summary: the counts, the implied times (min, median, max) and the letters; --list prints each misfire and
   miss with its local time.
The linger, chord and tapping terms are QMK settings 27, 25 and 7 in macos.json, beside this script.
Usage: keytiming.py [log ...] [--days N] [--list]
"""
import argparse
import datetime
import glob
import json
import os
import statistics

LOGS = os.path.expanduser("~/Library/Logs/keytiming")
HERE = os.path.dirname(os.path.abspath(__file__))

LETTERS = {0: "a", 1: "s", 2: "d", 3: "f", 4: "h", 5: "g", 6: "z", 7: "x", 8: "c", 9: "v", 11: "b", 12: "q",
           13: "w", 14: "e", 15: "r", 16: "y", 17: "t", 31: "o", 32: "u", 34: "i", 35: "p", 37: "l", 38: "j",
           40: "k", 45: "n", 46: "m"}
SPACE, BACKSPACE, LSHIFT = 49, 51, 56
MODIFIERS = {54, 55, 56, 57, 58, 59, 60, 61, 62, 63}  # their key codes: command, shift, caps lock, option, ...
SHIFT = 0x20000                         # CGEventFlags
HOTKEY = 0x40000 | 0x80000 | 0x100000   # control, option, command: a shortcut, not a capital
LSHIFT_DOWN = 0x2                       # the device flag for left shift
SAFE_LINGER = 50                        # space_key.h's DUAL_SAFE_LINGER, the least linger for h j k l
FLUSHED = 15.0     # ms: what the firmware sends at once arrives a few ms apart, well inside any finger's press
CORRECTED = 2000   # ms after a capital for a Backspace to count as correcting it
RETYPED = 3000     # ms after a miss's letter for the Backspaces and the capital


def terms():
    """The firmware's linger, chord and tapping terms, as the keyboard has them (0 means the default)."""
    settings = json.load(open(os.path.join(HERE, "macos.json"))).get("settings", {})
    return settings.get("27") or 50, settings.get("25") or 150, settings.get("7") or 200


def read(paths):
    """Each log's events in turn, as (ms, kind, key code, flags, sync), and the sync points, (ms, local time)."""
    events, syncs = [], []
    for path in paths:
        for line in open(path):
            parts = line.split()
            if parts and parts[0] == "@":
                syncs.append((float(parts[2]), datetime.datetime.fromisoformat(parts[1])))
            elif len(parts) == 4 and syncs:
                events.append((float(parts[0]), parts[1], int(parts[2]), int(parts[3], 16), len(syncs) - 1))
    return events, syncs


def find(events, i, test, within):
    """The first event after i, within `within` ms, that passes test."""
    t0 = events[i][0]
    for j in range(i + 1, len(events)):
        t = events[j][0]
        if t < t0 or t - t0 > within:  # past the window, or the clock started over at a restart
            return None
        if test(events[j]):
            return j
    return None


def is_key_down(event):
    return event[1] == "d" and event[2] not in MODIFIERS


def shift(events, i, j, last_key, linger, chord, tapping):
    """L1's Shift at i and its letter at j: the rule, the implied time, and whether it came right after a letter."""
    letter = LETTERS[events[j][2]]
    off = find(events, i, lambda e: e[1] == "f" and e[2] == LSHIFT and not e[3] & LSHIFT_DOWN, 10000)
    if off is None:
        return None
    up = find(events, j, lambda e: e[1] == "u" and e[2] == events[j][2], 10000)
    held = events[off][0] - events[i][0]
    hjkl = letter in "hjkl"
    if up is not None and events[up][0] - events[j][0] <= FLUSHED and events[up][0] <= events[off][0]:
        rule, implied = "b", held + (max(linger, SAFE_LINGER) if hjkl else linger)
    else:
        rule, implied = "a", held + (tapping if hjkl else chord)
    prev = events[last_key] if last_key is not None else None
    gap = events[i][0] - prev[0] if prev and prev[0] <= events[i][0] else None
    return {"at": i, "letter": letter, "rule": rule, "ms": implied, "gap": gap,
            "misfire": gap is not None and prev[2] in LETTERS and not prev[3] & HOTKEY,
            "corrected": find(events, j, lambda e: e[1] == "d" and e[2] == BACKSPACE, CORRECTED) is not None}


def retyped(events, k):
    """Whether the letter at k was soon Backspaced and typed again as a capital."""
    t0, backspaced = events[k][0], False
    for e in events[k + 1:]:
        if e[0] < t0 or e[0] - t0 > RETYPED:
            return False
        if not is_key_down(e):
            continue
        if e[2] == BACKSPACE:
            backspaced = True
        elif backspaced:
            return e[2] == events[k][2] and bool(e[3] & SHIFT)
    return False


def analyze(events, linger, chord, tapping):
    """L1's Shifts, its spaces (whether a key rolled in behind each) and the misses."""
    shifts, spaces, misses = [], [], []
    last_key = None
    for i, (t, kind, code, flags, _) in enumerate(events):
        if kind == "f" and code == LSHIFT and flags & LSHIFT_DOWN:
            j = find(events, i, is_key_down, FLUSHED)
            if j is not None and events[j][2] in LETTERS and events[j][3] & SHIFT and not events[j][3] & HOTKEY:
                found = shift(events, i, j, last_key, linger, chord, tapping)
                if found:
                    shifts.append(found)
        elif is_key_down(events[i]):
            if code == SPACE:
                up = find(events, i, lambda e: e[1] == "u" and e[2] == SPACE, FLUSHED)
                if up is not None:  # sent at once: L1's tap, at the moment it was let go
                    k = find(events, i, is_key_down, 10000)  # a key rolled in comes before or just after the up
                    rolled = k is not None and events[k][0] - events[up][0] <= FLUSHED
                    spaces.append(rolled)
                    if (k is not None and events[k][2] in LETTERS and not events[k][3] & (SHIFT | HOTKEY)
                            and retyped(events, k)):
                        misses.append({"at": k, "letter": LETTERS[events[k][2]], "rolled": rolled})
            last_key = i
    return shifts, spaces, misses


def local_time(events, syncs, i):
    ms, at = syncs[events[i][4]]
    return at - datetime.timedelta(milliseconds=ms - events[i][0])


def spread(values):
    if not values:
        return "-"
    return f"min {min(values):.0f}, median {statistics.median(values):.0f}, max {max(values):.0f} ms (n={len(values)})"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("logs", nargs="*", help="log files (default: all in ~/Library/Logs/keytiming)")
    parser.add_argument("--days", type=int, help="only the last N days' logs")
    parser.add_argument("--list", action="store_true", help="print each misfire and miss")
    args = parser.parse_args()
    paths = args.logs or sorted(glob.glob(os.path.join(LOGS, "*.log")))
    if args.days:
        paths = paths[-args.days:]
    events, syncs = read(paths)
    if not events:
        print("No events logged yet.")
        return
    linger, chord, tapping = terms()
    shifts, spaces, misses = analyze(events, linger, chord, tapping)
    capitals = [s for s in shifts if not s["misfire"]]
    misfires = [s for s in shifts if s["misfire"]]

    def rules(group):
        return ", ".join(f"rule {r} {sum(s['rule'] == r for s in group)}" for r in "ab")

    print(f"Logs: {len(paths)} file(s), {len(events)} events, "
          f"{local_time(events, syncs, 0):%m-%d %H:%M} to {local_time(events, syncs, len(events) - 1):%m-%d %H:%M}")
    print(f"Terms (macos.json): linger {linger} ms, chord term {chord} ms, tapping term {tapping} ms (h j k l)")
    print()
    print(f"L1 spaces: {len(spaces)}, a key rolled in behind {sum(spaces)}")
    print(f"L1 Shifts with a letter: {len(shifts)}")
    print(f"  after a space, a line or a symbol: {len(capitals)} ({rules(capitals)})")
    print(f"  right after a letter (misfire?):   {len(misfires)} ({rules(misfires)}), "
          f"corrected {sum(s['corrected'] for s in misfires)}")
    print(f"Misses, L1's space + a lowercase letter retyped as a capital: {len(misses)}, "
          f"rolled in {sum(m['rolled'] for m in misses)}")
    print()
    for rule, what in (("a", "L1 held at least"), ("b", "L1 let go after the letter by")):
        print(f"Rule {rule}, {what}:")
        print(f"  capitals  {spread([s['ms'] for s in capitals if s['rule'] == rule])}")
        print(f"  misfires? {spread([s['ms'] for s in misfires if s['rule'] == rule])}")
    letters = {}
    for s in misfires:
        letters[s["letter"]] = letters.get(s["letter"], 0) + 1
    print("Misfire letters:", ", ".join(f"{k} {v}" for k, v in sorted(letters.items(), key=lambda kv: -kv[1])) or "-")
    if args.list:
        print()
        for s in misfires:
            print(f"{local_time(events, syncs, s['at']):%m-%d %H:%M:%S}  {s['letter']}  misfire?  rule {s['rule']} "
                  f"{s['ms']:4.0f} ms  {s['gap']:6.0f} ms after the letter before"
                  + ("  corrected" if s["corrected"] else ""))
        for m in misses:
            print(f"{local_time(events, syncs, m['at']):%m-%d %H:%M:%S}  {m['letter']}  miss"
                  + ("  rolled in" if m["rolled"] else ""))


if __name__ == "__main__":
    main()
