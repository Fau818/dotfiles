"""Render keymap.html beside this script: what each key does on the Silakka54 and the Magic Keyboard. The page is
also the claude.ai artifact https://claude.ai/artifact/EVDhm9Xv79zYhsPTtYenZm.

It reads each fact where it lives, so the page follows them:
  macos.json, the Silakka54's Vial dump: every layer's keys, the tap dance, the combo and the QMK settings;
  the firmware's keymap (firmware/keyboard/keymaps/phoenix): the LED's colors and the thumbs' fixed times;
  ../karabiner.json: the app launchers and each rule's tap time;
  Neru's config in force (`neru config dump`, so Neru must run): the keys that start its modes and those inside.
Written by hand below: what a keycode does beyond typing (the firmware's and Karabiner's part), the Karabiner rules
the boards show and the ones only the Reference does, the WINKEY keys (skhdrc), Neru's bindings in words, its recipes,
the F-keys' owners and the notes. Rendering prints any keycode, Karabiner rule, Neru binding, F-key or setting they
leave out.
The page calls the thumb keys L1-L3 and R1-R3 from the middle out. Views go by name (Base, SYM, fn, WINKEY, Apps),
each layer tagged with its Vial number, and every layer or mode wears its LED's color. Two switches at the top pick a
keyboard and a view, so one section shows at a time. A mode's board marks the key held for it and the keys that act
in it, in the mode's color, and dims the rest.
"""
import glob
import html
import json
import os
import re
import subprocess
import sys
from fnmatch import fnmatchcase

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "keymap.html")
PHOENIX = os.path.join(HERE, "firmware", "keyboard", "keymaps", "phoenix")
U, GAP = 58, 4  # one key unit and the gap inside it, in SVG units
esc = html.escape
PROBLEMS = []  # what the page doesn't describe, printed when it renders


# ─── Sources ────────────────────────────────────────────────
def read(*path):
    with open(os.path.join(*path)) as f:
        return f.read()


def define(name, source):
    """The number a #define gives name in one of the firmware keymap's files."""
    return int(re.search(rf"#\s*define {name} (\d+)", read(PHOENIX, source))[1])


def sec(ms):
    """Milliseconds in the page's unit: 150 -> "0.15 s"."""
    return f"{ms / 1000:g} s"


def kle_positions(rows):
    """Each matrix key (r, c) -> (x, y) in key units, read the way keyboard-layout-editor reads them."""
    pos, y = {}, 0.0
    for i, row in enumerate(rows):
        x = 0.0
        if i:
            y += 1
        for item in row:
            if isinstance(item, dict):
                x += item.get("x", 0)
                y += item.get("y", 0)
                continue
            r, c = map(int, item.split(","))
            pos[(r, c)] = (x, y)
            x += 1
    return pos


DUMP = json.loads(read(HERE, "macos.json"))
KEYMAP = DUMP["keymap"]  # [Vial layer][row][column]: rows 0-4 the left half, 5-9 the right, column 0 the outer one
POS = kle_positions(DUMP["definition"]["layouts"]["keymap"])  # the keys there are, where they're drawn
SETTINGS = {int(q): v for q, v in DUMP["settings"].items()}
TERM = SETTINGS[7]  # the tapping term: a thumb alone, a tap of the top-right key
TD_TERM = DUMP["tap_dances"][0][4]
HOLD_MS = define("LED_HOLD_MS", "led_mode.h")
FN_TAP_MS = define("KARABINER_ALONE_MS", "led_mode.h")
FN_LAYER = define("FN_LAYER", "layers.h")  # Vial's layer 2, the fn key's
MARKERS = {define(f"{n}_LAYER", "led_mode.h"): n for n in ("LOOK", "MOVE", "HYPER", "HHYPER")}  # empty, on with a mode
TESTS = sum(len(re.findall(r"^TEST_F", read(f), re.M))
            for f in glob.glob(os.path.join(HERE, "firmware", "tests", "*", "*.cpp")))
LED = {name: (int(v), note.strip()) for name, v, note in re.findall(  # {segment: (value, its color's name)}
    r"rgb_(\w+)\[\]\s*=\s*RGBLIGHT_LAYER_SEGMENTS\(\{0, 1, \d+, \d+, (\d+)\}\);\s*//\s*(.+)",
    read(PHOENIX, "keymap.c"))}

PROFILE = next(p for p in json.loads(read(HERE, "..", "karabiner.json"))["profiles"] if p.get("selected"))
RULES = PROFILE["complex_modifications"]["rules"]
MANIPULATORS = [m for rule in RULES for m in rule["manipulators"]]
ALONE_MS = PROFILE["complex_modifications"]["parameters"]["basic.to_if_alone_timeout_milliseconds"]


def karabiner(pattern):
    """The Karabiner manipulator whose description matches pattern (fnmatch)."""
    for m in MANIPULATORS:
        if fnmatchcase(m.get("description", ""), pattern):
            return m
    raise SystemExit(f"karabiner.json has no rule like {pattern!r}: update keymap_page.py")


def alone(pattern):
    """How long the matching Karabiner rule waits for a lone tap, as "0.125 s"."""
    return sec(karabiner(pattern).get("parameters", {}).get("basic.to_if_alone_timeout_milliseconds", ALONE_MS))


def launchers(mod):
    """Karabiner's app launchers under mod (right_command for HYPER, right_option for HHYPER, fn): [(key, app)]."""
    apps = []
    for m in MANIPULATORS:
        command = next((t["shell_command"] for t in m.get("to", []) if "shell_command" in t), "")
        app = re.match(r"open -a ((?:\\ |\S)+)", command)
        if app and mod in m["from"].get("modifiers", {}).get("mandatory", []):
            apps.append((m["from"]["key_code"], app[1].replace("\\ ", " ")))
    return apps


# ─── Keycodes ───────────────────────────────────────────────
BASIC = {0x00: ("KC_NO", ""), 0x01: ("KC_TRNS", "")}  # code: (QMK name, what it types or stands for)
BASIC |= {0x04 + i: (f"KC_{ch}", ch) for i, ch in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}
BASIC |= {0x1E + i: (f"KC_{ch}", ch) for i, ch in enumerate("1234567890")}
BASIC |= {0x3A + i: (f"KC_F{i + 1}", f"F{i + 1}") for i in range(12)}
BASIC |= {0x68 + i: (f"KC_F{i + 13}", f"F{i + 13}") for i in range(12)}
BASIC |= {code: (f"KC_{name}", ch) for code, name, ch in [
    (0x28, "ENT", "Enter"), (0x29, "ESC", "Esc"), (0x2A, "BSPC", "⌫"), (0x2B, "TAB", "Tab"), (0x2C, "SPC", "Space"),
    (0x2D, "MINS", "-"), (0x2E, "EQL", "="), (0x2F, "LBRC", "["), (0x30, "RBRC", "]"), (0x31, "BSLS", "\\"),
    (0x33, "SCLN", ";"), (0x34, "QUOT", "'"), (0x35, "GRV", "`"), (0x36, "COMM", ","), (0x37, "DOT", "."),
    (0x38, "SLSH", "/"), (0x39, "CAPS", "Caps"), (0x4F, "RGHT", "→"), (0x50, "LEFT", "←"), (0x51, "DOWN", "↓"),
    (0x52, "UP", "↑"), (0xE0, "LCTL", "⌃"), (0xE1, "LSFT", "⇧"), (0xE2, "LALT", "⌥"), (0xE3, "LGUI", "⌘"),
    (0xE4, "RCTL", "⌃"), (0xE5, "RSFT", "⇧"), (0xE6, "RALT", "⌥"), (0xE7, "RGUI", "⌘")]}
BASIC |= {code: (f"KC_{name}", ch) for code, name, ch in [  # the media keys of the fn layer
    (0xA8, "MUTE", "Mute"), (0xA9, "VOLU", "Vol+"), (0xAA, "VOLD", "Vol−"), (0xAB, "MNXT", "Next"), (0xAC, "MPRV", "Prev"),
    (0xAE, "MPLY", "Play")]}
CODE = {name: code for code, (name, _) in BASIC.items()}
SHIFTED = {code: (f"KC_{name}", ch) for code, name, ch in [  # Shift + code, by QMK's own name for it
    (0x1E, "EXLM", "!"), (0x1F, "AT", "@"), (0x20, "HASH", "#"), (0x21, "DLR", "$"), (0x22, "PERC", "%"),
    (0x23, "CIRC", "^"), (0x24, "AMPR", "&"), (0x25, "ASTR", "*"), (0x26, "LPRN", "("), (0x27, "RPRN", ")"),
    (0x2D, "UNDS", "_"), (0x2E, "PLUS", "+"), (0x2F, "LCBR", "{"), (0x30, "RCBR", "}"), (0x31, "PIPE", "|"),
    (0x33, "COLN", ":"), (0x34, "DQUO", '"'), (0x35, "TILD", "~"), (0x36, "LT", "<"), (0x37, "GT", ">"),
    (0x38, "QUES", "?")]}
MODS = [(0x01, "CTL", "⌃"), (0x04, "ALT", "⌥"), (0x02, "SFT", "⇧"), (0x08, "GUI", "⌘")]  # in macOS's order
RANGES = [(0x5220, 0x523F, "MO({})"), (0x5260, 0x527F, "TG({})"), (0x5280, 0x529F, "OSL({})"),
          (0x5700, 0x57FF, "TD({})"), (0x7E40, 0x7E5F, "QK_USER_{}")]
TRNS = 0x01


def decode(kc):
    """A QMK keycode as (its name, as Vial's Any key takes it; what it types or stands for)."""
    if kc <= 0xFF:
        return BASIC.get(kc, (f"0x{kc:02X}", ""))
    base, ch = BASIC.get(kc & 0xFF, (f"0x{kc & 0xFF:02X}", ""))
    mods, side = kc >> 8 & 0x0F, "R" if kc >> 8 & 0x10 else "L"
    if kc <= 0x1FFF:  # a key with modifiers
        if kc >> 8 == 0x02 and kc & 0xFF in SHIFTED:
            return SHIFTED[kc & 0xFF]
        name = base
        for bit, mod, _ in MODS:
            if mods & bit:
                name = f"{side}{mod}({name})"
        return name, "".join(sym for bit, _, sym in MODS if mods & bit) + ch
    if kc <= 0x3FFF:  # a modifier when held
        single = [mod for bit, mod, _ in MODS if bit == mods]
        return (f"{side}{single[0]}_T({base})" if single else f"MT(0x{kc >> 8 & 0x1F:02X}, {base})"), ch
    if kc <= 0x4FFF:  # a layer when held
        return f"LT({kc >> 8 & 0x0F}, {base})", ch
    if kc <= 0x51FF:  # a layer with modifiers, while held
        mods = "|".join(f"MOD_{'R' if kc & 0x10 else 'L'}{mod}" for bit, mod, _ in MODS if kc & bit)
        return f"LM({kc >> 5 & 0x0F}, {mods})", ""
    for low, high, form in RANGES:
        if low <= kc <= high:
            return form.format(kc - low), ""
    return f"0x{kc:04X}", ""


