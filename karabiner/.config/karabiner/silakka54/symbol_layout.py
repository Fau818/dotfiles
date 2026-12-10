# Score symbol layouts for the Silakka54's R1 layer, from the user's own code, and search for good ones.
#   1. Frequencies: layer symbols and two-symbol sequences per 1000 code characters, weighted Lua 0.4, Python 0.4,
#      Shell 0.2 (their Neovim config, their research, their terminal).
#   2. A key's cost: how hard it is under R1 (the right thumb holds), the left hand nimbler than the right.
#   3. A layout's cost: sum of frequency x key cost, plus same-finger pairs, minus pairs that alternate hands.
#   4. Search: pairs ( ) [ ] { } < > stay side by side, opener on the left; everything else free; random restarts
#      and swaps. Prints the named layouts' scores and the best layouts found.
import collections
import itertools
import json
import random
import subprocess
import sys

REPOS = ["/Users/fau/.config/nvim", "/Users/fau/Documents/Fau/dotfiles", "/Users/fau/Documents/Fau/projects/next_llm",
         "/Users/fau/Documents/Fau/projects/assistant"]
EXT = {".lua": "Lua", ".py": "Python", ".sh": "Shell", ".zsh": "Shell"}
WEIGHT = {"Lua": 0.4, "Python": 0.4, "Shell": 0.2}
SYMS = "()[]{}<>=_-+*/%|&!~^"

count = {lang: [0, collections.Counter(), collections.Counter()] for lang in WEIGHT}
for repo in REPOS:
    for name in subprocess.run(["git", "-C", repo, "ls-files"], capture_output=True, text=True).stdout.split("\n"):
        lang = next((l for e, l in EXT.items() if name.endswith(e)), None)
        if not lang or "/vendor/" in name:
            continue
        try:
            text = open(f"{repo}/{name}", encoding="utf-8").read()
        except (OSError, UnicodeDecodeError):
            continue
        c = count[lang]
        for line in text.split("\n"):
            s = line.strip()  # pairs only where nothing comes between: "x = {" is =, a space, then {
            c[0] += sum(1 for ch in s if not ch.isspace())
            for i, ch in enumerate(s):
                if ch in SYMS:
                    c[1][ch] += 1
                    if i + 1 < len(s) and s[i + 1] in SYMS:
                        c[2][ch + s[i + 1]] += 1
CLOSERS = 0.6  # Neovim's mini.pairs types most closing brackets for you; you type some to step over them
FREQ, PAIR = collections.Counter(), collections.Counter()
for lang, (chars, one, two) in count.items():
    for ch, n in one.items():
        FREQ[ch] += WEIGHT[lang] * n * 1000 / chars * (CLOSERS if ch in ")]}" else 1)
    for p, n in two.items():
        PAIR[p] += WEIGHT[lang] * n * 1000 / chars

# Keys: (hand, finger, row, column on the hand from the outside); cost under R1
KEYS = {  # left hand
    "Q": ("L", "pinky", 1, 1, 2.2), "W": ("L", "ring", 1, 2, 1.7), "E": ("L", "middle", 1, 3, 1.4),
    "R": ("L", "index", 1, 4, 1.5), "T": ("L", "index", 1, 5, 2.0),
    "A": ("L", "pinky", 2, 1, 1.6), "S": ("L", "ring", 2, 2, 1.2), "D": ("L", "middle", 2, 3, 1.0),
    "F": ("L", "index", 2, 4, 1.0), "G": ("L", "index", 2, 5, 1.4),
    "Z": ("L", "pinky", 3, 1, 2.6), "X": ("L", "ring", 3, 2, 2.2), "C": ("L", "middle", 3, 3, 1.8),
    "V": ("L", "index", 3, 4, 1.8), "B": ("L", "index", 3, 5, 2.4),
    # right hand, weaker: its top row (H J K L are the arrows under R1)
    "Y": ("R", "index", 1, 5, 2.6), "U": ("R", "index", 1, 4, 2.2), "I": ("R", "middle", 1, 3, 2.2),
    "O": ("R", "ring", 1, 2, 2.6), "P": ("R", "pinky", 1, 1, 3.4),
}
PAIRS = ["()", "[]", "{}", "<>"]
SINGLES = [ch for ch in SYMS if not any(ch in p for p in PAIRS)]


