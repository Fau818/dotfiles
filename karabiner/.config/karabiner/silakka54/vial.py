#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["hidapi"]
# ///
"""Back up or restore the Silakka54's Vial keymap, tap dances, combos and QMK settings over raw HID, without the
Vial app.

Usage (opening the keyboard needs a shell outside Claude Code's sandbox):
  vial.py dump <file.json>    save the Vial definition, every layer's keycodes, the tap dances, the combos and the
                              QMK settings
  vial.py apply <file.json>   write a dump back (only what differs), then read it all back; fails on a difference
A tap dance is [on tap, on hold, on double tap, on tap then hold, tapping term], a combo [key, key, key, key, output]
(unused keys 0); a file without "tap_dances" or "combos" leaves them alone.

Files beside it:
  stock.json   the factory keymap and settings, as they came on 2026-11-30
  macos.json   the macOS layout drawn in ../TODO.md, with its tap-hold settings
"""
import json
import lzma
import struct
import sys

import hid

VID, PID = 0xFEED, 0x1212
WIDTH = {21: 4} | dict.fromkeys([2, 4, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 25, 27], 2)  # bytes; others 1


def open_raw():
    for d in hid.enumerate(VID, PID):
        if d["usage_page"] == 0xFF60 and d["usage"] == 0x61:
            h = hid.device()
            h.open_path(d["path"])
            return h
    sys.exit("Silakka54's raw HID interface not found")


def xfer(h, msg):
    h.write(b"\x00" + bytes(msg) + bytes(32 - len(msg)))
    reply = bytes(h.read(32, 1000))
    if len(reply) != 32:
        sys.exit(f"no reply to command {msg[:2]}")
    return reply


def uid(h):
    return xfer(h, [0xFE, 0x00])[4:12].hex()


def get_key(h, l, r, c):
    got = xfer(h, [0x04, l, r, c])
    return got[4] << 8 | got[5]


def get_setting(h, q):
    return int.from_bytes(xfer(h, [0xFE, 0x0A] + list(struct.pack("<H", q)))[1 : 1 + WIDTH.get(q, 1)], "little")


# Vial's dynamic entries, five 16-bit values each: {name: (its count's byte in the count reply, its get op)};
# the set op is the get op + 1.
ENTRIES = {"tap_dances": (0, 0x01), "combos": (1, 0x03)}


def get_entry(h, name, i):
    got = xfer(h, [0xFE, 0x0D, ENTRIES[name][1], i])
    if got[0] != 0:
        sys.exit(f"{name} {i}: the keyboard refused")
    return list(struct.unpack("<5H", got[1:11]))


def set_entry(h, name, i, entry):
    xfer(h, [0xFE, 0x0D, ENTRIES[name][1] + 1, i] + list(struct.pack("<5H", *entry)))


def setting_ids(h):
    ids = []
    while True:
        got = struct.unpack("<16H", xfer(h, [0xFE, 0x09] + list(struct.pack("<H", ids[-1] if ids else 0))))
        ids += [q for q in got if q != 0xFFFF]
        if 0xFFFF in got:
            return ids


def dump(h):
    size = struct.unpack("<I", xfer(h, [0xFE, 0x01])[:4])[0]
    blob = b""
    while len(blob) < size:
        blob += xfer(h, [0xFE, 0x02] + list(struct.pack("<I", len(blob) // 32)))
    definition = json.loads(lzma.decompress(blob[:size]))
    layers = xfer(h, [0x11])[1]
    rows, cols = definition["matrix"]["rows"], definition["matrix"]["cols"]
    keymap = [[[get_key(h, l, r, c) for c in range(cols)] for r in range(rows)] for l in range(layers)]
    counts = xfer(h, [0xFE, 0x0D, 0x00])
    entries = {name: [get_entry(h, name, i) for i in range(counts[at])] for name, (at, _) in ENTRIES.items()}
    settings = {str(q): get_setting(h, q) for q in setting_ids(h)}
    return {"uid": uid(h), "definition": definition, "keymap": keymap} | entries | {"settings": settings}


def apply(h, saved):
    if saved["uid"] != uid(h):
        sys.exit("this file was dumped from another keyboard")
    keys = [(l, r, c, k) for l, layer in enumerate(saved["keymap"]) for r, row in enumerate(layer) for c, k in enumerate(row)]
    entries = [(name, i, e) for name in ENTRIES for i, e in enumerate(saved.get(name, []))]
    settings = [(int(q), v) for q, v in saved.get("settings", {}).items()]
    changed = 0
    for l, r, c, k in keys:
        if get_key(h, l, r, c) != k:
            xfer(h, [0x05, l, r, c, k >> 8, k & 0xFF])
            changed += 1
    for name, i, e in entries:
        if get_entry(h, name, i) != e:
            set_entry(h, name, i, e)
            changed += 1
    for q, v in settings:
        if get_setting(h, q) != v:
            xfer(h, [0xFE, 0x0B] + list(struct.pack("<H", q)) + list(v.to_bytes(WIDTH.get(q, 1), "little")))
            changed += 1
    wrong = ([k[:3] for k in keys if get_key(h, *k[:3]) != k[3]]
             + [f"{name} {i}" for name, i, e in entries if get_entry(h, name, i) != e]
             + [q for q, v in settings if get_setting(h, q) != v])
    print(f"{changed} keys, tap dances, combos or settings written; {'all match' if not wrong else f'MISMATCH at {wrong}'}")
    if wrong:
        sys.exit(1)


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("dump", "apply"):
        sys.exit(__doc__)
    h = open_raw()
    try:
        if sys.argv[1] == "dump":
            with open(sys.argv[2], "w") as f:
                json.dump(dump(h), f, indent=1)
        else:
            with open(sys.argv[2]) as f:
                apply(h, json.load(f))
    finally:
        h.close()


if __name__ == "__main__":
    main()