# ─── Legends ────────────────────────────────────────────────
# What a keycode does here beyond typing, the firmware's and Karabiner's part, by its QMK name: (legend, small
# legend, category, in words). The small legend is one short phrase that fits its key; the rest goes in words and
# notes. Categories: a layer's or mode's tone for the key that brings it (type, fn, look, move, app, hhyper), kara
# for Karabiner's taps and holds, mod, plain, free.
WHAT = {
    "KC_GRV": ("`", "hold: Look", "look", "` on a tap; held, WINKEY1 · Look, and WINKEY2 · Move with Shift"),
    "QK_USER_3": ("fn", "tap: sticky", "fn",
                  "fn while down (it sends F24, Karabiner's fn), with Layer 2 while held; a tap sticks fn for the next key, "
                  "for its apps"),
    "QK_USER_5": ("⇧", "", "mod", "left Shift, sent by our firmware so the LED sees it (tap dance 1's hold)"),
    "KC_CAPS": ("Esc", "hold: ⌃", "kara", "Esc on a tap; held, right ⌃: with a digit the plain F-key, with h j k l the "
                "arrows, with a tap of L2 Caps Lock (capitals)"),
    "KC_F23": ("⇧", "tap: input", "kara",
               "a lone tap switches the input source; held, ⇧"),
    "KC_LGUI": ("⌘", "", "mod", "⌘"),
    "KC_LALT": ("⌥", "tap: Tab", "kara", "⌥; a lone tap is Tab, and with Shift ⇧Tab"),
    "LGUI_T(KC_SPC)": ("Space", "hold: ⌘", "mod", "Space on a tap, ⌘ taken back first; ⌘ from the press, so a "
                       "click within the tapping term is a ⌘-click; held past it, every key pressed meanwhile gets "
                       "⌘ (QMK's own tap-hold)"),
    "TD(1)": ("⇧", "tap: ⌘Space", "mod", "left Shift while held; a tap is ⌘Space, Spotlight (tap dance 1)"),
    "QK_USER_2": ("Lock", "hold: SYM", "type", "SYM while held; a tap locks it, the next tap unlocks it"),
    "KC_F24": ("fn", "tap: sticky", "fn", "fn (it sends F24): held, fn; a tap sticks it for the next key, for its apps"),
    "KC_TAB": ("Tab", "hold: ⌥", "kara", "Tab on a tap; held, ⌥ (Karabiner), as on the Magic"),
    "KC_SPC": ("Space", "", "mod", "Space"),
    "KC_F20": ("Neru", "labels", "plain", "Neru's labels (F20; Neru's modes share it, told apart by modifiers)"),
    "LSFT(KC_F20)": ("Neru", "grid", "plain", "Neru's recursive grid (⇧F20)"),
    "LCTL(KC_F20)": ("Neru", "scroll", "plain", "Neru's scroll mode (⌃F20)"),
    "LGUI(KC_F20)": ("Neru", "vim", "plain", "Neru's vim mode (⌘F20)"),
    "LGUI(LSFT(KC_F20))": ("Neru", "nudge", "plain", "Neru's Nudge: h j k l move the pointer, Enter clicks (⌘⇧F20)"),
    "LSFT(LCTL(KC_F20))": ("Neru", "click", "plain", "a click where the pointer is, in a Neru mode or none (⌃⇧F20)"),
    "TD(0)": ("HYPER", "2×: HHYPER", "app",
              "HYPER, tapped or held; two quick taps, HHYPER; a tap while either is on, off (tap dance 0)"),
    "KC_BSPC": ("⌫", "", "mod", "⌫"),
    "LT(1, KC_ENT)": ("Enter", "hold: SYM", "type", "Enter on a tap; held, SYM"),
    "KC_NO": ("", "free", "free", "free: nothing yet"),
    "KC_ESC": ("⌃Space", "hold: Move", "move", "Esc, which Karabiner makes ⌃Space on a tap and WINKEY2 · Move held"),
    "KC_LCTL": ("⌃", "tap: ⌃Space", "kara", "left ⌃ held, and with 1–0 ⌃1–0; tapped alone, ⌃Space (Neovim's "
                "completion, as the Magic's esc); pressed while SYM is locked, it unlocks it and sends nothing"),
    "KC_F1": ("F1", "Bright−", "plain", "brightness −"),
    "KC_F2": ("F2", "Bright+", "plain", "brightness +"),
    "KC_F3": ("F3", "Vol−", "plain", "volume −, on this keyboard alone"),
    "KC_F4": ("F4", "Vol+", "plain", "volume +, on this keyboard alone"),
    "KC_F7": ("F7", "Prev", "plain", "previous track"),
    "KC_F8": ("F8", "Play", "plain", "play / pause"),
    "KC_F9": ("F9", "Next", "plain", "next track"),
    "KC_F10": ("F10", "Mute", "plain", "mute"),
    "KC_F11": ("F11", "Vol−", "plain", "volume −"),
    "KC_F12": ("F12", "Vol+", "plain", "volume +"),
    "QK_USER_0": ("HYPER", "", "app", "right ⌘, Karabiner's HYPER"),
    "QK_USER_1": ("HHYPER", "", "hhyper", "right ⌥, Karabiner's HHYPER"),
    "RCTL(KC_SPC)": ("⌃Space", "", "kara", "right ⌃Space, which Karabiner makes the input switch"),
}
NAMED = {(1, 0): "Under `", (2, 0): "Caps", (3, 0): "Bottom-left", (5, 0): "Top-right", (8, 0): "Bottom-right",
         (4, 3): "L3", (4, 4): "L2", (4, 5): "L1", (9, 5): "R1", (9, 4): "R2", (9, 3): "R3"}  # keys named by place
GRAVE, FN_KEY, CAPS, L1, L2, R1, R3 = (0, 0), (1, 0), (2, 0), (4, 5), (4, 4), (9, 5), (9, 3)
KEEP = set()  # keys left as on Layer 0 on purpose: none since 12-07, when , . took < >


def legend(kc, cat, shifted=False):
    """kc's legend on a board: (main, small, Shift's character, category); cat is a plain key's category, and
    shifted puts what Shift types in the key's corner."""
    if kc == TRNS:
        return "", "", "", "trns"
    name, char = decode(kc)
    main, sub, cat, _ = WHAT.get(name, (char, "", cat, ""))
    return main, sub, SHIFTED[kc][1] if shifted and kc in SHIFTED else "", cat


def does(kc):
    """What kc does, in words."""
    name, char = decode(kc)
    return WHAT[name][3] if name in WHAT else char


def layer2(r, c):
    """Layer 1's keycode at (r, c), and the Vial layer it's on."""
    return KEYMAP[1][r][c], 1


LAYER1 = {(r, c): legend(KEYMAP[0][r][c], "plain") for r, c in POS}
LAYER2 = {(r, c): legend(kc, "on", shifted=True)[:3] for r, c in POS for kc in [layer2(r, c)[0]] if kc != TRNS}
FN_ON = {rc: legend(KEYMAP[FN_LAYER][rc[0]][rc[1]], "on")[:3] for rc in POS if KEYMAP[FN_LAYER][rc[0]][rc[1]] != TRNS}
# Layer 1's board: its keys in its tone, the top-right key too, which locks the layer as on Layer 0; the left ⌃
# under caps is Karabiner's (a lone tap ⌃Space), so amber
LAYER2_ON = ({rc: (*v, "kara" if decode(layer2(*rc)[0])[0] == "KC_LCTL" else "on") for rc, v in LAYER2.items()}
             | {rc: (*LAYER1[rc][:3], "on") for rc in POS if rc not in LAYER2 and LAYER1[rc][3] == "type" and rc != R1})
FREE = {rc for rc in POS if rc not in LAYER2 and LAYER1[rc][3] == "plain" and LAYER1[rc][0].lower() not in KEEP}


def key_name(rc):
    """A key's name in the tables: by place for the thumbs and corners, else what it types on Layer 0."""
    return NAMED.get(rc) or LAYER1[rc][0] or f"row {rc[0]}, column {rc[1]}"


# ─── Modes ──────────────────────────────────────────────────
def mode_board(on, held, corner=None, free=(), apps=None, app_cat="app"):
    """A mode's legends over Layer 0's keys, for a board drawn in the mode's tone: held ({place: label, or (legend,
    label)}) solid in the tone; apps ({name: app}) in app_cat, the apps' green unless the tone is a green itself;
    on, by place ({place: (main, small, shifted)}) or by a Layer 0 key's name ({name: small}), in the tone; corner
    ({place: character}) in its corner, and what that character does on a key that does nothing itself; free keys
    marked; every other key dimmed."""
    corner, apps = corner or {}, apps or {}
    legends = {}
    for rc, (main, _, _, cat) in LAYER1.items():
        name = main.lower()
        if rc in held:
            legends[rc] = (*(held[rc] if isinstance(held[rc], tuple) else (main, held[rc])), "", "held")
        elif rc in on:
            legends[rc] = (*on[rc][:3], on[rc][3] if len(on[rc]) > 3 else "on")  # a key may bring its own color
        elif name in apps:
            legends[rc] = (main, apps[name], "", app_cat)
        elif name in on or rc in corner:
            ch = corner.get(rc, "")
            legends[rc] = (main, on.get(name) or on.get(ch, ""), ch, "on")
        elif rc in free:
            legends[rc] = (main, "free", "", "free")
        else:
            legends[rc] = (main, "", "", "dim")
    return legends


def winkey_corner(keys):
    """Layer 1's [ ] = in the corner of the keys that give them, where a WINKEY uses them."""
    return {rc: LAYER2[rc][0] for rc in LAYER2 if LAYER2[rc][0] in ("[", "]", "=") and LAYER2[rc][0] in keys}


SHORT = {"Google Chrome": "Chrome", "Visual Studio Code": "VS Code", "Downie 4": "Downie"}  # names that fit a key


def apps(mod):
    """{key: app} for Karabiner's launchers under mod, by names that fit a key."""
    return {key: SHORT.get(app, app) for key, app in launchers(mod)}


# ─── Taps and holds ─────────────────────────────────────────
R1_TERM = SETTINGS.get(25) or 300  # R1's own time alone: keymap.c's r1_alone_term(), Vial's Quick Tap Term


def alone_ms(pattern):
    """How long the matching Karabiner rule waits for a lone tap, in ms."""
    return karabiner(pattern).get("parameters", {}).get("basic.to_if_alone_timeout_milliseconds", ALONE_MS)


TIMED = [  # Layer 0's keys that tell a tap from a hold: (place, a tap, held, a tap's time in ms, who decides)
    (GRAVE, "`", "WINKEY1 · Look", alone_ms("~ := ~ and <WINKEY1>"), "Karabiner"),
    (FN_KEY, "fn for the next key, for its apps", "fn", alone_ms("Silakka54 <F24> := <FN> with sticky"), "Karabiner"),
    (CAPS, "Esc", "⌃", alone_ms("<CAPS_LOCK> := <ESC> and <R_CTRL>"), "Karabiner"),
    ((3, 0), "Spotlight", "⇧", DUMP["tap_dances"][1][4], "firmware (tap dance 1)"),
    ((4, 3), "Tab", "⌥", alone_ms("Silakka54 <L_OPTION> := *"), "Karabiner"),
    (L1, "Space", "⌘ (out at the press, for a click), and every key pressed meanwhile gets it", TERM,
     "firmware (QMK's own)"),
    (L2, "the input source", "⇧", alone_ms("Silakka54 <F23> := *"), "Karabiner"),
    (R1, "Enter", "SYM, at once with any key", R1_TERM, "firmware"),
    (R3, "HYPER; a second tap within it, HHYPER", "HYPER", TD_TERM, "firmware"),
    ((5, 0), "locks SYM", "SYM", TERM, "firmware"),
]


def timing_table():
    """Each key that tells a tap from a hold: what each does, a tap's time, and who decides."""
    return grid(["Key", "A tap", "Held", "A tap within", "Decided by"],
                [[esc(key_name(rc)), esc(tap), esc(held), f"{ms} ms", by] for rc, tap, held, ms, by in TIMED])


FN_OWN = {"1": "Bright−", "2": "Bright+", "3": "Vol−", "4": "Vol+", "h": "⌃H", "j": "⌃J", "k": "⌃K", "l": "⌃L",
          "`": "Move", "⌥": "⇧⌥", "space": "⌥Space", "z": "close cards"}  # Karabiner's part of fn; the media keys
# are Layer 2's; z closes every hs-notify popup (~/.config/hammerspoon/hs-notify.sh --clear)
FN_APPS, HYPER_APPS, HHYPER_APPS = apps("fn"), apps("right_command"), apps("right_option")
HYPER_ON = {"space": "play/pause", "enter": "play/pause", "return": "play/pause", "⌫": "⌘⌫",
            "3": "full shot", "4": "area shot", "5": "shot panel"}
HHYPER_ON = {"3": "copy full", "4": "copy area"}  # screenshots straight to the clipboard
CAPS_ON = ({"h": "←", "j": "↓", "k": "↑", "l": "→", "space": "input", "s": "kitty pane"}
           | {digit: f"F{n}" for n, digit in enumerate("1234567890", 1)})
LOOK = [("h j k l", "focus the window that way; in a stack, the previous or next one"),
        ("y u i o", "resize (← ↓ ↑ →)"),
        ("p / n", "previous / next window in the stack"), ("1–9, 0", "the Nth window in the stack; 0 the last"),
        ("[ / ]", "previous / next space"), ("r", "back to the last space"), (", / .", "previous / next display"),
        ("f (s too)", "float the window, centered while floating"), ("e", "zoom-parent"),
        ("z", "fill the screen past the padding, without macOS's own fullscreen; again, back to the layout"),
        ("t", "flip the split direction"),
        ("space", "cycle the size: centered 60% → centered 85% → full screen (a tiled window floats first)"),
        ("q / w", "left / right half (a tiled window floats first); again moves it on to the next display")]
MOVE = [("h j k l", "swap with the window that way"), ("y u i o", "stack onto the window that way"),
        ("Shift + h j k l", "warp: split into the window that way (Shift pressed once Move is on)"),
        ("p / n", "move the window up / down the stack"),
        ("1–9, 0", "move the window to place N in the stack; 0 the last place"),
        ("[ / ]", "send the window to the previous / next space, and follow it"),
        (", / .", "send the window to the previous / next display, and follow it"),
        ("c / d", "a new space on this display, taking the window there / destroy this space"),
        ("b / s / f", "space layout bsp / stack / float; pressed again, b and s swap bsp and stack, f goes back to bsp"),
        ("z / x / v", "rotate / mirror top-bottom / mirror left-right"), ("=", "balance all windows"),
        ("r", "restart yabai")]
# The same WINKEY keys on a board: {key: what it does}
LOOK_KEYS = {"h": "focus ←", "j": "focus ↓", "k": "focus ↑", "l": "focus →",
             "y": "size ←", "u": "size ↓", "i": "size ↑", "o": "size →", "p": "stack prev", "n": "stack next",
             "[": "space ←", "]": "space →", "r": "last space", ",": "display ←", ".": "display →",
             "f": "float", "s": "float", "e": "zoom", "z": "full screen", "t": "flip split", "space": "cycle size",
             "q": "left half", "w": "right half", "0": "stack last"} | {str(i): f"stack {i}" for i in range(1, 10)}