def cost(layout, detail=False):
    """Expected effort per 1000 code characters: key costs, +1.5 per same-finger pair, -0.3 per hand switch."""
    where = {ch: k for k, ch in layout.items()}
    total = sum(FREQ[ch] * KEYS[k][4] for ch, k in where.items())
    sfb = alt = 0.0
    for p, f in PAIR.items():
        a, b = where.get(p[0]), where.get(p[1])
        if not a or not b or a == b:
            continue
        ka, kb = KEYS[a], KEYS[b]
        if ka[0] == kb[0] and ka[1] == kb[1]:
            sfb += f
        elif ka[0] != kb[0]:
            alt += f
    total += 1.5 * sfb - 0.3 * alt
    return (total, sfb, alt) if detail else total


def adjacent_slots():
    """Key pairs side by side on one row, the outer one first (an opener goes left on the left hand)."""
    rows = collections.defaultdict(list)
    for k, (hand, _, row, col, _) in KEYS.items():
        rows[(hand, row)].append((col, k))
    out = []
    for (hand, row), keys in rows.items():
        keys.sort()
        for (c1, k1), (c2, k2) in zip(keys, keys[1:]):
            out.append((k1, k2) if hand == "L" else (k2, k1))  # left to right as seen
    return out


def search(fixed=None, tries=400, seed=1):
    """Best layouts: pairs on side-by-side keys, singles anywhere; fixed {symbol: key} kept."""
    rnd = random.Random(seed)
    fixed = fixed or {}
    slots = adjacent_slots()
    best = []
    for _ in range(tries):
        layout, used = {}, set()
        for ch, k in fixed.items():
            layout[k] = ch
            used.add(k)
        ok = True
        for p in PAIRS:
            if p[0] in fixed:
                continue
            free = [s for s in slots if s[0] not in used and s[1] not in used]
            if not free:
                ok = False
                break
            s = rnd.choice(free)
            layout[s[0]], layout[s[1]] = p[0], p[1]
            used |= set(s)
        if not ok:
            continue
        rest = [k for k in KEYS if k not in used]
        singles = [ch for ch in SINGLES if ch not in fixed]
        rnd.shuffle(rest)
        for ch, k in zip(singles, rest):
            layout[k] = ch
        # hill-climb: swap two singles, or move a pair to another free slot pair
        cur = cost(layout)
        improved = True
        while improved:
            improved = False
            keys = [k for k, ch in layout.items() if ch in singles] + [k for k in KEYS if k not in layout]
            for a, b in itertools.combinations(keys, 2):
                trial = dict(layout)
                ca, cb = trial.pop(a, None), trial.pop(b, None)
                if ca:
                    trial[b] = ca
                if cb:
                    trial[a] = cb
                c = cost(trial)
                if c < cur - 1e-9:
                    layout, cur, improved = trial, c, True
                    break
            if improved:
                continue
            for p in PAIRS:
                if p[0] in fixed:
                    continue
                pos = {ch: k for k, ch in layout.items()}
                for s in slots:
                    occupied = [layout.get(k) for k in s]
                    if any(o is not None and o not in singles for o in occupied):
                        continue
                    trial = dict(layout)
                    del trial[pos[p[0]]], trial[pos[p[1]]]
                    displaced = [trial.pop(k) for k in s if k in trial]
                    trial[s[0]], trial[s[1]] = p[0], p[1]
                    holes = [k for k in (pos[p[0]], pos[p[1]]) if k not in trial]
                    for ch, k in zip(displaced, holes):
                        trial[k] = ch
                    if len([1 for ch in trial.values()]) != len(SYMS) - 0:
                        continue
                    c = cost(trial)
                    if c < cur - 1e-9:
                        layout, cur, improved = trial, c, True
                        break
                if improved:
                    break
        best.append((cur, tuple(sorted(layout.items()))))
    best = sorted(set(best))[:5]
    return [(c, dict(l)) for c, l in best]


