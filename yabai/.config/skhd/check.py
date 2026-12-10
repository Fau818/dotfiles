#!/usr/bin/env python3
"""Check skhdrc before `skhd --reload`: over a single line it can't parse, skhd drops every hotkey.
Usage: check.py [file]   (default ~/.config/skhd/skhdrc)
Prints the hotkeys per mode and each problem; exits 1 if there is any.
It reads the file as skhd does, then the files it `.load`s. Each line must be:
  blank or a comment;
  a mode, `:: name [@] [: command]`, declared before a hotkey uses it;
  `.load "file"`;
  a hotkey, `[mode <] mods - key : command` (or `; mode` to enter one), bound once per mode,
  its command without `#` and passing `zsh -n`.
"""
import re, subprocess, sys, os

MODS = ["lctrl", "rctrl", "ctrl", "lshift", "rshift", "shift", "lalt", "ralt", "alt", "lcmd", "rcmd", "cmd", "fn", "hyper", "meh"]
LITERALS = ["return", "tab", "space", "backspace", "escape", "delete", "home", "end", "pageup", "pagedown", "insert",
            "left", "right", "up", "down", "sound_up", "sound_down", "mute", "play", "previous", "next", "rewind", "fast",
            "brightness_up", "brightness_down", "illumination_up", "illumination_down"] + [f"f{i}" for i in range(20, 0, -1)]
KEY = r"(?:" + "|".join(sorted(LITERALS, key=len, reverse=True)) + r"|0x[0-9A-Fa-f]{1,2}|[a-z0-9])"
MOD = r"(?:" + "|".join(MODS) + r")"
KEYSYM = rf"(?:{MOD}(?: \+ {MOD})* - {KEY}|{KEY})"
HOTKEY = re.compile(rf"^(?:(\w+) < )?({KEYSYM}) (:|;) (.+)$")
DECL = re.compile(r"^:: (\w+)( @)?(?: : (.+))?$")
LOAD = re.compile(r'^\.load "([^"]+)"$')

errors, modes, seen = [], {"default"}, {}

def norm(keysym):
    mods, _, key = keysym.rpartition(" - ")
    return (tuple(sorted(mods.split(" + "))) if mods else ()), key

def shell_ok(cmd):
    return subprocess.run(["zsh", "-n", "-c", cmd], capture_output=True).returncode == 0

def check(path):
    loads = []
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        line = raw.rstrip("\n")
        where = f"{os.path.basename(path)}:{n}"
        if not line.strip() or line.startswith("#"):
            continue
        if m := DECL.match(line):
            name, _, cmd = m.groups()
            if name in LITERALS: errors.append(f"{where}: mode name '{name}' is a key literal")
            if name in modes and name != "default": errors.append(f"{where}: duplicate declaration '{name}'")
            modes.add(name)
            if cmd and not shell_ok(cmd): errors.append(f"{where}: shell syntax: {cmd}")
        elif m := LOAD.match(line):
            loads.append(os.path.join(os.path.dirname(path), m.group(1)))
        elif m := HOTKEY.match(line):
            mode, keysym, op, rest = m.groups()
            mode = mode or "default"
            if mode not in modes: errors.append(f"{where}: undeclared mode '{mode}'")
            key = (mode, norm(keysym))
            if key in seen: errors.append(f"{where}: '{keysym}' in mode {mode} already bound at {seen[key]}")
            seen[key] = where
            if op == ";":
                if rest.strip() not in modes: errors.append(f"{where}: undeclared target mode '{rest.strip()}'")
            else:
                if "#" in rest: errors.append(f"{where}: '#' inside a command")
                if not shell_ok(rest): errors.append(f"{where}: shell syntax: {rest}")
        else:
            errors.append(f"{where}: not a valid line: {line}")
    for p in loads:  # skhd parses loads after the whole file
        if not os.path.exists(p): errors.append(f"{path}: load target missing: {p}")
        else: check(p)

assert not shell_ok("{ echo"), "zsh -n does not catch errors"
check(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/.config/skhd/skhdrc"))
counts = {}
for (mode, _), _w in seen.items(): counts[mode] = counts.get(mode, 0) + 1
print("modes:", sorted(modes), "| hotkeys per mode:", counts)
print("\n".join(errors) if errors else "OK: no problems found")
sys.exit(1 if errors else 0)