MOVE_KEYS = {"h": "swap ←", "j": "swap ↓", "k": "swap ↑", "l": "swap →",
             "y": "stack ←", "u": "stack ↓", "i": "stack ↑", "o": "stack →", "p": "move up", "n": "move down",
             "[": "space ←", "]": "space →", ",": "display ←", ".": "display →",  # the same places as Look's
             "c": "new space", "d": "del space", "b": "bsp", "s": "stack", "f": "float",
             "z": "rotate", "x": "mirror ↕", "v": "mirror ↔", "=": "balance", "r": "restart",
             "shift": "+ h j k l: warp", "0": "to last"} | {str(i): f"to slot {i}" for i in range(1, 10)}


# ─── Neru ───────────────────────────────────────────────────
# Neru, the mouse from the keyboard, as it runs: config.toml holds only the changes, so the page asks Neru for the
# config in force. [hotkeys] names the SYM keys that start a mode (matched to Vial layer 1 by keycode), each mode's
# table the keys inside it, a binding being a list of steps. A mode's keys are drawn on Base's, as Neru reads them
# once R1 is let go.
try:
    NERU = json.loads(subprocess.run(["neru", "config", "dump"], capture_output=True, text=True).stdout)
except json.JSONDecodeError:
    sys.exit("`neru config dump` gave no config: start Neru, and run this outside Claude Code's sandbox")
NERU_MODES = {"hints": "Labels", "recursive_grid": "Grid", "nudge": "Nudge", "scroll": "Scroll"}  # the modes drawn
NERU_STARTS = NERU_MODES | {"vim": "Vim"}  # the modes a SYM key starts
NERU_HOW = {"hints": "a label on everything you can click; type one and it's clicked",
            "recursive_grid": "the screen in 3×3 cells; a key picks one, which splits again",
            "nudge": "moves the pointer from where it is; a click closes it",
            "scroll": "scrolls what's under the pointer"}
NERU_TONE = "caps"  # coral, which no other board wears
NERU_SAYS = {  # a binding's step in words that fit its key
    "idle": "exit", "action backspace": "back", "action search_hints": "search", "action reset": "restart",
    "toggle-cursor-follow-selection": "ptr stays", "action left_click": "click", "action right_click": "right-click",
    "action middle_click": "middle", "action left_click --state down": "grab", "action left_click --state up": "drop",
    "action scroll_down": "down", "action scroll_up": "up", "action scroll_left": "left",
    "action scroll_right": "right", "action page_down": "½ page ↓", "action page_up": "½ page ↑",
    "action go_top": "top", "action go_bottom": "bottom", "action left_click,left_click": "double",
    "action move_mouse_relative --dx=-10 --dy=0": "← 10 px", "action move_mouse_relative --dx=0 --dy=10": "↓ 10 px",
    "action move_mouse_relative --dx=0 --dy=-10": "↑ 10 px", "action move_mouse_relative --dx=10 --dy=0": "→ 10 px"}
NERU_NAMES = {"Escape": "esc", "Backspace": "⌫", "Space": "space", "Return": "enter"}  # Neru's names, as Base's
NERU_UNDRAWN = {"Up", "Down", "Left", "Right",  # the arrows, caps + h j k l: in the notes
                "PageUp", "PageDown",  # no such key here; d and u do the same
                "Tab", "Shift+Tab"}  # L3's tap sends ⌥ before its Tab, and Neru keeps a lone ⌥ tap as a sticky ⌥
BASE_KEYS = {LAYER1[rc][0].lower(): LAYER1[rc][0] for rc in POS}  # Base's keys by the names mode boards take
CELLS = "↖ ↑ ↗ ← center → ↙ ↓ ↘".split()  # a 3×3 grid's cells, read across
MOD_BITS = {"ctrl": 0x01, "control": 0x01, "shift": 0x02, "alt": 0x04, "option": 0x04, "cmd": 0x08, "command": 0x08,
            "super": 0x08, "meta": 0x08, "primary": 0x08}  # QMK's modifier bits by Neru's names; Primary is ⌘ here
NERU_MODS = {"": 0, "Shift": 1, "Alt": 2, "Ctrl": 3}  # a key alone, with ⇧ held (drawn on L2), with ⌥ or ⌃ (notes)


def say(steps):
    """A binding's steps in words, as "click & exit" for a click that leaves the mode; None if a step has none. A step
    into another mode adds none: the notes say where a key leads."""
    words = [NERU_SAYS.get(step) for step in steps if not step.startswith("mode ")]
    return None if None in words else " & ".join(words)


def click(words):
    """A click's words without its exit: Enter's clicks leave Labels and Grid but not Scroll."""
    return words.removesuffix(" & exit")


def started(step):
    """The mode a step opens, as "nudge" for "mode nudge" and "recursive_grid" for "recursive_grid --action …"."""
    words = step.split()
    return words[1] if words[0] == "mode" and len(words) > 1 else words[0]


def neru_table(mode):
    """A Neru mode's settings: a declared mode's, or Neru's own."""
    return NERU["modes"][mode] if mode in NERU.get("modes", {}) else NERU[mode]


def neru_keys(mode):
    """A Neru mode's bindings in words, by Base's names for their keys: ({key: words} alone, with ⇧, with ⌥, with ⌃
    held). A key that starts another mode switches to it (the notes say so) and isn't drawn."""
    chords = ({}, {}, {}, {})
    for chord, steps in neru_table(mode)["hotkeys"].items():
        if chord in NERU_UNDRAWN or started(steps[0]) in NERU_STARTS:
            continue
        mods, _, key = chord.rpartition("+")
        key = NERU_NAMES.get(key, key.lower())
        twice = len(key) == 2 and key == key[0] * 2  # a key pressed twice, as gg
        key = key[0] if twice else key
        words = say(steps)
        if words and key in BASE_KEYS and mods in NERU_MODS:
            chords[NERU_MODS[mods]][key] = ("2×: " if twice else "") + words
        else:
            PROBLEMS.append(f"Neru's {mode} key {chord}: {' › '.join(steps)}")
    return chords


def sym_keys(chord):
    """The SYM keys that send a Neru chord, as Vial writes it ("Shift+F20" is LSFT(KC_F20))."""
    *mods, key = chord.lower().split("+")
    if f"KC_{key.upper()}" not in CODE or not set(mods) <= MOD_BITS.keys():
        return []
    kc = CODE[f"KC_{key.upper()}"] | sum({MOD_BITS[mod] for mod in mods}) << 8
    return [rc for rc in POS if KEYMAP[1][rc[0]][rc[1]] == kc]


NERU_KEYS = {mode: neru_keys(mode) for mode in [*NERU_MODES, *NERU.get("modes", {})]}  # Drag's too, for a recipe
NERU_SHIFT = {key: click(words) for key, words in NERU_KEYS["recursive_grid"][1].items()  # ⇧ + a key, alike in
              if click(NERU_KEYS["scroll"][1].get(key, "")) == click(words)}  # Grid and Scroll (Labels: the notes)
LABELS = NERU["hints"]["hint_characters"]
HELD = NERU["held_repeat"]
HELD_GLIDE = ("; held, it glides" + (f", up to {HELD['accel_max_multiplier']}× faster" if HELD["accel_enabled"]
                                        else "") if HELD["enabled"] else "")
MOS_NOTE = ("<li>Mos reverses Neru's scrolling as it does a mouse wheel's, so Neru's invert_scroll turns it back.</li>"
            if NERU["scroll"]["invert_scroll"] else "")
GRID = NERU["recursive_grid"]
NERU_OWN = {"hints": dict.fromkeys(NERU["hints"]["hint_characters"].lower(), "label"),  # what a mode reads as input
            "recursive_grid": dict(zip(GRID["keys"].lower(), CELLS)), "nudge": {}, "drag": {}, "scroll": {}}
if (GRID["grid_cols"], GRID["grid_rows"]) != (3, 3):
    PROBLEMS.append(f"Neru's grid of {GRID['grid_cols']}×{GRID['grid_rows']} cells, drawn as 3×3")
NUDGE = re.search(r"--dy=-(\d+)", " ".join(NERU["hints"]["hotkeys"].get("Up", [])))  # an arrow's step, in px
NERU_START, NERU_DIRECT = {}, {}  # {SYM key: the mode it starts}, {SYM key: what it does with no mode}
for chord, steps in NERU["hotkeys"].items():
    if started(steps[0]) in NERU_STARTS and sym_keys(chord):  # a mode, perhaps with flags
        NERU_START |= dict.fromkeys(sym_keys(chord), started(steps[0]))
    elif say(steps) and sym_keys(chord):  # an action at the pointer, as a click
        NERU_DIRECT |= dict.fromkeys(sym_keys(chord), say(steps))
    else:
        PROBLEMS.append(f"Neru's hotkey {chord} ({' › '.join(steps)}), which no SYM key starts")
PROBLEMS.extend(f"Neru's {name}, which no SYM key starts" for mode, name in NERU_STARTS.items()
                if mode not in NERU_START.values())


def start_key(mode):
    """The Base name of the SYM key that starts a Neru mode, or "?"."""
    return next((LAYER1[rc][0] for rc, started in NERU_START.items() if started == mode), "?")


def neru_mode(mode):
    """A Neru mode's heading and board, in Neru's tone: the keys it reads as input, its bindings, and on L2 its own
    ⇧ chords (the Clicks board has those of every mode)."""
    alone, shifted, *_ = NERU_KEYS[mode]  # ⌥ and ⌃ chords: the notes
    own = [f"{key.upper()}: {words}" for key, words in shifted.items() if key not in NERU_SHIFT]
    on = NERU_OWN[mode] | alone | ({L2: ("⇧", "+ " + ", ".join(own), "")} if own else {})
    board = silakka_svg(mode_board(on, {}), f"Silakka54, Neru's {NERU_MODES[mode]}")
    return (f'<h3 class="mode"><i class="dot {NERU_TONE}"></i>{NERU_MODES[mode]}<span class="how">'
            f'{esc(NERU_HOW[mode])}</span></h3>\n  <div class="board tone-{NERU_TONE}">{board}</div>\n  ')


# Recipes: (what it does, the mode, each press after the mode's start). A press is a Neru chord, a tuple of chords
# that do the same either way, or a stand-in from STAND_INS.
RECIPES = [
    ("Click", "hints", ["label"]),
    ("Right-click", "hints", ["label ⇧"]),
    ("Click a spot", "recursive_grid", ["cells", "Return", "Escape"]),
    ("Fine-tune a click", "nudge", [("h", "j", "k", "l"), "Return"]),
    ("Double-click", "nudge", ["Alt+Return"]),
    ("Scroll", "scroll", [("j", "k"), "Escape"]),
    ("Drag", "nudge", ["Ctrl+Return", ("h", "j", "k", "l"), ("Ctrl+Return", "Return")]),
    ("Click by name", "hints", ["/", "name", "search Return"]),
]
STAND_INS = {"label": ("label", "as shown", "stand"), "cells": ("cells", "up to 3 keys", "stand"),
             "name": ("name", "typed", "stand"),
             "label ⇧": ("label", "⇧ on the last key", "stand"),  # hints.select_with: shift right-clicks
             "search Return": ("Enter", "click it", "")}  # in a search, Enter acts on the best match


def chip(main, small, tone=NERU_TONE, kind=""):
    """One key as the boards draw it, in tone's color or, given none, plain: kind held (solid), stand (dashed: a
    stand-in for keys), free (dotted) or none."""
    return (f'<span class="chip {f"tone-{tone}" if tone else "plain"}{f" {kind}" if kind else ""}">'
            f'{esc(main)}<small>{esc(small)}</small></span>')


def press(mode, chord):
    """A press inside a Neru mode as chips (a stand-in, a key, or a modifier held + a key, with the config's words),
    and the mode Neru is in after it."""
    if chord in STAND_INS:
        return chip(*STAND_INS[chord][:2], kind=STAND_INS[chord][2]), mode
    mods, _, key = chord.rpartition("+")
    key = NERU_NAMES.get(key, key.lower())
    words = (NERU_OWN[mode] | NERU_KEYS[mode][0]) if not mods else NERU_KEYS[mode][NERU_MODS[mods]]
    if key not in words:
        PROBLEMS.append(f"the Neru recipe's {chord}, which {mode} doesn't bind")
    held = {"Shift": chip("⇧", "hold", kind="held"), "Alt": chip("⌥", "hold L3", kind="held"),
            "Ctrl": chip("⌃", "hold caps", kind="held")}.get(mods)
    steps = neru_table(mode)["hotkeys"].get(chord, [])
    after = next((started(step) for step in steps if step.startswith("mode ")), mode)
    return (held + " + " if held else "") + chip(BASE_KEYS.get(key, key), words.get(key, "?")), after


def recipe(name, mode, presses):
    """A recipe's row: its name, then R1 + the mode's start key, then each press, read in the mode the one before
    left Neru in (a tuple's first chord leads)."""
    steps = [chip("R1", "hold", "type", "held") + " + " + chip(start_key(mode), NERU_STARTS[mode].lower(), "type")]
    for p in presses:
        drawn = [press(mode, chord) for chord in (p if isinstance(p, tuple) else (p,))]
        steps.append(" / ".join(html for html, _ in drawn))
        mode = drawn[0][1]
    return f'<b>{esc(name)}</b><div class="steps">{" › ".join(steps)}</div>'