def grid(layout):
    rows = [["Q", "W", "E", "R", "T"], ["A", "S", "D", "F", "G"], ["Z", "X", "C", "V", "B"]]
    out = ["  ".join(layout.get(k, "·") for k in r) for r in rows]
    out[0] += "    |  " + "  ".join(layout.get(k, "·") for k in ["Y", "U", "I", "O", "P"])
    return "\n".join("   " + r for r in out)


NAMED = {
    "today (17:20)": {"Q": "!", "W": "@", "E": "#", "R": "$", "T": "%", "A": "+", "S": "-", "D": "[", "F": "]",
                      "G": "_", "C": "{", "V": "}", "Y": "^", "U": "&", "I": "*", "O": "(", "P": ")"},
    "A (bracket column)": {"Q": "~", "W": "!", "E": "[", "R": "]", "T": "=", "A": "+", "S": "-", "D": "(", "F": ")",
                           "G": "_", "Z": "<", "X": ">", "C": "{", "V": "}", "B": "|", "Y": "^", "U": "&", "I": "*"},
    "G (your groups)": {"Q": "+", "W": "*", "E": "[", "R": "]", "T": "<", "A": "-", "S": "=", "D": "(", "F": ")",
                        "G": "_", "Z": "/", "X": "%", "C": "{", "V": "}", "B": ">",
                        "Y": "^", "U": "&", "I": "|", "O": "!", "P": "~"},
}
if __name__ == "__main__":
    print("frequency per 1000:", "  ".join(f"{ch} {FREQ[ch]:.2f}" for ch, _ in FREQ.most_common()))
    print("pairs per 1000:", "  ".join(f"{p} {f:.2f}" for p, f in PAIR.most_common(30)))
    for name, lay in NAMED.items():
        missing = [ch for ch in SYMS if ch not in lay.values()]
        total, sfb, alt = cost(lay, True)
        print(f"\n{name}: cost {total:.1f} (same finger {sfb:.2f}, hand switches {alt:.2f}); not on the layer: {''.join(missing)}")
        print(grid(lay))
    print("\nbest found, pairs free:")
    for c, lay in search():
        t, sfb, alt = cost(lay, True)
        print(f"  cost {t:.1f} (same finger {sfb:.2f}, switches {alt:.2f})")
        print(grid(lay))


# ─── Second pass: fair comparison and structured candidates ──────────────────
OFF_LAYER = {"/": 3.0}  # a symbol left off the layer: "/" on the base's right bottom row; the rest Shift + a far key
OFF_COST = 3.5


def fair(layout):
    """cost(), plus what the symbols left off the layer cost on the base keyboard."""
    t, sfb, alt = cost(layout, True)
    t += sum(FREQ[ch] * OFF_LAYER.get(ch, OFF_COST) for ch in SYMS if ch not in layout.values())
    return t, sfb, alt


def best_within(base, groups, rounds=3):
    """Fill each group {symbols: keys} by trying every arrangement in turn, the others held, a few rounds."""
    layout = dict(base)
    for syms, keys in groups:  # a first fill
        for ch, k in zip(syms, keys):
            layout[k] = ch
    for _ in range(rounds):
        for syms, keys in groups:
            best = None
            for perm in itertools.permutations(syms):
                trial = dict(layout)
                for ch, k in zip(perm, keys):
                    trial[k] = ch
                c = fair(trial)[0]
                if best is None or c < best[0]:
                    best = (c, trial)
            layout = best[1]
    return layout


def digits_per_1000():
    n = chars = 0
    for repo in REPOS:
        for name in subprocess.run(["git", "-C", repo, "ls-files"], capture_output=True, text=True).stdout.split("\n"):
            lang = next((l for e, l in EXT.items() if name.endswith(e)), None)
            if not lang:
                continue
            try:
                text = open(f"{repo}/{name}", encoding="utf-8").read()
            except (OSError, UnicodeDecodeError):
                continue
            chars += sum(1 for ch in text if not ch.isspace())
            n += sum(1 for ch in text if ch.isdigit())
    return n * 1000 / chars


