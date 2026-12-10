# Silakka54 and the Karabiner rules

The keyboard arrived on 2026-11-30 and has the macOS layout below. The plan of 11-21 and its open steps follow.

## Keyboard

- Silakka54 (AliExpress "Complete keyboard" version): wired split, 54 keys, column-staggered.
- Per side: a 6×4 grid (with a number row) and 3 thumb keys. The halves connect with USB-C to USB-C.
- RP2040 Zero running the stock Silakka54 QMK firmware with Vial (VIA protocol 9, Vial 6): remap live in
  the Vial app or at vial.rocks (Chrome or Edge), no reflashing. USB id: VID 0xFEED, PID 0x1212.
- MX hot-swap sockets, Gray Wood linear switches (40 gf), FR4 plates.
- The keymap and QMK settings are saved in the half plugged into the Mac. The other half keeps its own
  (stock) copy, so after switching halves, run `silakka54/vial.py apply silakka54/macos.json`.

## Needs

- Coming from an Apple Magic Keyboard; first split keyboard.
- Heavy Neovim user (Python, C/C++, Lua), so `{} () =` must stay easy.
- Uses cmd+number a lot to switch tabs; keep a number row.

## Layout (2026-12-01)

The keyboard does what it does as well as Karabiner (the user's rule: in hardware whatever can be): the
layer key and the layout. Karabiner, shared by both keyboards, keeps what only it can do (combos mixing left
and right modifiers, fn, launching apps, per-app rules) and what it does better (Tab, caps, left ctrl, Esc).

```
Layer 0
`         1     2     3     4     5           6     7     8     9     0     Lock
fn/Sym    Q     W     E     R     T           Y     U     I     O     P     \
Esc/RCtl  A     S     D     F     G           H     J     K     L     ;     '
Sft(F18)  Z     X     C     V     B           N     M     ,     .     /     fn(F19)
                      LCmd  LOpt  Spc/Sft     Ent/MO1 Bspc TD(0)

Layer 1, while Ent/MO1 is held or Lock has locked it (blank: as on layer 0; @ is cmd, ~ is opt)
Esc       F1    F2    F3    F4    F5          F6    F7    F8    F9    F10
                _     [     ]     |           @Left ~Left ~Rght @Rght
Caps/LCtl +     -     (     )     =           Left  Down  Up    Right       F12
                      {     }                                             F11

Layer 1's left-hand symbols live on layer 2, which comes on with layer 1 and while fn/Sym is held.
Lock (QK_USER_2) locks layer 1 with QMK's Layer Lock; caps alone unlocks it, sending nothing.
fn/Sym (QK_USER_3) is F19 (Karabiner's fn) while down, plus layer 2. TD(0) sends QK_USER_0/1 (right cmd/opt).
```

Since 12-06 09:30 ("你之前提到的新布局写一下吧"): layer 1's left hand keeps one copy of each symbol the board
lacks (`_` added on W), its right hand is a navigation block (line and word jumps, arrows; volume stays F12 over
F11 in the outer column: "音量啥的按照我之前的那个设置走啊"), the top-right key toggles layer 3 (purple LED) for one hand, and 右3 is tap dance 0 (tap or
hold right cmd, HYPER; two taps right option, HHYPER). Karabiner adds fn + 1-4 (brightness, volume) and
fn + h j k l (ctrl + h j k l, Neovim's window keys). Since the 12-06 11:54 flash ("让她们一样", "esc可以退出layer的lock",
"单按的时候是fn呢 按住了当MO2"): the top-right locks layer 1 itself, the key under `` ` `` is fn with layer 1's
left-hand symbols, L1's chord term is 150 ms, and R3's tap dance goes through the firmware (its 10:28 stuck
HYPER fixed). What follows is the history before that.

The thumbs since 12-05 17:13 ("按我的来 L1 shift R1 MOD key"): 左1 is Space on a tap and shift held
(`LSFT_T(KC_SPC)`), 左2 option with Tab on a lone tap, 左3 cmd with cmd+Space on a lone tap (both keyboards;
Mission Control lost its key), 右1 Enter on a tap and MO(1) held (`LT(1, KC_ENT)`: layer 1 with any key at
once, "其实如果改成R1是MO了 误触会少很多吧？"), 右2 Bspc, 右3 HYPER; HHYPER was 右1 + 左3 until 12-06, two taps of 右3 since. Before that, from 12-01:

The user counts thumb keys from the middle: 左1 is Space on a tap and MO(1) when held (`LT(1, KC_SPC)`,
12-01), 左2 shift, 左3 cmd; 右1 Enter, 右2 Bspc, 右3 HYPER (12-02), and HHYPER with the layer key, two thumbs.
Shift is on 左2 for Neovim's H/J/K/L (^, 5j, 5k, g_), Tab (held: option) under `` ` `` (12-02); on 12-04
they swapped for a few hours ("我想说L2改opt") and came back ("shift 还是该回去吧"), and a lone tap of 左2 became
Tab ("让这个键按一下是tab如何？", "也做一下吧"; Karabiner, below). The bottom-left corner is a second pinky shift
(12-02, for layer 1's symbols) that since 12-04 sends F18, which Karabiner holds as left shift and turns into
caps lock, an input switch, on a lone tap (the user: "左下角的shift 改成单点切换输入法 按住了才是shift"). Its
shift goes out at once. It was lazy for a few hours on 12-04, until a side agent's untested claim that a lazy
shift misses trackpad clicks; on 12-05 Karabiner-EventViewer showed a lazy fn sent on a click, so it doesn't. With
a digit it's ctrl + digit since 12-05 ("左下角加数字 就是ctrl数字吧 别的还是shift"; variable `f18_held`): caps
held is right ctrl, whose digits are F-keys, and left ctrl was only on layer 1, so ctrl+1 had no key. Only
with no other modifier: with cmd held it made cmd + shift + 4 (screenshot) into ctrl + cmd + 4, Lunar's
brightness 100% ("屏幕的亮度突然改了很大", 12-05 noon). fn moved
to the bottom-right (12-02), where its
launchers a s d q t w, all left-hand, become two-hand chords. The layer key is a left thumb because layer 1
was typed with the right hand: U I O P were `- = [ ]` (the user's choice), Y U I O since 12-04 ("之前的uiop
能不能左挪一下 变成yuio"). Layer 1's left letters were cmd + letter from 12-02 until 12-04 ("L1还是好好的当
MO吧"); since then ("我们可以试一下 照你这个排列括号") they hold `[ ]` on E R, `( )` on D F, `{ }` on C V (middle
finger opens, index closes; square above curly since that night, as on the right hand: "换吧"), `|` on G,
`+ -` on A S ("a+ s-") and `=` on T ("t ="), with `_ + { }` right under `- = [ ]` on N M , . ("确实 nm吧",
",{  .}"), all without shift ("括号其实蛮难打的", "加号现在其实也挺难打的":
`_ + { } |` had taken the bottom-left shift with L1). Layer 1's R1 is cmd + Space ("让L1+R1触发 ... cmd+空格":
L3 + L1 was one thumb on two keys); a quick Space then Enter with Enter let go first opens it too. Layer 0's
key right of P is `\` (12-02, was `=`): Chinese input types `、` with it, so `=` lives only on layer 1 now. F12 and F11,
volume up and down, are stacked in the bottom-right corner, up on top (12-02). The top-right key was `-` and
is OSL(1) since 12-04, after TG(1) and TT(1) the same day (the user: "右上角的这个按键用来切换Mo吧", "锁住吧",
"按住才是mo 松开返回", then "点一下是单次有效吧"): held, layer 1 until let go; tapped, layer 1 for the next key
only (one-shot timeout 5 s; the five-tap lock, QMK setting 5, is 0 since 12-04: "取消一下什么连续点按
锁定一类的东西"). The lock was dropped after I said no
light shows it, but the keyboard has had one all along ("其实一直都是有灯提示的呀"): it runs the maker's
`vial_led` keymap (github.com/Squalius-cephalus/silakka54, `firmware/keymaps/vial_led`: 8 layers, as ours
reports), whose RP2040 LED shows the layer, off on layer 0 and blue on layer 1, and red for caps lock; it also
builds in Caps Word and Layer Lock. `-` is on layer 1 only.

On layer 1 a modifier's key stays that modifier: what a key gives depends only on whether MO(1) is down, so
with fn under shift on layer 1, shift and MO(1) gave `{` or `[` by which went down first (12-01). fn is F19 on
layer 0 (it was MO(1) + G, too awkward to tap in time). The user doesn't use paging keys or Delete,
so layer 1 has none, and no right shift either.

In the keyboard:
- Two tap-hold thumbs since 12-05 17:13, 左1 Space/shift and 右1 Enter/MO(1), with our firmware's rules
  (`silakka54/firmware/README.md`). Until then Space was the one tap-hold key, `LT(1, KC_SPC)`.
- ctrl+h/j/k/l on layer 1 are Neovim's window keys: caps plus hjkl gives arrows.

In Karabiner, for both keyboards:
- Caps: a tap is Esc, held is right ctrl at once (Esc only if no other key went down, within 250 ms); left
  ctrl alone is caps lock. The Silakka54 sends caps lock there, and left ctrl on layer 1, as the Magic does.
  As Vial mod-taps (11-30..12-01) they took the Permissive Hold chosen for Space, so a ctrl chord with caps
  let go first gave Esc, letter. Without Karabiner (another computer) the key is a plain caps lock.
- Caps lock switches the input source (macOS's `TISRomanSwitchState` 1), and macOS ignores one pressed too
  briefly (accidental-keystroke prevention), so the caps lock outputs (left ctrl alone, right ctrl + space, the
  bottom-left key alone) hold it (`hold_down_milliseconds`; a `to` also needs `vk_none`). QMK held its own
  tapped caps lock 80 ms (`TAP_HOLD_CAPS_DELAY`); without the hold, input switching failed more often once
  caps moved (12-01), so 100 ms from 12-02. Keys typed meanwhile wait behind it. On 12-04 night typing right
  after a switch stalled on both keyboards ("切过去了立马打字就是会卡"); 30 ms changed nothing, and a restart
  of the Mac (6 days up) cured it, so the hold is 100 ms again ("你要不然还是改成 0.1吧").
- The Silakka54 sends a tapped Space only as it comes up, so caps + Space struck together came out as Esc and a
  space. A Vial combo (12-02) catches the two going down within 200 ms (the combo time; 50 still missed
  some, and 100 until 12-04 night, when Esc + a space came out for presses 0.1-0.2 s apart), in either
  order, and sends right ctrl + space when either comes up or the 200 ms pass (host tests, 12-04); held
  slower, hold caps, tap Space, let go of caps. The cost: Esc still down when Space goes down, within
  200 ms, switches the input source instead (Neovim's leader).
- Tab (under `` ` ``): a tap is Tab, held is left option, and under cmd or shift it stays a plain Tab.
  A Vial mod-tap can't see those modifiers: cmd+Tab fired only on release, and held it became option (12-01).
  Tab first, then shift, with no other key is shift+tab too, sent as shift comes up (12-01: "不管怎么按");
  with a key after them it stays option+shift, as Neovim's `<A-N>` needs.
- 左2, the Silakka54's thumb option (its one `device_if` rule; shift until 12-05 17:13): option at once, a
  lone tap within 200 ms is Tab, and while it's down Tab counts as held (`tab_held`), so the bottom-left shift
  alone then gives shift+Tab; under cmd or shift (any modifier) the tap is cmd+Tab or shift+Tab.
- What right ctrl does with a key: hjkl arrows, digits F1–F10, space caps lock, kitty's ctrl+s.
- The two WINKEYs (12-01; skhdrc says what each key does): holding `` ` `` is WINKEY1, "look", and holding
  Esc, or shift + `` ` `` in either order (12-03), is WINKEY2, "move"; on the Silakka54, 左1 held + `` ` `` (左2 until 12-05 17:13).
  Its Esc is MO(1) + `` ` ``: hold MO(1) a moment (200 ms), hold `` ` ``, let go of MO(1), then press the key
  (with MO(1) still down, digits, hjkl and p send their layer-1 keys). `[ ]` live on layer 1, so WINKEY +
  MO(1) + O/P, or a tap of the top-right OSL(1) key before O/P, is the space key. A tap
  of Esc sends ctrl+space, which the user uses to open Neovim's completion menu (blink.cmp); macOS's
  input-source shortcuts are off, so it switches no input source. Keep it.
- RCmd (右3) is HYPER and ROpt (two quick taps of 右3, a Vial tap dance, since 12-06) HHYPER; fn is F19, the
  bottom-right key and the key under `` ` ``; with fn, 1-4 are brightness and volume and h j k l ctrl + h j k l. Since 12-05 the key under `` ` `` is a
  second fn (F19), for the left hand while the right drags a window on the trackpad (yabai's `mouse_modifier
  fn`). fn stays lazy: sent at once for a few minutes on 12-05 on my guess that a lazy fn never reaches the
  drag, then lazy again, and the user's test showed it does ("确实 lazy的fn可以被鼠标正常trigger").
  Their taps are sticky: let go of MO(1) before the app's letter, or layer 1 may take it (M was `{`, 12-01).
  A tap counts only within Karabiner's 125 ms, so through MO(1) let go quickly (the user kept 125 ms, 12-01).
- LCmd alone is cmd+Space (Mission Control until 12-05 17:13): a mod-tap cmd would come late for cmd+click.
- F1–F12 act as the Magic Keyboard's top row, fn for the plain F-keys. The Silakka54's own F3 and F4
  (layer 1's 3 and 4) are volume down and up instead (12-03, "mo+3/4调节音量"): a per-device
  `fn_function_keys` setting in the profile's `devices`, so the Magic Keyboard keeps Mission Control there.

The Silakka54's own are the F18 and F19 rules, 左2's Tab (the one `device_if` rule) and that F3/F4 setting
(vendor 65261, product 4626).

`silakka54/` holds `vial.py` (dump or apply the keymap, combos and QMK settings without the Vial app),
`stock.json` (as it came), `macos.json` (this layout), and `keymap_page.py`, which renders `keymap.html`:
both keyboards key by key, also published at https://claude.ai/artifact/EVDhm9Xv79zYhsPTtYenZm. Its
legends are written by hand, so a keymap change means editing them, rendering again and republishing.

## Catches

- Karabiner grabs only the Silakka54's boot keyboard interface. The other one also carries the mouse keys, so
  Karabiner leaves it alone as a pointing device. Keep NKRO off (Vial: QMK Settings, Magic): with NKRO on,
  keys would arrive through that other interface and skip every rule.
- Spare keys: F13 is free again, F18 is the bottom-left shift, F19 is fn, and nothing may send F20 (kitty's pane mode).
- One QMK keycode carries a single left/right flag for all its modifiers, so it can't mix sides, and QMK's
  Hyper is all left-hand: HYPER, HHYPER and the WINKEYs stay in Karabiner.
- Letting go of a layer key too early can turn cmd+(layer)+q into a real cmd+q.

## Next (12-02; continue from here)

1. Decided: caps went back to Karabiner (12-01). 右3 became HYPER, HHYPER on layer 1, F11/F12 are stacked in
   the bottom-right, shift is on 左2 with Tab under `` ` `` (12-02). WINKEY1 + Space cycles a window's size
   (60%, 85%, the whole screen) and WINKEY1 + digits focus the stack again; pip lost its key (it needs the SA).
   Layer 1's left-hand letters are cmd + letter, all but Q (the user: "cmd w t r 很多的按键方便一些"), and
   layer 1's Tab is cmd + Tab (one switch to the last app: QMK lets go of cmd with the key, so picking further
   apps takes 左3's cmd held over Tab). Layer 1's Bspc is cmd + Bspc. On 12-04 a Space→Bspc thumb roll (Bspc
   tapped while Space is still down) was found deleting whole lines ("快速敲击del…会多删除很多东西"); I made
   it plain without asking, the user wanted it kept ("L1 del还挺好用的"), so it is back. Fix for the roll, in
   our firmware: count Space then Bspc as two taps unless Space was down 0.2 s first. The risk: Space let go
   after a letter (Permissive Hold) turns a typed " w" into cmd+w; Q stays out for that. A pinky shift went into the
   bottom-left and fn to the bottom-right in place of the second HYPER (the user: "加一个小指的shift吧
   那个位置放hyper没什么用"); a right shift there would make `}` awkward, P being the right pinky's own column.
   Shelved: fn on 右3, fn + `` ` `` as the Magic's Esc, and the one-key terminal prefix (its key went to fn).
2. Feedback (12-01): Esc is "not that easy to trigger". Cause not yet known: the 1u caps key's reach, a tap
   past 250 ms (the caps rule's own timeout can grow now), or MO(1) let go too soon in MO(1) + `` ` ``.
3. Our own firmware (12-04, "开始做吧"): `silakka54/firmware/README.md` says what changed and why, how to
   build, test, flash and roll back (the user: "单独做的这些改动 也会在一个文档里有说明 避免未来忘了"). Both
   halves run it (the name, the LED at a quarter: "这个mo的灯有点太亮了", at a fifth since 12-06 09:20, layer 4 #9999ff); since 12-05 14:38, Space (L1) with
   another key is layer 1 when the key comes after 150 ms of Space (the chord term), when Space is still down
   as the key comes up (the linger time: 50, then 25, then 1 ms, "还是偏向符号吧"), or when both are still down
   at the chord term (L1 + a: "如果让L1a 触发尽可能舒服呢？"); else a space and the key (Neovim's leader:
   "我需要space e 而不是括号，在我快速点按的时候"; "括号一定是我按住了L1 然后才打印的"). All from two timing
   tests of the user's presses. H J K L want Space to outlast them by 50 ms and count both down only past
   300 ms ("加保护"); Bspc only after 250 ms; alone, a space within the tapping term (300) and nothing after
   ("L1如果按的时间很长 就不要再发送空格了"). The linger time and the chord term are Vial's Flow Tap and Quick
   Tap Term settings (QMK settings 27 and 25), tunable without flashing. `test.sh` runs the host tests on QMK's
   own tap-hold code; they found that Chordal Hold left Space stuck, so QMK setting 26 is off. Each flash
   wipes Vial's data: `flash.sh` flashes and writes both halves back, saying on screen in English when to
   switch the cable ("提示啥的都用英文吧"; vial.py runs with `uv run --script`). No timing tells a quick
   Space-a from L1 + a let go together ("它没办法区分我是要空格还是mo1"); the user chose to lean to the symbol
   over a layer key that never types (R3, HYPER moving to the top-right key).
   Since 12-05 17:13 the same rules serve 左1, Space/shift, leaning to the space (linger 50 ms, chord 200 ms),
   and 右1, Enter/MO(1), is layer 1 with any key at once (an early let-go would send Enter); 22 host tests.
   Dropped: a bootloader key ("按reset也不麻烦"), a light for a pending one-shot layer, and L1 + click as cmd
   + click, L1 + Tab cycling apps and a cmd-letter rule ("L1还是好好的当MO吧").
4. Not yet tried by hand: the layer/space key (Permissive Hold), caps tapped and held and a quick ctrl+c,
   fn in the bottom-left corner (tap within 125 ms, then a letter), HYPER on 右3, HHYPER
   (layer key + bottom-right, let go of the layer key before the letter), brackets on layer 1, cmd+Tab,
   Tab then shift (shift+tab) and Tab, shift, n (`<A-N>`), Tab held with the user's Alt bindings
   (Unicode Hex Input types nothing for option + a letter), shift on 左2, WINKEY1 + Space's size cycle,
   左2's lone tap as Tab (and whether a lone shift flips Pinyin: no Shift setting shows in its prefs),
   shift + a trackpad click with 左2 and with the bottom-left key.
5. Keys pressed together without a fixed order (12-04: "这些都不应强制依赖顺序", then "要改的改吧 我同意"):
   Vial combos L1 + R1 (cmd + Space) and L1 + R3 (HHYPER, both may stay down for the letter), either first
   within the combo time (100 ms), and a Karabiner rule: Tab held, then the bottom-left shift alone, is
   shift+Tab. Already order-free: shift + Tab, caps + Space, shift + `` ` ``, modifiers among themselves.
   Left alone: L1 before a layer key, cmd+shift (L2 and L3 share the left thumb), warp's shift order. The
   L1 + R1 combo fires when Chinese input's Space and Enter overlap; it goes with the new build (item 3).
   L1 + R3 went with the thumbs of 12-05 17:13 (HHYPER is 右1 + 左3).
6. The symbols, redesigned once the user is used to the new shift (12-05: "先搞一个版本出来吧 也让我适应一下
   shift新位置的情况"): one copy of each ("我觉得应该设计好 保留一份就够了"), brackets and plus and minus
   first. Their ideas: Tab under `` ` ``, its option now on 左2, and caps (Esc/ctrl) as layer keys, with ctrl
   + c still to place ("唯一需要考虑的问题就是c-c这些怎么trigger好一些"), or A held as a layer ("homekey做分层").
   Drafted 12-05 night after a survey of others' layouts (its sources are on the key page's Layer 2 view), and
   applied 12-06 09:30: Layer 2 keeps one copy of each symbol on the left (`_` added on W) and a navigation block on the right
   (arrows on H J K L, line and word jumps above, brightness on N M, volume on P ; /); the top-right key toggles a
   Layer 3 holding only that block, so a video player's , . \ ' z x v keep working; HYPER and HHYPER together on R3
   (tap, two taps); fn + 1-4 brightness and volume, fn + h j k l ⌃H J K L. Caps + h j k l stay arrows, the thumbs
   stay. One Vial write and one Karabiner change; `vial.py` reads and writes tap dances since then.

## Later (open to change)

1. More in Vial (layers, combos) wherever it needs no Karabiner change beyond a device condition.
2. A 40-key layout, later ("缩小的事儿 晚点再说吧", 12-05): Voyager and Corne both hold 3 rows × 6 and 2 thumbs a
   side, so the number row, L3 and R3 go. The sketch: digits on a number layer held on R2 (⌫ on a tap, ⌥⌫ for
   runs), 1-5 on the left home row and 6-0 on the right, the F-keys on its top row; the digits' shifted symbols
   already on R1's layer; ⌘ as home-row holds (D, K) with firmware rules; HYPER held on a right outer key;
   `` ` `` (Look) and Esc (⌃Space, Move) on the outer column or R1's layer; the top-right one-shot key dropped;
   ctrl + digit from the bottom-left with the number layer.