# ─── Colors ─────────────────────────────────────────────────
# Each layer or mode wears its LED's color (keymap.c's rgb_* segments) in the palette the user picked, the Fingering
# view's: a deep fill under a bright edge in the dark theme, a pale fill under a strong edge in the light one.
# Karabiner's own taps and holds take amber, a hue the LED never shows. A key wears the color of the layer it brings,
# and a mode's board draws the keys that act in it in the mode's color.
TONES = {  # {tone: (dark edge, dark fill, light edge, light fill)}
    "type": ("#b39cf5", "#2c2443", "#6b46c1", "#ece6fb"),  # violet; the thumbs'
    "fn": ("#f28aa8", "#3f1d29", "#c2416b", "#fde2e9"),  # pink; the pinkies'
    "look": ("#7fb0f0", "#182a44", "#2b6cb0", "#dde9fb"),  # sky blue; the index fingers'
    "move": ("#668af9", "#1c254d", "#2f4bc3", "#d7e2ff"),  # deep blue
    "app": ("#6fd3a0", "#16342a", "#2f855a", "#dcf3e4"),  # green; the middle fingers'
    "hhyper": ("#bae178", "#253011", "#62891b", "#e5f0d8"),  # light green
    "kara": ("#e9c46a", "#3a2e12", "#a16207", "#fbefcc"),  # amber; the ring fingers'
    "caps": ("#f87962", "#42211b", "#c43922", "#ffe4dd"),  # red
}


def tone_vars(dark):
    """Each tone's edge and fill."""
    return "\n".join(f"  --{t}: {edge}; --{t}-bg: {fill};"
                     for t, four in TONES.items() for edge, fill in [four[:2] if dark else four[2:]])


TONE_CSS = "\n".join(
    f".k.{t} rect {{ fill: var(--{t}-bg); stroke: var(--{t}); }}\n.k.{t} .s {{ fill: var(--{t}); }}\n"
    f".legend i.{t} {{ background: var(--{t}-bg); border-color: var(--{t}); }}\n"
    f".dot.{t} {{ background: var(--{t}); box-shadow: 0 0 0 3px var(--{t}-bg); }}\n"
    f".tone-{t} {{ --on-bg: var(--{t}-bg); --on-edge: var(--{t}); }}" for t in TONES)
DARK = f"""--bg: #15171c; --panel: #1c1f26; --fg: #e6e8ee; --muted: #9aa1ae; --line: #2e323c; --mod: #2d323d; --link: #79a8f0;
  --plain-bg: #252933; --plain-edge: #3a3f4b; --plain-ink: #c5cad3;
  --dim-bg: #1f222a; --dim-edge: #2e323c; --dim-ink: #6b7280;
{tone_vars(True)}
  color-scheme: dark;"""


# ─── Fingering ──────────────────────────────────────────────
# One finger per column, the outer two the pinky and the inner two the index; thumbs below
FINGER_TONES = [("fn", "Pinky"), ("kara", "Ring"), ("app", "Middle"), ("look", "Index"), ("type", "Thumb")]  # the palette
COLUMN_FINGER = ["fn", "fn", "kara", "app", "look", "look"]  # matrix column 0 is the outer one
HOME = {(2, 1), (2, 2), (2, 3), (2, 4), (7, 1), (7, 2), (7, 3), (7, 4)}  # A S D F and J K L ;
FINGERS = {rc: (LAYER1[rc][0], "home" if rc in HOME else "", "", "type" if rc[0] in (4, 9) else COLUMN_FINGER[rc[1]])
           for rc in LAYER1}
FINGER_LEGEND = "".join(f'<span><i class="{t}"></i>{name}</span>' for t, name in FINGER_TONES)


# ─── Magic Keyboard ─────────────────────────────────────────
# US ANSI with Touch ID: rows of (main, sub, category, width), the F-row half height
M = lambda s, w=1: (s, "", "plain", w)  # noqa: E731
MAGIC = [
    [("esc", "hold: Move", "move", 1.5)] + [(f"F{i}", s, "plain", 1) for i, s in enumerate(
        ["Bright−", "Bright+", "Mission", "Spotlight", "Dictation", "", "Prev", "Play", "Next", "Mute", "Vol−", "Vol+"], 1)]
    + [("Touch ID", "lock", "kara", 1)],
    [("`", "hold: Look", "look", 1)] + [M(c) for c in "1234567890-="] + [("⌫", "", "mod", 1.5)],
    [("tab", "hold: ⌥", "kara", 1.5)] + [M(c) for c in "QWERTYUIOP[]"] + [M("\\")],
    [("caps", "Esc · hold: ⌃", "kara", 1.75)] + [M(c) for c in "ASDFGHJKL;'"]
    + [("return", "", "mod", 1.75)],
    [("shift", "", "mod", 2.25)] + [M(c) for c in "ZXCVBNM,./"] + [("shift", "", "mod", 2.25)],
    [("fn", "tap: sticky", "fn", 1), ("⌃", "tap: input", "kara", 1), ("⌥", "", "mod", 1),
     ("⌘", "", "mod", 1.25), ("", "", "mod", 5), ("⌘", "HYPER", "app", 1.25),
     ("⌥", "HHYPER", "hhyper", 1), ("←", "", "mod", 1), ("↑↓", "", "mod", 1), ("→", "", "mod", 1)],
]
M_ESC, M_GRAVE, M_CAPS, M_FN, M_RCMD, M_ROPT = (0, 0), (1, 0), (3, 0), (5, 0), (5, 5), (5, 6)  # (row, index) in MAGIC


# ─── Drawing ────────────────────────────────────────────────
def em(text):
    """A small legend's rough width in em, to size it to its key."""
    return sum(0.3 if c in " .,:;'|!iIl1·" else 0.9 if c in "WMmw⌘⇧⌥⌃⌫" else 0.68 if c.isupper() or not c.isascii()
               else 0.56 for c in text)


def key_svg(x, y, w, h, main, sub, shifted, cat, tip=""):
    """One key: main in the middle, sub under it on one line, shifted in a corner, tip on hover. The small legend's
    size fits it to the key; under 8 px, or on two lines, it's a problem the render prints, as the text wants
    shortening."""
    px, py, pw, ph = x * U + GAP / 2, y * U + GAP / 2, w * U - GAP, h * U - GAP
    cx = px + pw / 2
    size = 17 if len(main) <= 2 else 14 if len(main) <= 4 else 11.5
    sub_size = min(9.5, int((pw - 4) / max(em(sub), 1) * 2) / 2)
    if sub_size < 8 or "\n" in sub:
        PROBLEMS.append(f"{sub!r}, too long for its key")

    def text(cls, ty, s, font):
        return f'<text class="{cls}" x="{cx:.1f}" y="{ty:.1f}" font-size="{font}">{html.escape(s)}</text>'

    out = [f'<g class="k {cat}">' + (f"<title>{html.escape(tip)}</title>" if tip else "")
           + f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="7"/>']
    if h < 0.8:  # a half-height key: the main legend, and the small one under it
        size = min(size, 12 if len(main) < 7 else 10)
        out += [text("m", py + ph * 0.42, main, size - 1), text("s", py + ph * 0.82, sub, sub_size)] if sub else [
            text("m", py + ph * 0.62, main, size)]
    else:
        if main:
            low = shifted and 8 + em(shifted) * 11 > (pw - em(main) * size) / 2  # lower, or the corner would touch it
            out.append(text("m", py + ph * (0.46 if sub and not low else 0.58), main, size))
        if sub:
            out.append(text("s", py + ph * 0.8, sub, sub_size))
        if shifted:
            out.append(f'<text class="sh" x="{px + 8:.1f}" y="{py + 15:.1f}">{html.escape(shifted)}</text>')
    out.append("</g>")
    return "".join(out)


def silakka_svg(legends, label):
    keys = [key_svg(x, y, 1, 1, *legends[rc]) for rc, (x, y) in POS.items()]
    w = max(x for x, _ in POS.values()) + 1
    h = max(y for _, y in POS.values()) + 1
    return (f'<svg viewBox="0 0 {w * U:.0f} {h * U:.0f}" role="img" aria-label="{label}">'
            + "".join(keys) + "</svg>")


def magic_svg(on=None, held=None, label="Magic Keyboard", apps=None, app_cat="app"):
    """The Magic Keyboard; given on ({key name: what it does}), a mode's board: held ({(row, index): label}) solid in
    the active color, apps ({key name: app}) in the apps' color, the keys in on in the active color, the rest
    dimmed."""
    keys, y, apps = [], 0.0, apps or {}
    for i, row in enumerate(MAGIC):
        h = 0.6 if i == 0 else 1
        x = 0.0
        for j, (main, sub, cat, w) in enumerate(row):
            if on is not None:
                name = main.lower() or "space"
                sub, cat = ((held[(i, j)], "held") if (i, j) in held else (apps[name], app_cat) if name in apps
                            else (on[name], "on") if name in on else ("", "dim"))
            keys.append(key_svg(x, y, w, h, main, sub, "", cat))
            x += w
        y += h
    return (f'<svg viewBox="0 0 {14.5 * U:.0f} {y * U:.0f}" role="img" aria-label="{label}">'
            + "".join(keys) + "</svg>")


def chips(*marks, tone=None):
    """A key to a board's colors: marks ((class, words), ...); with a tone, on and held show the tone's."""
    return (f'<div class="legend{f" tone-{tone}" if tone else ""}">'
            + "".join(f'<span><i class="{c}"></i>{t}</span>' for c, t in marks) + "</div>")


def table(rows):
    body = "".join(f"<tr><th>{html.escape(k)}</th><td>{html.escape(v)}</td></tr>" for k, v in rows)
    return f"<table>{body}</table>"


# ─── Reference ──────────────────────────────────────────────
def grid(head, rows):
    """A table with a header row; a row is a list of HTML cells, the first one a header."""
    top = "".join(f"<th>{h}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<th>{c}</th>" if i == 0 else f"<td>{c}</td>" for i, c in enumerate(row)) + "</tr>"
                   for row in rows)
    return f'<div class="scroll"><table class="ref"><thead><tr>{top}</tr></thead><tbody>{body}</tbody></table></div>'


def code(kc):
    """kc's QMK name, as Vial's Any key takes it."""
    return f"<code>{esc(decode(kc)[0])}</code>"


def at(kc, layer=0):
    """The name of the key holding kc on a Vial layer, or kc's QMK name."""
    return next((key_name(rc) for rc in POS if KEYMAP[layer][rc[0]][rc[1]] == kc), decode(kc)[0])


def keys(ways, tone="", kind=""):
    """Ways to press something, as chips: the ways joined by "or", a way's keys by "+", and a list of keys, any of
    which does, by "/". A key is (legend, small, tone, kind); tone and kind stand in for those it leaves out."""
    def one(key):
        if isinstance(key, list):
            return " / ".join(map(one, key))
        main, small, *own = key
        return chip(main, small, *(own + [tone, kind][len(own):]))
    return " or ".join(" + ".join(map(one, way)) for way in ways)


MARKER_NAMES = {"LOOK": "WINKEY1 · Look", "MOVE": "WINKEY2 · Move", "HYPER": "HYPER", "HHYPER": "HHYPER"}
MARKER_KEYS = {"LOOK": [[("`", "hold")]], "MOVE": [[("⇧", "hold"), ("`", "hold")]], "HYPER": [[("R3", "tap")]],
               "HHYPER": [[("R3", "2× tap")]]}  # the main way to each; their views give the others
LAYER_TONES = {1: "type", FN_LAYER: "fn"} | {n: name.lower().replace("hyper", "app").replace("happ", "hhyper")
                                             for n, name in MARKERS.items()}  # each layer's LED color
LAYER_ROLES = {0: ("Base", []), 1: ("SYM", [[("R1", "hold")], [("Lock", "tap")]]), FN_LAYER: ("fn", [[("fn", "hold")]]),
               **{n: (MARKER_NAMES[name], MARKER_KEYS[name]) for n, name in MARKERS.items()}}  # (name, keys for it)


def layer_cards():
    """A card per Vial layer in its LED's color: its name, its number and the keys that bring it; the empty ones
    the firmware turns on for the LED say so, and the spare ones share a card."""
    cards, spare = [], []
    for n, layer in enumerate(KEYMAP):
        used = sum(layer[r][c] != TRNS for r, c in POS)
        if n not in LAYER_ROLES:
            if used:
                PROBLEMS.append(f"Vial layer {n}, which has {used} keys")
            else:
                spare.append(n)
            continue
        name, ways = LAYER_ROLES[n]
        tone = LAYER_TONES.get(n, "")
        dot = f'<i class="dot {tone}"></i>' if tone else ""
        cards.append(f'<div class="card{f" tone-{tone}" if tone else ""}"><div class="head"><b>{dot}{esc(name)}</b>'
                     f'<span class="tag">Layer {n}</span></div><div class="steps">{keys(ways, tone, "held") or "always"}'
                     f'</div>{"" if used else "<small>LED only</small>"}</div>')
    if spare:
        run = len(spare) > 1 and spare == list(range(spare[0], spare[-1] + 1))
        span = f"s {spare[0]}–{spare[-1]}" if run else f"{'s' if len(spare) > 1 else ''} {', '.join(map(str, spare))}"
        cards.append(f'<div class="card spare"><div class="head"><b>Spare</b><span class="tag">Layer{span}</span></div></div>')
    return "".join(cards)