if len(sys.argv) > 1 and sys.argv[1] == "second":
    print(f"digits per 1000: {digits_per_1000():.1f}")
    BRACKETS = {"D": "(", "F": ")", "E": "[", "R": "]", "C": "{", "V": "}"}
    RIGHT = list("YUIOP")
    cands = {}
    cands["today (17:20), = on M"] = NAMED["today (17:20)"]
    cands["A"] = NAMED["A (bracket column)"]
    cands["G, your groups as posted"] = NAMED["G (your groups)"]
    # H1: bracket column; the home row's ends take = _ -; math + * / % and < > on the left's outer keys and T B;
    #     logic on the right hand's top row
    cands["H1: bracket column, = _ - at the ends"] = best_within(BRACKETS, [
        ("=_-", ["A", "S", "G"]), ("+*/%<>", ["Q", "W", "T", "Z", "X", "B"]), ("&|!~^", RIGHT)])
    # H2: ( ) to the outer home keys, = _ - on D F G (the computed best's idea), [ ] { } above and below ( )
    base2 = {"A": "(", "S": ")", "W": "[", "E": "]", "X": "{", "C": "}"}
    cands["H2: ( ) outside, = _ - on D F G"] = best_within(base2, [
        ("=_-", ["D", "F", "G"]), ("+*/%<>", ["Q", "R", "T", "Z", "V", "B"]), ("&|!~^", RIGHT)])
    # H3: like H1, < > kept as a pair on Z X
    cands["H3: bracket column, < > on Z X"] = best_within(dict(BRACKETS, Z="<", X=">"), [
        ("=_-", ["A", "S", "G"]), ("+*/%", ["Q", "W", "T", "B"]), ("&|!~^", RIGHT)])
    floor = min(fair(l)[0] for _, l in search(tries=300))
    print(f"computed floor (pairs side by side, nothing else fixed): {floor:.1f}")
    for name, lay in cands.items():
        t, sfb, alt = fair(lay)
        print(f"\n{name}: {t:.1f} (+{(t / floor - 1) * 100:.1f}% over the floor; same finger {sfb:.2f}, switches {alt:.2f})")
        print(grid(lay))
    json.dump({k: v for k, v in cands.items()}, open("candidates.json", "w"), ensure_ascii=False, indent=1)


if len(sys.argv) > 1 and sys.argv[1] == "final":
    BR = {"D": "(", "F": ")", "E": "[", "R": "]", "C": "{", "V": "}", "Z": "<", "X": ">", "Y": "^", "U": "&"}
    H = best_within(BR, [("=_-", ["A", "S", "G"]), ("+*/%", ["Q", "W", "T", "B"]), ("|!~", ["I", "O", "P"])])
    floor_lay = min(search(tries=300), key=lambda cl: fair(cl[1])[0])[1]
    floor = fair(floor_lay)[0]
    out = {"H": H, "G": NAMED["G (your groups)"], "best": floor_lay, "today": NAMED["today (17:20)"],
           "A": NAMED["A (bracket column)"]}
    for name, lay in out.items():
        t, sfb, alt = fair(lay)
        print(f"{name}: {t:.1f} (+{(t / floor - 1) * 100:.1f}%; same finger {sfb:.2f}, switches {alt:.2f})")
        print(grid(lay))
    per_lang = {}
    for lang, (chars, one, two) in count.items():
        per_lang[lang] = {ch: round(n * 1000 / chars, 1) for ch, n in one.items()}
    json.dump({"layouts": out, "freq": {ch: round(f, 2) for ch, f in FREQ.most_common()},
               "per_lang": per_lang, "chars": {lang: c[0] for lang, c in count.items()},
               "scores": {name: [round(x, 2) for x in fair(lay)] for name, lay in out.items()}, "floor": round(floor, 2)},
              open("final.json", "w"), ensure_ascii=False, indent=1)