TRIGGERS = {rc: cat for rc, (*_, cat) in LAYER1.items() if cat in LAYER_TONES.values()} | {CAPS: "kara"}  # the keys
# that bring a layer or a mode, by its color; caps held brings its own keys (Apps)


def every_key():
    """Every key at once: Base's legends, SYM's in the corner, fn's under them in fn's color, and the keys that
    bring a layer or a mode solid in its color. A key's title says what it does on each, with the QMK names Vial's
    Any key takes."""
    legends = {}
    for (r, c), (main, sub, _, cat) in LAYER1.items():
        sym, fn = LAYER2.get((r, c), ("",))[0], FN_ON.get((r, c), ("",))[0]
        if fn and sub and cat != "free":
            PROBLEMS.append(f"{key_name((r, c))}'s {sub!r}, which fn's {fn!r} covers on Every key")
        tip = [f"{name}: {does(kc)} · {decode(kc)[0]}" for name, kc in
               (("Base", KEYMAP[0][r][c]), ("SYM", KEYMAP[1][r][c]), ("fn", KEYMAP[FN_LAYER][r][c])) if kc != TRNS]
        tip += ["SYM: free"] if (r, c) in FREE else []
        tone = TRIGGERS.get((r, c))
        legends[(r, c)] = (main, fn or sub, sym, f"held tone-{tone}" if tone else "fn" if fn else cat, "\n".join(tip))
    return legends


def dance_table():
    """Tap dance 0's four ends: what each sends, and what Karabiner makes of it."""
    tap, hold, double, tap_hold, term = DUMP["tap_dances"][0]
    then = {("QK_USER_0", True): "HYPER on for the next key, or off when HYPER or HHYPER is on",
            ("QK_USER_0", False): "HYPER while held",
            ("QK_USER_1", True): "HHYPER on for the next key; with HYPER on, a switch to HHYPER; with HHYPER on, off",
            ("QK_USER_1", False): "HHYPER while held"}
    rows = []
    for you, slot, kc, tapped in [("Tap", "On tap", tap, True), (f"Hold past {sec(term)}", "On hold", hold, False),
                                  ("Two taps", "On double tap", double, True),
                                  (f"Tap, then hold past {sec(term)}", "On tap + hold", tap_hold, False)]:
        rows.append([esc(you), f'{esc(does(kc))} <span class="muted">{slot}:</span> {code(kc)}',
                     esc(then.get((decode(kc)[0], tapped), does(kc)))])
    return grid([esc(at(0x5700)), "Sends · Vial's slot", "Then"], rows)


QS = {  # Vial's QMK settings by QMK's number: (its tab in Vial, its name there, what it does here; "" if nothing)
    7: ("Tap-Hold", "Tapping Term", "L1's ⌘; the top-right key's tap, which locks SYM"),
    25: ("Tap-Hold", "Quick Tap Term", "R1 alone: Enter if let go within it, in our firmware"),
    18: ("Tap-Hold", "Tap Code Delay", "the pause inside the taps R3 sends"),
    24: ("Tap-Hold", "Retro Tapping", "a thumb held past a tap and let go alone sends nothing"),
    22: ("Tap-Hold", "Permissive Hold", "keep off: L1 would give ⌘ before its time"),
    23: ("Tap-Hold", "Hold On Other Key Press", "keep off: L1 would give ⌘ at once; the firmware's own for R1"),
    26: ("Tap-Hold", "Chordal Hold", "keep off: it left Space stuck"),
    21: ("Magic", "Swaps, GUI keys, N-key rollover", "keep N-key rollover off: keys would skip Karabiner"),
    27: ("Tap-Hold", "Flow Tap", ""),
    19: ("Tap-Hold", "Tap Hold Caps Delay", ""),
    20: ("Tap-Hold", "Tapping Toggle", ""),
    2: ("Combo", "Time out period for combos", ""),
    5: ("One Shot Keys", "Tapping this number of times holds the key until tapped once again", ""),
    6: ("One Shot Keys", "Time (in ms) before the one shot key is released", ""),
    3: ("Auto Shift", "Enable, and its options", ""),
    4: ("Auto Shift", "Timeout", ""),
    1: ("Grave Escape", "Always send Escape if …", ""),
}
BITS = {  # a bit field's options in Vial, bit 0 first
    1: ["with Alt", "with Control", "with GUI", "with Shift"],
    3: ["Enable", "Enable for modifiers", "Do not Auto Shift special keys", "Do not Auto Shift numeric keys",
        "Do not Auto Shift alpha characters", "Enable keyrepeat", "Disable keyrepeat when timeout is exceeded"],
    21: ["Swap Caps Lock and Left Control", "Treat Caps Lock as Control", "Swap Left Alt and GUI",
         "Swap Right Alt and GUI", "Disable the GUI keys", "Swap ` and Escape", "Swap \\ and Backspace",
         "Enable N-key rollover", "Swap Left Control and GUI", "Swap Right Control and GUI"],
}
IN_MS, ON_OFF, MOUSE = {2, 4, 6, 7, 18, 19, 25, 27}, {22, 23, 24, 26}, range(9, 18)


def setting_value(q, v):
    if q in BITS:
        return ", ".join(name for bit, name in enumerate(BITS[q]) if v >> bit & 1) or "all off"
    if q in ON_OFF:
        return "on" if v else "off"
    return f"{v} ms" if q in IN_MS else str(v)


def settings_tiles():
    """Vial's QMK settings that do something here, a tile each with its value first (its tab and number on hover);
    then the unused ones, by name, or by tab outside Tap-Hold."""
    PROBLEMS.extend(f"QMK setting {q}" for q in SETTINGS if q not in QS and q not in MOUSE)
    tiles = "".join(f'<div class="tile" title="{esc(tab)} · #{q}"><b>{esc(setting_value(q, SETTINGS[q]))}</b>'
                    f"<span>{esc(name)}</span><small>{esc(here)}</small></div>"
                    for q, (tab, name, here) in QS.items() if q in SETTINGS and here)
    unused = [name if tab == "Tap-Hold" else tab for q, (tab, name, here) in QS.items() if q in SETTINGS and not here]
    unused += ["Mouse keys"] if any(q in SETTINGS for q in MOUSE) else []
    return f'<div class="tiles">{tiles}</div>\n  <p class="note">Unused: {esc(", ".join(dict.fromkeys(unused)))}.</p>'


LED_SHOWS = [  # layers.h's colors in the order it picks them, and when each shows
    ("caps", "caps lock, or Caps Word"),
    ("move", f"WINKEY2 · Move (Layer 4): ` held {sec(HOLD_MS)} with ⇧ or fn pressed first, or with ⇧ pressed after, "
     "while it's down; or R1 + ` (~) held as long"),
    ("look", f"WINKEY1 · Look (Layer 3): ` held {sec(HOLD_MS)}"),
    ("hhyper", "HHYPER (Layer 6), waiting for its key"),
    ("app", "HYPER (Layer 5), waiting for its key; also fn tapped, waiting for its app"),
    ("type", "SYM (Layer 1): R1 or the top-right key held, or SYM locked"),
    ("fn", f"fn (Layer 2): the fn key under ` held past a tap ({sec(FN_TAP_MS)})"),
]


def led_table():
    PROBLEMS.extend(f"LED color {name}" for name in LED if name not in dict(LED_SHOWS))
    rows = [[f'<i class="dot {name}"></i>{esc(LED[name][1])}', esc(shows)] for name, shows in LED_SHOWS if name in LED]
    return grid(["Color", "Shows"], rows + [["dark", "Base, with none of these"]])


FKEYS = {24: ("fn", "fn"), 23: ("L2", "kara"), 20: ("Neru", NERU_TONE), 19: ("kitty", "kara")}  # F13–F24's owners,
# as firmware/README.md's "F-keys" gives them, and their colors; the rest are free
MACOS_FKEYS = {15: "Bright+", 14: "Bright−"}  # macOS's own: the display's brightness, in no file here
APPS_SEE = 20  # macOS has no keys past F20, so only Karabiner sees those


def fkey_users():
    """The F-keys past F12 that Vial, the firmware, Karabiner or Neru use: {n: {who}}."""
    users = {}
    for layer in KEYMAP:
        for r, c in POS:
            if layer[r][c] <= 0x1FFF and 0x68 <= layer[r][c] & 0xFF <= 0x73:
                users.setdefault((layer[r][c] & 0xFF) - 0x68 + 13, set()).add("Vial")
    for n in re.findall(r"KC_F(\d+)", read(PHOENIX, "led_mode.h")):
        users.setdefault(int(n), set()).add("the firmware")
    for m in MANIPULATORS:
        for n in re.findall(r'"key_code": "f(\d+)"', json.dumps(m)):
            users.setdefault(int(n), set()).add("Karabiner")
    for chord in NERU["hotkeys"]:
        if key := re.search(r"\bF(\d+)$", chord):
            users.setdefault(int(key[1]), set()).add("Neru")
    return {n: who for n, who in users.items() if n > 12}


def fkey_strip():
    """F24 down to F13, each with its owner, those only Karabiner sees apart. An F-key in use with no owner here, or
    an owner nothing uses, is a problem."""
    users = fkey_users()
    PROBLEMS.extend(f"F{n}, used by {' and '.join(sorted(who))}: free on the F-key strip"
                    for n, who in sorted(users.items()) if n not in FKEYS and n not in MACOS_FKEYS)
    PROBLEMS.extend(f"F{n}, {FKEYS[n][0]}'s on the F-key strip, which nothing uses" for n in FKEYS if n not in users)

    def cell(n):
        if n in FKEYS:
            return chip(f"F{n}", *FKEYS[n])
        return chip(f"F{n}", MACOS_FKEYS[n], "") if n in MACOS_FKEYS else chip(f"F{n}", "free", "", "free")
    groups = (("Karabiner only", range(24, APPS_SEE, -1)), ("macOS and apps", range(APPS_SEE, 12, -1)))
    return "".join(f'<div><small>{label}</small><div class="steps">{"".join(map(cell, ns))}</div></div>'
                   for label, ns in groups)


KARABINER = {  # what Karabiner does that no board shows, by keyboard: (what it gives, the ways to it, a fact after
    # them, the descriptions in karabiner.json of the rules it covers); keys() reads the ways
    "silakka": [
        ("⇧Tab", [[("⇧", "hold", "", "held"), ("L3", "tap", "kara")], [("fn", "hold", "fn", "held"), ("L3", "tap", "kara")],
                  [("L3", "hold", "kara", "held"), ("L2", "tap", "kara")]], "",
         ["<TAB> held, * alone := <SHIFT><TAB>", "Silakka54 <FN><L_OPTION> := *", "Silakka54 <L_OPTION> held, <FN> := *"]),
        ("kitty's pane mode", [[("caps", "hold", "kara", "held"), [("S", "tap: one key"), ("S", "hold: until up")]]], "",
         ["kitty: *"]),
        ("Nothing", [[[("R3", "tap", "app", "held"), ("R3", "2× tap", "hhyper", "held")], [(",", ""), (".", "")]]],
         "⌃⌥⇧⌘ . starts macOS's system diagnosis", ["Revise <R_CMD>/<R_OPT>? := <NONE>"]),
    ],
    "magic": [
        ("⇧Tab", [[("tab", "hold", "kara", "held"), ("⇧", "tap")]], "", ["<TAB> held, * alone := <SHIFT><TAB>"]),
        ("kitty's pane mode", [[("caps", "hold", "kara", "held"), [("S", "tap: one key"), ("S", "hold: until up")]]], "",
         ["kitty: *"]),
        ("Media", [[("fn", "hold", "fn", "held"), [("\\", "Mute"), ("P", "Play"), (";", "Next"), ("/", "Prev"),
                                                   ("'", "Vol+")]]], "",
         ["<FN>? := <MUTE>*", "<FN>? := <PLAY>*", "<FN>? := <NEXT>*", "<FN>? := <PREVIOUS>*", "<FN>? := <VOLUME_UP>*"]),
        ("Nothing", [[[("⌘", "HYPER", "app", "held"), ("⌥", "HHYPER", "hhyper", "held")], [(",", ""), (".", "")]]],
         "⌃⌥⇧⌘ . starts macOS's system diagnosis", ["Revise <R_CMD>/<R_OPT>? := <NONE>"]),
    ],
}
MAGIC_TAPS = [  # the Magic Keyboard's keys whose lone tap Karabiner makes something: (legend, a tap, color, the rule)
    ("caps", "Esc", "kara", "<CAPS_LOCK> := <ESC> and <R_CTRL>"), ("esc", "⌃Space", "move", "<ESC> := *"),
    ("`", "itself", "look", "~ := ~ and <WINKEY1>"), ("tab", "Tab", "kara", "<TAB> := <L_OPTION>"),
    ("⌃", "input", "kara", "Alone<L_CTRL> := <CAPS_LOCK>"),
    ("fn", "sticky", "fn", "<FN> := <FN> with sticky"), ("⌘", "HYPER", "app", "<R_CMD> := <HYPER> with sticky*"),
    ("⌥", "HHYPER", "hhyper", "<R_OPT> := <HHYPER> with sticky*")]
DRAWN = [  # Karabiner's rules the boards and their notes show, by their descriptions in karabiner.json
    "<CAPS_LOCK> := <ESC> and <R_CTRL>", "<R_CTRL><SPACE> := <CAPS_LOCK>", "<R_CTRL>[hjkl] := *",  # caps
    "<R_CTRL>[0-9] := *",
    "<FN> := <FN> with sticky", "Silakka54 <F24> := <FN> with sticky", "<FN>[1-4] := *", "<FN>[hjkl] := *",  # fn
    "Silakka54 <FN>~ := *", "Silakka54 <FN><L_CMD> := *", "Silakka54 <L_CMD> held, <FN> := *", "<FN><SPACE> := *",
    "<FN>? := open *", "<FN>z := close every hs-notify card",
    "<HYPER>? := open *", "<HHYPER>? := open *", "<HYPER><SPACE> := *", "<HYPER><ENTER> := *",  # HYPER, HHYPER
    "<HYPER>[345] := *", "<HHYPER>[34] := *", "Revise <R_CMD><BK> := <L_CMD><BK>",
    "<R_CMD> := <HYPER> with sticky*", "<R_OPT> := <HHYPER> with sticky*",
    "~ := ~ and <WINKEY1>", "<SHIFT>~ := ~ and <WINKEY2>", "~<L_SHIFT> := <WINKEY2>", "Silakka54 ~<F23> := *",  # WINKEY
    "Silakka54 <L_OPTION> := *", "Silakka54 <L_CMD> := *", "Silakka54 <SPACE> after a click*",  # the Silakka54's own keys
    "Silakka54 <F23> := *",
    "Silakka54 alone<L_CTRL> := *",
    "<ESC> := *", "<TAB> := <L_OPTION>", "Alone<L_CTRL> := <CAPS_LOCK>",  # the Magic Keyboard's
    "Fix Touch ID Key in Locking Screen",
]


def karabiner_rows(kb):
    """A row for each thing Karabiner does on kb that no board shows: what it gives, then the keys for it. The Magic
    Keyboard's start with how quick its taps are, which the Silakka54's Base view tables."""
    rows = []
    if kb == "magic":
        for ms in sorted({alone_ms(rule) for *_, rule in MAGIC_TAPS}, reverse=True):
            rows.append((f"Tap within {sec(ms)}", " ".join(chip(main, tap, tone) for main, tap, tone, rule in MAGIC_TAPS
                                                         if alone_ms(rule) == ms)))
    rows += [(name, keys(ways) + (f" <span>{esc(fact)}</span>" if fact else "")) for name, ways, fact, _ in KARABINER[kb]]
    return "".join(f'<b>{esc(name)}</b><div class="steps">{steps}</div>' for name, steps in rows)


# ─── Checks ─────────────────────────────────────────────────
KEYCODES = [(f"Vial layer {n}'s {key_name(rc)}", layer[rc[0]][rc[1]]) for n, layer in enumerate(KEYMAP) for rc in POS]
KEYCODES += [("a tap dance", kc) for td in DUMP["tap_dances"] for kc in td[:4]]
KEYCODES += [("a combo", kc) for combo in DUMP["combos"] for kc in combo]
PROBLEMS.extend(f"{where}: {decode(kc)[0]}" for where, kc in KEYCODES  # keycodes that need words and have none
                if decode(kc)[0] not in WHAT and (kc > 0x1FFF or 0x68 <= kc & 0xFF <= 0x73 or decode(kc)[0].startswith("0x")))
SHOWN = DRAWN + [rule for rows in KARABINER.values() for *_, rules in rows for rule in rules]  # every rule on the page
PROBLEMS.extend(f"Karabiner rule {m.get('description', '?')!r}" for m in MANIPULATORS
                if not any(fnmatchcase(m.get("description", ""), p) for p in SHOWN))
DANCES = ", ".join(f"{n} {at(0x5700 + n)}" for n, td in enumerate(DUMP["tap_dances"]) if any(td[:4]))  # in use
EMPTY_DANCES = sum(not any(td[:4]) for td in DUMP["tap_dances"])
EMPTY_COMBOS = sum(not combo[4] for combo in DUMP["combos"])

SCRIPT = """<script>
// The two switches show one keyboard and one view; a view the keyboard lacks falls back to its keys.
// This browser remembers both choices.
(() => {
  const picked = name => document.querySelector(`input[name="${name}"]:checked`).value;
  const show = () => {
    const kb = picked("kb"), view = picked("view");
    document.querySelectorAll("[data-kb], [data-view]").forEach(el => {
      el.hidden = (el.dataset.kb && el.dataset.kb !== kb) || (el.dataset.view && el.dataset.view !== view);
    });
  };
  const restore = (name, fallback) => {
    let saved = null;
    try { saved = localStorage.getItem(name); } catch (e) {}
    (document.getElementById(`${name}-${saved}`) || document.getElementById(fallback)).checked = true;
  };
  restore("kb", "kb-silakka");
  restore("view", "view-keys");
  const settle = () => {
    show();
    if (document.querySelector('input[name="view"]:checked').closest("[hidden]")) {
      document.getElementById("view-keys").checked = true;
      show();
    }
  };
  settle();
  document.querySelectorAll('input[name="kb"], input[name="view"]').forEach(radio => radio.addEventListener("change", () => {
    settle();
    try { localStorage.setItem(radio.name, radio.value); } catch (e) {}
  }));
})();
</script>"""

TAP = alone("<R_CMD> := <HYPER> with sticky*")
APPS_NOTES = f"""<ul class="note">
    <li>A tap sticks for the next key only; the same tap again cancels it.</li>
    <li>HYPER's tap turns HYPER or HHYPER off when one is on; HHYPER's tap switches HYPER to HHYPER.</li>
    <li>Holding works too: hold HYPER or HHYPER and press the key.</li>
    <li>Caps + S is kitty's pane mode, in kitty only.</li>
    <li>A tap counts if let go within {TAP}{"" if TAP == sec(TD_TERM) else f"; R3's taps, within {sec(TD_TERM)}"}.</li>
  </ul>"""


# ─── Page ───────────────────────────────────────────────────
page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Silakka54 & Magic Keyboard</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;600&family=JetBrains+Mono:wght@500;600&display=swap">
<style>
/* Layout: one reading column; each keyboard drawn to scale as an SVG that fits the column */
:root {{
  --bg: #f3f4f6; --panel: #ffffff; --fg: #1d2027; --muted: #5d6472; --line: #d9dce3; --mod: #e7e9ef; --link: #1f63c6;
  --plain-bg: #ffffff; --plain-edge: #c9cdd6; --plain-ink: #474e5c;
  --dim-bg: #eceef2; --dim-edge: #d9dce3; --dim-ink: #8a909c;
  --on-bg: var(--plain-bg); --on-edge: var(--plain-edge);  /* a board's tone sets these */
{tone_vars(False)}
  --sans: "Inter", "PingFang SC", "Hiragino Sans GB", system-ui, sans-serif;
  --head: "Space Grotesk", "Inter", "PingFang SC", system-ui, sans-serif;
  --mono: "JetBrains Mono", "SF Mono", ui-monospace, "PingFang SC", monospace;
}}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{
  {DARK} }} }}
:root[data-theme="dark"] {{
  {DARK} }}
body {{ background: var(--bg); color: var(--fg); font: 15px/1.6 var(--sans); }}
[hidden] {{ display: none !important; }}  /* the view switch; section's own display would win */
main {{ max-width: 1080px; margin: 0 auto; padding-block: 28px 56px;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px));
  display: grid; gap: 28px; }}
h1, h2, h3 {{ font-family: var(--head); text-wrap: balance; margin: 0; line-height: 1.2; }}
h1 {{ font-size: 1.9rem; }}
h2 {{ font-size: 1.3rem; }}
h3 {{ font-size: 1rem; color: var(--muted); font-weight: 500; }}
h3.mode {{ color: var(--fg); font-weight: 600; }}
.how {{ font: 500 0.92rem var(--sans); color: var(--muted); margin-left: 6px; }}
.tag {{ font: 500 0.72rem/1 var(--sans); color: var(--muted); border: 1px solid var(--line); border-radius: 999px;
  padding: 3px 8px; margin-left: 8px; vertical-align: 0.15em; white-space: nowrap; }}
.dot {{ display: inline-block; width: 0.55em; height: 0.55em; border-radius: 50%; margin: 0 0.55em 0 3px;
  vertical-align: 0.1em; background: var(--muted); }}
.legend .dot {{ margin: 0; }}
p {{ margin: 0; max-width: 68ch; color: var(--muted); }}
header {{ display: grid; gap: 6px; }}
section {{ background: var(--panel); border: 1px solid var(--line); border-radius: 14px; padding: 20px; display: grid; gap: 14px; min-width: 0; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 8px 14px; font-size: 0.86rem; color: var(--muted); }}
.legend span {{ display: inline-flex; align-items: center; gap: 6px; }}
.legend i {{ width: 14px; height: 14px; border-radius: 4px; border: 1.5px solid var(--plain-edge); background: var(--plain-bg); }}
.legend i.mod {{ background: var(--mod); }}
.legend i.on {{ background: var(--on-bg); border-color: var(--on-edge); }}
.legend i.held {{ background: var(--on-edge); border-color: var(--on-edge); }}
.legend i.dim {{ background: var(--dim-bg); border-color: var(--dim-edge); border-style: dashed; }}
.legend i.free {{ background: none; border-color: var(--plain-ink); border-style: dotted; }}
.board {{ overflow-x: auto; }}
.board svg {{ display: block; width: 100%; min-width: 560px; height: auto; }}
/* Keys: deep or pale fills, the hue in their edges and small text. A key that brings a layer or a mode wears its
   LED's color, Karabiner's taps and holds amber; on a mode's board the keys that act take the mode's color, the
   key held for it solid in that color; plain keys and the ones that do nothing there recede */
.k rect {{ fill: var(--plain-bg); stroke: var(--plain-edge); stroke-width: 1.5; }}
.k text {{ text-anchor: middle; fill: var(--fg); font-family: var(--mono); }}
.k .m {{ font-weight: 600; }}
.k .s {{ fill: var(--muted); font-family: var(--sans); }}
.k .sh {{ font-size: 11px; text-anchor: start; fill: var(--on-edge); }}
.k.plain .m {{ fill: var(--plain-ink); font-weight: 500; }}
.k.mod rect {{ fill: var(--mod); }}
.k.on rect {{ fill: var(--on-bg); stroke: var(--on-edge); }}
.k.on .s {{ fill: var(--on-edge); }}
.k.held rect {{ fill: var(--on-edge); stroke: var(--on-edge); }}
.k.held text {{ fill: var(--bg); }}
{TONE_CSS}
.k.trns rect, .k.dim rect {{ fill: var(--dim-bg); stroke: var(--dim-edge); stroke-dasharray: 3 3; }}
.k.dim text {{ fill: var(--dim-ink); font-weight: 500; }}
.k.free rect {{ fill: none; stroke: var(--plain-ink); stroke-dasharray: 2 3; }}
.k.free text {{ fill: var(--muted); }}
.cols {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 18px; }}
.cols > div {{ display: grid; gap: 8px; align-content: start; min-width: 0; }}
table {{ border-collapse: collapse; width: 100%; font-size: 0.9rem; }}
th, td {{ text-align: left; padding: 5px 8px; border-top: 1px solid var(--line); vertical-align: top; }}
th {{ font-family: var(--mono); font-weight: 600; white-space: nowrap; width: 1%; }}
code {{ font-family: var(--mono); font-size: 0.9em; }}
code, .k text {{ font-variant-ligatures: none; font-feature-settings: "calt" 0; }}  /* != <= -> as typed */
.note {{ font-size: 0.88rem; }}
.muted {{ color: var(--muted); }}
.nowrap {{ white-space: nowrap; }}
.scroll {{ overflow-x: auto; }}
table.ref th {{ font-family: var(--sans); white-space: normal; width: auto; min-width: 5.5em; }}
table.ref thead th {{ font-size: 0.8rem; font-weight: 500; color: var(--muted); border-top: 0; vertical-align: bottom; }}
table.ref code {{ color: var(--muted); font-size: 0.8em; }}
a {{ color: var(--link); text-underline-offset: 2px; }}
ul.note {{ margin: 0; padding-left: 1.2em; color: var(--muted); max-width: 72ch; display: grid; gap: 2px; }}
/* Recipes: each a row of keys drawn as on the boards, a dashed one standing in for whichever keys apply */
.recipes {{ display: grid; grid-template-columns: max-content 1fr; gap: 12px 18px; align-items: center; }}
.recipes > b {{ font: 600 0.92rem var(--head); }}
.steps {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; color: var(--muted); }}
.chip {{ display: inline-grid; justify-items: center; min-width: 2.4em; padding: 3px 9px; border-radius: 7px;
  border: 1.5px solid var(--on-edge); background: var(--on-bg); color: var(--fg); font: 600 0.92rem/1.3 var(--mono); }}