if len(sys.argv) > 1 and sys.argv[1] == "yours":
    # The user's groups held: brackets in the middle columns, math in the outer 2 x 3 block, < _ > in the index's
    # stretch column, logic on the right hand's top row; only the order inside each group is searched
    BR = {"E": "[", "R": "]", "D": "(", "F": ")", "C": "{", "V": "}"}
    for label, logic in (("logic free", ("^&|!~", list("YUIOP"))), ("^ & kept on Y U", ("|!~", list("IOP")))):
        base = dict(BR) if label == "logic free" else dict(BR, Y="^", U="&")
        lay = best_within(base, [("+-*/%=", list("QWASZX")), ("<_>", list("TGB")), logic])
        t, sfb, alt = fair(lay)
        print(f"yours, tuned ({label}): {t:.1f} (+{(t / 137.84 - 1) * 100:.1f}%; same finger {sfb:.2f}, switches {alt:.2f})")
        print(grid(lay))


if len(sys.argv) > 1 and sys.argv[1] == "tuned":
    tuned = {"Q": "+", "W": "/", "E": "[", "R": "]", "T": "<", "A": "-", "S": "=", "D": "(", "F": ")", "G": "_",
             "Z": "%", "X": "*", "C": "{", "V": "}", "B": ">", "Y": "^", "U": "&", "I": "|", "O": "!", "P": "~"}
    for name, lay in (("tuned, < on T", tuned), ("posted", NAMED["G (your groups)"])):
        t, sfb, alt = fair(lay)
        print(f"{name}: {t:.1f} (+{(t / 137.84 - 1) * 100:.1f}%), same finger {sfb:.2f}, switches {alt:.2f}")


# ─── Third pass (12-07): everything the left hand needs, on 17 left keys ──────────
KEYS.update({"Under`": ("L", "pinky", 1, 0, 2.6), "5": ("L", "index", 0, 5, 2.8),
             "N": ("R", "index", 3, 5, 3.0), "M": ("R", "index", 3, 4, 2.7)})
LEFT17 = ["Under`", "5", "Q", "W", "E", "R", "T", "A", "S", "D", "F", "G", "Z", "X", "C", "V", "B"]
ROWS = {(KEYS[k][0], KEYS[k][2]): None for k in KEYS}


def side_by_side(a, b):
    """Whether key b is right beside key a, to its right as seen."""
    ha, _, ra, ca, _ = KEYS[a]
    hb, _, rb, cb, _ = KEYS[b]
    if ha != hb or ra != rb:
        return False
    return cb == ca + 1 if ha == "L" else cb == ca - 1


def search2(fixed, symbols, keys, tries=300, seed=7):
    """Place symbols on keys, fixed held, pairs among them side by side (opener left); random starts and swaps."""
    rnd = random.Random(seed)
    pairs = [p for p in PAIRS if p[0] in symbols]
    singles = [ch for ch in symbols if not any(ch in p for p in pairs)]
    slots = [(a, b) for a in keys for b in keys if side_by_side(a, b)]
    best = None
    for _ in range(tries):
        lay, used = dict(fixed), set()
        ok = True
        for p in pairs:
            free = [s for s in slots if s[0] not in used and s[1] not in used]
            if not free:
                ok = False
                break
            s = rnd.choice(free)
            lay[s[0]], lay[s[1]] = p[0], p[1]
            used |= set(s)
        if not ok:
            continue
        rest = [k for k in keys if k not in used]
        rnd.shuffle(rest)
        for ch, k in zip(singles, rest):
            lay[k] = ch
        cur = fair(lay)[0]
        improved = True
        while improved:
            improved = False
            movable = [k for k in keys if lay.get(k) in singles or k not in lay]
            for a, b in itertools.combinations(movable, 2):
                trial = dict(lay)
                ca, cb = trial.pop(a, None), trial.pop(b, None)
                if ca:
                    trial[b] = ca
                if cb:
                    trial[a] = cb
                c = fair(trial)[0]
                if c < cur - 1e-9:
                    lay, cur, improved = trial, c, True
                    break
            if improved:
                continue
            pos = {ch: k for k, ch in lay.items()}
            for p in pairs:  # move a pair to free slots, or swap it with singles there
                for s in slots:
                    if any(lay.get(k) and lay[k] not in singles for k in s):
                        continue
                    trial = dict(lay)
                    old = (pos[p[0]], pos[p[1]])
                    del trial[old[0]], trial[old[1]]
                    displaced = [trial.pop(k) for k in s if k in trial]
                    trial[s[0]], trial[s[1]] = p
                    for ch, k in zip(displaced, [k for k in old if k not in trial]):
                        trial[k] = ch
                    c = fair(trial)[0]
                    if c < cur - 1e-9:
                        lay, cur, improved = trial, c, True
                        break
                if improved:
                    break
        if best is None or cur < best[0]:
            best = (cur, lay)
    return best[1]