.chip small {{ font: 500 0.7rem/1.2 var(--sans); color: var(--on-edge); }}
.chip.held, .chip.held small {{ background: var(--on-edge); color: var(--bg); }}
.chip.stand {{ border-style: dashed; }}
.chip.plain {{ --on-bg: var(--mod); --on-edge: var(--muted); }}
.chip.free {{ background: none; border-style: dotted; color: var(--muted); }}
@media (max-width: 560px) {{ .recipes {{ grid-template-columns: 1fr; }} }}
/* Reference: a card per layer in its color, the F-keys as a strip of chips, a tile per setting */
.cards {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(min(230px, 40%), 1fr)); gap: 10px; }}
.card {{ display: grid; gap: 10px; align-content: start; padding: 12px 14px; border-radius: 12px;
  background: var(--on-bg); border: 1px solid var(--on-edge); }}
.card .head {{ display: flex; flex-wrap: wrap; align-items: center; row-gap: 4px; }}
.card b {{ font: 600 1rem var(--head); white-space: nowrap; }}
.card small, .fkeys small {{ font-size: 0.8rem; color: var(--muted); }}
.card.spare {{ background: none; border-style: dashed; border-color: var(--line); }}
.fkeys {{ display: flex; flex-wrap: wrap; gap: 14px 28px; }}
.fkeys > div {{ display: grid; gap: 6px; align-content: start; }}
.fkeys .chip {{ min-width: 3.4em; }}
.tiles {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(min(200px, 40%), 1fr)); gap: 10px; }}
.tile {{ display: grid; gap: 2px; align-content: start; padding: 10px 12px; border-radius: 10px;
  border: 1px solid var(--line); background: var(--plain-bg); }}
.tile b {{ font: 600 1.1rem var(--mono); }}
.tile span {{ font-weight: 600; font-size: 0.9rem; }}
.tile small {{ font-size: 0.8rem; line-height: 1.4; color: var(--muted); }}
@media (max-width: 560px) {{
  .cards {{ grid-template-columns: 1fr; }}
  .card {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 12px; }}
  .card small {{ flex-basis: 100%; }}
}}
.kb {{ display: grid; gap: 28px; min-width: 0; }}
body::before {{ content: ""; position: fixed; inset: 0 0 auto; height: env(safe-area-inset-top, 0px); z-index: 10; background: var(--bg); }}
.switch-bar {{ position: sticky; top: env(safe-area-inset-top, 0px); z-index: 5; background: var(--bg); padding-block: 8px;
  display: flex; flex-wrap: wrap; gap: 8px 12px; }}
.switch .opt {{ display: contents; }}
.fw ul {{ margin: 0; padding-left: 1.2em; display: grid; gap: 4px; color: var(--muted); max-width: 72ch; }}
.fw h3 {{ margin-top: 4px; }}
.switch {{ display: inline-flex; flex-wrap: wrap; gap: 2px; margin: 0; padding: 3px; border: 1px solid var(--line); border-radius: 10px; background: var(--mod); }}
.switch legend {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}
.switch input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; }}
.switch label {{ padding: 6px 14px; border-radius: 7px; font: 600 0.92rem/1.4 var(--head); color: var(--muted); cursor: pointer; }}
.switch input:checked + label {{ background: var(--panel); color: var(--fg); box-shadow: 0 1px 2px rgb(0 0 0 / 0.15); }}
.switch input:focus-visible + label {{ outline: 2px solid var(--link); outline-offset: 2px; }}
</style>
</head>
<body>
<main>
<header>
  <h1>Silakka54 &amp; Magic Keyboard</h1>
  <p>What every key does on both keyboards. Karabiner serves both, so a feature works the same on each; the colors are the Silakka54's LED. As of 2026-12-09.</p>
</header>

<div class="switch-bar">
  <fieldset class="switch">
    <legend>Keyboard</legend>
    <input type="radio" name="kb" id="kb-silakka" value="silakka" checked><label for="kb-silakka">Silakka54</label>
    <input type="radio" name="kb" id="kb-magic" value="magic"><label for="kb-magic">Magic Keyboard</label>
  </fieldset>
  <fieldset class="switch">
    <legend>View</legend>
    <input type="radio" name="view" id="view-keys" value="keys" checked><label for="view-keys"><span data-kb="silakka">Base</span><span data-kb="magic">Keys</span></label>
    <span class="opt" data-kb="silakka"><input type="radio" name="view" id="view-layer2" value="layer2"><label for="view-layer2">SYM</label></span>
    <span class="opt" data-kb="silakka"><input type="radio" name="view" id="view-fnlayer" value="fnlayer"><label for="view-fnlayer">fn</label></span>
    <input type="radio" name="view" id="view-winkey" value="winkey"><label for="view-winkey">WINKEY</label>
    <input type="radio" name="view" id="view-apps" value="apps"><label for="view-apps">Apps</label>
    <span class="opt" data-kb="silakka"><input type="radio" name="view" id="view-neru" value="neru"><label for="view-neru">Neru</label></span>
    <span class="opt" data-kb="silakka"><input type="radio" name="view" id="view-firmware" value="firmware"><label for="view-firmware">Firmware</label></span>
    <span class="opt" data-kb="silakka"><input type="radio" name="view" id="view-fingering" value="fingering"><label for="view-fingering">Fingering</label></span>
    <input type="radio" name="view" id="view-reference" value="reference"><label for="view-reference">Reference</label>
  </fieldset>
</div>

<div class="kb" data-kb="silakka">
<section data-view="keys">
  <h2>Base<span class="tag">Layer 0</span></h2>
  {chips(("type", "SYM"), ("fn", "fn"), ("look", "WINKEY"), ("app", "HYPER"), ("kara", "Karabiner's tap or hold"),
         ("mod", "Modifier"), ("", "Plain"), ("free", "Free"))}
  <div class="board">{silakka_svg(LAYER1, "Silakka54, Base")}</div>
  <ul class="note">
    <li>Thumbs count from the middle: L1 L2 L3 on the left, R1 R2 R3 on the right.</li>
    <li><code>`</code> held: WINKEY1 · Look; with ⇧ (either first) or fn held first, WINKEY2 · Move.</li>
    <li>Caps held + a tap of L2: locks capitals.</li>
    <li>fn is under <code>`</code>: held, it brings its layer; tapped, it sticks for the next key's app.</li>
    <li>R3 tapped once more turns HYPER or HHYPER off.</li>
    <li>Bottom-left: a tap is Spotlight; held, Shift, so ⇧Tab is it and a tap of L3.</li>
  </ul>
  <h3>Tap or hold: how long a tap may take</h3>
  {timing_table()}
</section>

<section data-view="layer2">
  <h2><i class="dot type"></i>SYM<span class="how">hold R1, or tap the top-right key to lock it</span><span class="tag">Layer 1</span></h2>
  {chips(("on", "SYM does this"), ("held", "Held"), ("kara", "Karabiner's"), ("dim", "As on Base"), ("free", "Free"), tone="type")}
  <div class="board tone-type">{silakka_svg(mode_board(LAYER2_ON, {R1: "held"}, free=FREE), "Silakka54, SYM")}</div>
  <ul class="note">
    <li>Locked: tap the top-right key and the layer stays on; tap it again, or press caps (it sends nothing then), to unlock. Held, it works as R1 does.</li>
    <li>Caps here: ⌃ held, and with 1–0 ⌃1–0; a lone tap is ⌃Space, Neovim's completion.</li>
    <li>F7–F12 here are the Mac's media keys: Play beside Mute, Next beside Vol+, Prev beside Vol−.</li>
    <li>L1 here is L1, whichever thumb went first: a tap a Space; held, ⌘ with this layer's keys (R1 + L1 + E or O is ⌘[, + H J K L ⌘← ⌘↓ ⌘↑ ⌘→). ⌘⌥ is fn + L1, either order.</li>
    <li>L3 here: ⌥, so R1 + L3 + H or L is ⌥← or ⌥→.</li>
    <li>Neru: N its labels, M its grid, V its scroll mode; let go of R1 before h j k l.</li>
  </ul>
</section>

<section data-view="fnlayer">
  <h2><i class="dot fn"></i>fn<span class="how">hold the key under `</span><span class="tag">Layer 2</span></h2>
  {chips(("on", "fn does this"), ("app", "Opens an app"), ("held", "Held"), ("dim", "As on Base"), tone="fn")}
  <div class="board tone-fn">{silakka_svg(mode_board(FN_ON | FN_OWN | {L1: ("⌥Space", "hold: ⌥⌘", "")}, {FN_KEY: "held"}, apps=FN_APPS), "Silakka54, fn held")}</div>
  <ul class="note">
    <li>The media keys are the layer's own, where SYM has them, with Vol− bottom-right; the rest is Karabiner's fn over Base's keys.</li>
    <li>Tapped, fn sticks for the next key only, and the LED shows HYPER's green; held past a tap ({sec(FN_TAP_MS)}), pink.</li>
    <li>fn + drag moves a window; fn + secondary drag resizes it (yabai).</li>
  </ul>
</section>

<section data-view="winkey">
  <h2>WINKEY</h2>
  {chips(("look", "Look"), ("move", "Move"), ("held", "Held"), ("dim", "Nothing here"), tone="look")}
  <h3 class="mode"><i class="dot look"></i>WINKEY1 · Look<span class="how">hold `</span><span class="tag">Layer 3</span></h3>
  <div class="board tone-look">{silakka_svg(mode_board(LOOK_KEYS, {GRAVE: "held"}, winkey_corner(LOOK_KEYS)), "Silakka54, WINKEY1")}</div>
  <h3 class="mode"><i class="dot move"></i>WINKEY2 · Move<span class="how">hold ⇧ and `</span><span class="tag">Layer 4</span></h3>
  <div class="board tone-move">{silakka_svg(mode_board({k: v for k, v in MOVE_KEYS.items() if k != "shift"},
                                                       {GRAVE: "held", L2: ("⇧", "held")}, winkey_corner(MOVE_KEYS)),
                                            "Silakka54, WINKEY2")}</div>
  <ul class="note">
    <li>WINKEY2 also: hold fn and <code>`</code> (one pinky, fn right under it), or hold R1 + <code>`</code> (it sends <code>~</code>), then let go of R1.</li>
    <li>Corner: what R1 + that key types, which works here too: <code>[</code> <code>]</code> the space before or after, <code>=</code> balance.</li>
    <li>Warp: hold ⇧ first, then <code>`</code>; let go of ⇧, hold it again, then h j k l.</li>
    <li>A quick <code>`</code> types <code>`</code>; with Shift, <code>~</code>.</li>
    <li>Layers 3 and 4 are empty in Vial: Karabiner and skhd do the work, and the firmware turns them on so the LED shows the mode.</li>
  </ul>
</section>

<section data-view="apps">
  <h2>Apps</h2>
  {chips(("app", "HYPER, fn"), ("hhyper", "HHYPER"), ("kara", "Caps held"), ("held", "Held, or tapped first"),
         ("dim", "Nothing here"), tone="app")}
  <h3 class="mode"><i class="dot app"></i>HYPER<span class="how">tap R3, then a key</span><span class="tag">Layer 5</span></h3>
  <div class="board tone-app">{silakka_svg(mode_board(HYPER_ON, {R3: "tap"}, apps=HYPER_APPS), "Silakka54, HYPER")}</div>
  <h3 class="mode"><i class="dot hhyper"></i>HHYPER<span class="how">tap R3 twice, then a key</span><span class="tag">Layer 6</span></h3>
  <div class="board tone-hhyper">{silakka_svg(mode_board(HHYPER_ON, {R3: ("HHYPER", "2× tap")}, apps=HHYPER_APPS, app_cat="on"),
                                              "Silakka54, HHYPER")}</div>
  <h3 class="mode"><i class="dot app"></i>fn<span class="how">tap or hold the key under `, then a letter</span></h3>
  <div class="board tone-app">{silakka_svg(mode_board({}, {FN_KEY: "tap"}, apps=FN_APPS), "Silakka54, fn's apps")}</div>
  <h3 class="mode"><i class="dot kara"></i>Caps held<span class="how">right ⌃, Karabiner's</span></h3>
  <div class="board tone-kara">{silakka_svg(mode_board(CAPS_ON, {CAPS: ("caps", "held")}), "Silakka54, caps held")}</div>
  {APPS_NOTES}
  <h3>R3 · its taps and holds, tap dance 0 in Vial</h3>
  {dance_table()}
  <ul class="note">
    <li>A key pressed within {sec(TD_TERM)} of R3 ends the dance at once with what it has: R3 held with a letter is HYPER + the letter, and a tap then a quick letter still opens its app.</li>
    <li>Two taps, then a key within {sec(TD_TERM)}: right ⌘ tapped twice, so HYPER goes on and off again and the key comes plain.</li>
    <li>Three taps or more: a tap of right ⌘ for each, each turning HYPER on or off.</li>
    <li>Layers 5 and 6 are empty in Vial: Karabiner does the work, and the firmware turns them on so the LED shows the mode.</li>
  </ul>
</section>

<section data-view="neru">
  <h2>Neru<span class="how">the mouse from the keyboard</span></h2>
  {chips(("type", "Starts a mode"), ("on", "Neru's keys"), ("held", "Held"), ("dim", "Nothing here"), tone=NERU_TONE)}
  <h3 class="mode"><i class="dot type"></i>Start<span class="how">hold R1 and tap a key, then let go of R1</span><span class="tag">Layer 1</span></h3>
  <div class="board tone-type">{silakka_svg(mode_board({rc: (LAYER1[rc][0], NERU_STARTS[mode].lower(), "") for rc, mode in NERU_START.items()}
                                                      | {rc: (LAYER1[rc][0], words, "") for rc, words in NERU_DIRECT.items()},
                                                      {R1: "held"}), "Silakka54, Neru's modes on SYM")}</div>
  {"".join(map(neru_mode, NERU_MODES))}<h3 class="mode"><i class="dot {NERU_TONE}"></i>Clicks<span class="how">hold ⇧ and tap a key, in Grid or Scroll; in Labels, ⇧ held on a label's last letter right-clicks</span></h3>
  <div class="board tone-{NERU_TONE}">{silakka_svg(mode_board(NERU_SHIFT, {L2: ("⇧", "held")}), "Silakka54, Neru's clicks")}</div>
  <h3>Recipes</h3>
  <div class="recipes">{"".join(recipe(*r) for r in RECIPES)}</div>
  <ul class="note">
    <li>Neru reads every key until Esc; Labels and Grid also end at their click.</li>
    <li>A label clicks at once; hold ⇧ on its last letter to right-click instead. In Grid, Enter (R1's tap) clicks and ⇧ + Enter right-clicks, and the grid closes. In Scroll they click where the pointer is and Scroll stays, so Enter twice is a double click. R1 + X clicks where the pointer is with no mode at all. ⇧L and ⇧R click too.</li>
    <li>Grid's key number {NERU["recursive_grid"]["max_depth"] + 1} closes it with the pointer on that cell and opens Nudge, which R1 + {start_key("nudge")} opens anywhere: h j k l (or the arrows) move the pointer, held they glide; Enter clicks, ⌥ + Enter double-clicks, ⇧ + Enter right-clicks, and Nudge closes; Esc leaves.</li>
    <li>⌃ + Enter (caps held) in Grid, Nudge or Scroll grabs: the button stays down and the indicator says Drag. h j k l drag it, as in Nudge; ⌃ + Enter again lets go and goes back to Nudge, Enter lets go and leaves, and so does Esc, or leaving any other way.</li>
    <li>Inside Labels, Grid or Scroll, R1 + another mode's key switches to it.</li>
    <li>Labels take {len(LABELS)} letters, so two of them name up to {len(LABELS) ** 2} things. Neru starts two-key labels with its letters' last ones, so the config lists them backwards: they start with {" ".join(LABELS[::-1][:7])}, as Vimium's do.</li>
    <li>Caps or R1 + h j k l nudges the pointer{f" {NUDGE[1]} px" if NUDGE else ""}{HELD_GLIDE}.</li>
    <li>Vim (R1 + {start_key("vim")}) reads the window's text and puts a cursor in it, moved with vim's keys; Enter clicks, gr right-clicks, and its i c d change the app's text. Its keys follow Neovim's: H J K L, ? for the word under the cursor, Space s to jump, Ctrl + H J K L to the next block, Space r to read the screen again. The first time, Neru asks for Screen Recording.</li>
    {MOS_NOTE}
    <li><code>`</code> in Grid: the pointer stays put until a click; tapped again, it follows each cell.</li>
    <li>Labels come from what the app reports; the grid works anywhere.</li>
  </ul>
</section>

<section data-view="firmware" class="fw">
  <h2>Firmware</h2>
  <p>Our own build of the maker's firmware; the layout itself lives in Vial. Every step: <code>silakka54/firmware/README.md</code>.</p>
  <h3>On the keyboard · both halves since 12-09 11:35</h3>
  <ul>
    <li>Its name: Phoenix’s Silakka54.</li>
    <li>The LED shows the mode (colors below).</li>
    <li>R3 sends HYPER and HHYPER itself, so the LED sees them.</li>
    <li>Top-right: SYM while held; a tap locks it; caps unlocks it.</li>
    <li>The key under <code>`</code>: F24 (Karabiner's fn) and Layer 2 while held.</li>
    <li>F-keys count down by level, the bigger the closer to the keyboard: F24 fn and F23 L2, which only Karabiner sees (macOS has no keys past F20); F20 Neru; F19 kitty's pane mode; F15 and F14 macOS's brightness. Free: F22 and F21 for the keyboard, F18–F16 and F13 for apps.</li>
    <li>Layers 3–6 are empty, and the firmware turns them on with Look, Move, HYPER and HHYPER, by the same guesses the LED uses; the LED follows the layers.</li>
    <li>L1 sends ⌘ the moment it goes down, so a click within {sec(TERM)} is a ⌘-click (the keyboard never sees the mouse); its tap takes ⌘ back before the Space. Karabiner keeps that ⌘ lazy: macOS gets it only with a key or a click, never alone before a space. A ⌘-click with L1 let go within {sec(TERM)} types no Space: Karabiner drops it.</li>
    <li>R1 + L1 is L1 too, whichever thumb went first: SYM leaves L1's place empty.</li>
    <li>R1 + caps + a digit key: ⌃ and the digit, without SYM's ⇧; SYM's other symbols keep it (R1 + caps + D is ⌃().</li>
    <li>L1 and R1 are found by their place (row 4 col 5, row 9 col 5), not their keycode: a key Vial puts there gets their rules (the NOTE in space_key.h).</li>
    <li>Both halves run the same build.</li>
  </ul>
  <h3>R1, the one dual thumb left</h3>
  <ul>
    <li>R1: SYM with any key at once, so a chord never sends Enter; alone, Enter within its own {sec(R1_TERM)}, so a hesitant Enter still counts.</li>
    <li>Tune in Vial, no flash: Quick Tap Term {sec(R1_TERM)} (R1 alone), Tapping Term {sec(TERM)} (the top-right key's tap).</li>
    <li>{TESTS} host tests on QMK's own code.</li>
  </ul>
  <h3>LED</h3>
  {led_table()}
  <p class="note">One color at a time, the first in this order that applies. Each looks about as bright as violet at {round(LED["type"][0] / 2.55)}% of full. Both halves show it, worked out by the half plugged in; Karabiner holds the modes and the keyboard guesses them from its own keys, so a key typed on the Magic Keyboard meanwhile can leave the LED a step behind.</p>
  <h3>Flashing</h3>
  <ul class="note">
    <li>Run <code>firmware/flash.sh</code>, then double-tap the reset button on each half's RP2040 within 0.2 s, as the screen says; it writes the layout back to each half, since flashing wipes it.</li>
    <li>Each half keeps its own copy of the layout and the settings, so either can be the one plugged in.</li>
    <li>Plugged in with <code>`</code> held, the left half goes to flashing mode and loses its layout (QMK's Bootmagic).</li>
    <li>When Vial asks to unlock the keyboard, hold <code>`</code> and <code>1</code>.</li>
  </ul>
</section>

<section data-view="reference">
  <h2>Reference</h2>
  <h3>Layers</h3>
  <div class="cards">{layer_cards()}</div>
  <h3>Every key<span class="tag">Layers 0–{FN_LAYER}</span></h3>
  <div class="board tone-type">{silakka_svg(every_key(), "Silakka54, every key on Base, SYM and fn")}</div>
</section>

<section data-view="reference">
  <h2>Karabiner</h2>
  <div class="recipes">{karabiner_rows("silakka")}</div>
</section>

<section data-view="reference">
  <h2>F-keys</h2>
  <div class="fkeys">{fkey_strip()}</div>
</section>

<section data-view="reference">
  <h2>Vial</h2>
  <h3>QMK settings</h3>
  {settings_tiles()}
  <ul class="note">
    <li>Tap dances: {DANCES}; the other {EMPTY_DANCES} are empty.</li>
    <li>Combos: all {EMPTY_COMBOS} empty. Caps + L1 is the firmware's: with caps held, L1 is a Space the moment it goes down, so each tap switches the input source.</li>
  </ul>
</section>

<section data-view="fingering">
  <h2>Fingering</h2>
  <div class="legend">{FINGER_LEGEND}</div>
  <div class="board">{silakka_svg(FINGERS, "Silakka54 fingering: which finger presses each key")}</div>
  <ul class="note">
    <li>One finger per column: it moves only up and down its own column.</li>
    <li>The outer two columns are the pinky's, the inner two the index finger's, the keys below the thumbs'.</li>
    <li>Fingers rest on the keys marked home: A S D F and J K L ;.</li>
    <li>The rows sit straight above each other: P is straight above ;, so reach the pinky straight up.</li>
  </ul>
</section>
</div>

<div class="kb" data-kb="magic">
<section data-view="keys">
  <h2>Keys</h2>
  {chips(("look", "WINKEY1"), ("move", "WINKEY2"), ("fn", "fn"), ("app", "HYPER"), ("hhyper", "HHYPER"),
         ("kara", "Karabiner's tap or hold"), ("mod", "Modifier"), ("", "Plain"))}
  <div class="board">{magic_svg()}</div>
  <ul class="note">
    <li>A quick esc is ⌃Space, Neovim's completion; held, WINKEY2 · Move.</li>
    <li>Right ⌘ and ⌥: HYPER and HHYPER (Apps).</li>
    <li>Caps, esc and left ⌃ time the same as on the Silakka54 (Reference).</li>
  </ul>
</section>

<section data-view="winkey">
  <h2>WINKEY</h2>
  {chips(("look", "Look"), ("move", "Move"), ("held", "Held"), ("dim", "Nothing here"), tone="look")}
  <h3 class="mode"><i class="dot look"></i>WINKEY1 · Look<span class="how">hold `</span></h3>
  <div class="board tone-look">{magic_svg(LOOK_KEYS, {M_GRAVE: "held"}, "Magic Keyboard, WINKEY1")}</div>
  <h3 class="mode"><i class="dot move"></i>WINKEY2 · Move<span class="how">hold esc</span></h3>
  <div class="board tone-move">{magic_svg(MOVE_KEYS, {M_ESC: "held"}, "Magic Keyboard, WINKEY2")}</div>
  <ul class="note">
    <li>WINKEY2 also: Shift + <code>`</code> held, either first.</li>
    <li>Warp: hold esc, then shift, then h j k l.</li>
    <li>A quick <code>`</code> types <code>`</code>; a quick esc is ⌃Space.</li>
  </ul>
</section>

<section data-view="apps">
  <h2>Apps</h2>
  {chips(("app", "HYPER"), ("hhyper", "HHYPER"), ("fn", "fn"), ("kara", "Caps held"), ("held", "Held, or tapped first"),
         ("dim", "Nothing here"), tone="app")}
  <h3 class="mode"><i class="dot app"></i>HYPER<span class="how">tap right ⌘, then a key</span></h3>
  <div class="board tone-app">{magic_svg(HYPER_ON, {M_RCMD: "tap"}, "Magic Keyboard, HYPER", HYPER_APPS)}</div>
  <h3 class="mode"><i class="dot hhyper"></i>HHYPER<span class="how">tap right ⌥, then a key</span></h3>
  <div class="board tone-hhyper">{magic_svg(HHYPER_ON, {M_ROPT: "tap"}, "Magic Keyboard, HHYPER", HHYPER_APPS, "on")}</div>
  <h3 class="mode"><i class="dot fn"></i>fn<span class="how">tap or hold fn, then a key</span></h3>
  <div class="board tone-fn">{magic_svg(FN_OWN, {M_FN: "tap"}, "Magic Keyboard, fn", FN_APPS)}</div>
  <h3 class="mode"><i class="dot kara"></i>Caps held<span class="how">right ⌃, Karabiner's</span></h3>
  <div class="board tone-kara">{magic_svg(CAPS_ON, {M_CAPS: "held"}, "Magic Keyboard, caps held")}</div>
  {APPS_NOTES}
</section>

<section data-view="reference">
  <h2>Karabiner</h2>
  <div class="recipes">{karabiner_rows("magic")}</div>
</section>
</div>

<section data-view="winkey">
  <h2>WINKEY1 · Look and WINKEY2 · Move</h2>
  <p>Look moves the focus and changes the window; Move carries the window and arranges the space. A key names the same place in both.</p>
  <div class="cols">
    <div><h3 class="mode"><i class="dot look"></i>WINKEY1 · Look</h3>{table(LOOK)}</div>
    <div><h3 class="mode"><i class="dot move"></i>WINKEY2 · Move</h3>{table(MOVE)}</div>
  </div>
</section>
</main>
{SCRIPT}
</body>
</html>
"""

for problem in PROBLEMS:
    print("not on the page:", problem)
with open(OUT, "w") as f:
    f.write(page)
print("wrote", OUT, len(page), "bytes")