def grid17(lay):
    rows = [["5"], ["Under`", "Q", "W", "E", "R", "T"], ["A", "S", "D", "F", "G"], ["Z", "X", "C", "V", "B"]]
    right = [["Y", "U", "I", "O", "P"], ["N", "M"]]
    out = [" " * 22 + lay.get("5", "·") + "   (5)"]
    out.append("  ".join(lay.get(k, "·") for k in rows[1]) + "    | " + "  ".join(lay.get(k, "·") for k in right[0]))
    out.append("   " + "  ".join(lay.get(k, "·") for k in rows[2]))
    out.append("   " + "  ".join(lay.get(k, "·") for k in rows[3]) + "       | " + "  ".join(lay.get(k, "·") for k in right[1]))
    return "\n".join("   " + r for r in out)


if len(sys.argv) > 1 and sys.argv[1] == "third":
    LOGIC = {"Y": "^", "U": "&", "I": "|"}
    LEFT_SYMS = "()[]{}=!~<>+-_*/%"
    found = {}
    found["column: [ ] ( ) { } down the middle"] = search2(
        dict(LOGIC, E="[", R="]", D="(", F=")", C="{", V="}"), "=!~<>+-_*/%", [k for k in LEFT17 if k not in "ERDFCV"])
    found["block: brackets on the outer columns"] = search2(
        dict(LOGIC, Q="[", W="]", A="(", S=")", Z="{", X="}"), "=!~<>+-_*/%",
        [k for k in LEFT17 if k not in ("Q", "W", "A", "S", "Z", "X")])
    found["free: pairs side by side, nothing else held"] = search2(LOGIC, LEFT_SYMS, LEFT17)
    found["mnemonic: letters for meaning"] = {
        "Q": "[", "W": "]", "E": "=", "R": "%", "T": "~", "A": "&", "S": "*", "D": "/", "F": "<", "G": ">",
        "X": "^", "C": "{", "V": "}", "B": "(", "N": ")", "U": "_", "I": "!", "O": "|", "P": "+", "M": "-"}
    for name, lay in found.items():
        t, sfb, alt = fair(lay)
        print(f"\n{name}: {t:.1f} (+{(t / 137.84 - 1) * 100:.1f}% over 12-06's best; same finger {sfb:.2f}, switches {alt:.2f})")
        print(grid17(lay))
    json.dump(found, open("third.json", "w"), ensure_ascii=False, indent=1)


# The user's own weight on the = family (12-06: "我不希望~! 和 = 不在一边"): each of these counts as if typed
# 0.6 times per 1000 at least, with one finger twice +1.5 and a top-to-bottom jump +0.8
COMFORT = ["!=", "~=", "<=", ">=", "+=", "-=", "=>", "->"]


_fair0 = fair  # the plain score, kept for felt() while a search swaps fair out


def felt(layout):
    t = _fair0(layout)[0]
    where = {ch: k for k, ch in layout.items()}
    for p in COMFORT:
        a, b = where.get(p[0]), where.get(p[1])
        if not a or not b:
            continue
        ka, kb = KEYS[a], KEYS[b]
        same = ka[0] == kb[0] and ka[1] == kb[1] and a != b
        jump = ka[0] == kb[0] and abs(ka[2] - kb[2]) >= 2
        t += 0.6 * (1.5 * same + 0.8 * jump)
    return t


if len(sys.argv) > 1 and sys.argv[1] == "fourth":
    fair_plain = fair
    LOGIC = {"Y": "^", "U": "&", "I": "|"}

    def run(fixed, syms, keys):
        global fair
        saved = fair
        fair = lambda lay: (felt(lay), *saved(lay)[1:])  # noqa: E731 - search by felt effort
        try:
            return search2(fixed, syms, keys, tries=400)
        finally:
            fair = saved
    found = {
        "column": run(dict(LOGIC, E="[", R="]", D="(", F=")", C="{", V="}"), "=!~<>+-_*/%",
                      [k for k in LEFT17 if k not in "ERDFCV"]),
        "free": run(LOGIC, "()[]{}=!~<>+-_*/%", LEFT17),
        "equals on D": run(dict(LOGIC, D="="), "()[]{}!~<>+-_*/%", [k for k in LEFT17 if k != "D"]),
    }
    for name, lay in found.items():
        t, sfb, alt = fair_plain(lay)
        print(f"\n{name}: effort {t:.1f} (+{(t / 137.84 - 1) * 100:.1f}%), felt {felt(lay):.1f}; same finger {sfb:.2f}")
        print(grid17(lay))
        where = {ch: k for k, ch in lay.items()}
        print("   " + "  ".join(f"{p}: {where[p[0]]}→{where[p[1]]}" for p in COMFORT))
    json.dump(found, open("fourth.json", "w"), ensure_ascii=False, indent=1)


if len(sys.argv) > 1 and sys.argv[1] == "edge":
    # Closers on the left hand's inner edge (T G B), openers on the middle finger (E D C): the index column free
    LOGIC = {"Y": "^", "U": "&", "I": "|"}
    saved = fair
    fair = lambda lay: (felt(lay), *saved(lay)[1:])  # noqa: E731
    fixed = dict(LOGIC, E="[", D="(", C="{", T="]", G=")", B="}")
    keys = [k for k in LEFT17 if k not in "EDCTGB"]
    lay = search2(fixed, "=!~<>+-_*/%", keys, tries=400)
    fair = saved
    t, sfb, alt = fair(lay)
    print(f"edge: effort {t:.1f} (+{(t / 138.7 - 1) * 100:.1f}% over the hub), felt {felt(lay):.1f}, same finger {sfb:.2f}")
    print(grid17(lay))
    where = {ch: k for k, ch in lay.items()}
    print("   " + "  ".join(f"{p}: {where[p[0]]}→{where[p[1]]}" for p in COMFORT + ["()", "[]", "{}"]))
    print(json.dumps(lay, ensure_ascii=False))


if len(sys.argv) > 1 and sys.argv[1] == "frame":
    LOGIC = {"Y": "^", "U": "&", "I": "|"}
    frame2 = dict(LOGIC, **{"5": "%", "Under`": "<", "Q": ">", "W": "!", "E": "[", "R": "_", "T": "]",
                            "A": "+", "S": "-", "D": "(", "F": "=", "G": ")",
                            "Z": "*", "X": "~", "C": "{", "V": "/", "B": "}"})
    saved = fair
    fair = lambda lay: (felt(lay), *saved(lay)[1:])  # noqa: E731
    searched = search2(dict(LOGIC, E="[", D="(", C="{", T="]", G=")", B="}", F="="), "!~<>+-_*/%",
                       [k for k in LEFT17 if k not in "EDCTGBF"], tries=400)
    fair = saved
    for name, lay in (("frame, as drawn", frame2), ("frame, = on F, rest searched", searched)):
        t, sfb, alt = fair(lay)
        where = {ch: k for k, ch in lay.items()}
        print(f"{name}: effort {t:.1f} (+{(t / 138.7 - 1) * 100:.1f}% over the hub), felt {felt(lay):.1f}, same finger {sfb:.2f}")
        print(grid17(lay))
        print("   " + "  ".join(f"{p}: {where[p[0]]}→{where[p[1]]}" for p in COMFORT))
        print(json.dumps(lay, ensure_ascii=False))
