# Silakka54 firmware

Our own firmware for the Silakka54: the maker's `vial_led` keymap (it drives the RP2040's LED) with the
changes below, built in vial-qmk. The layout itself is not here: it lives in Vial, as `../macos.json`,
written by `../vial.py`. Started 2026-12-04 (the user: "单独做的这些改动 也会在一个文档里有说明 避免未来忘了").

- `keyboard/`: the maker's `firmware/` folder (github.com/Squalius-cephalus/silakka54, commit 75d168c of
  2026-05-20), whose split settings differ from vial-qmk's own `keyboards/silakka54`.
- `keyboard/keymaps/vial_led/`: the maker's keymap, untouched, to diff against.
- `keyboard/keymaps/phoenix/`: ours; every change is marked `Phoenix:` in the code.
- `build.sh`: builds a keymap in vial-qmk (default `phoenix`); `test.sh` runs the host tests in `tests/`;
  `flash.sh` flashes both halves and writes the layout back, saying on screen when to switch the cable.
- `../firmware-backup/`: each half's whole flash as it came, read with picotool on 2026-12-04.
- `../backups/firmware/`: our flashes since 12-07 22:46, each with its source, tests and `.uf2`.

## Our changes

This build, 12-09 11:21, is on both halves since 11:35 (first flashed
2026-12-04 17:45):

| Change | Why | Where |
| --- | --- | --- |
| USB name "Phoenix’s Silakka54" | the user's name for it (12-04) | `phoenix/config.h`, `PRODUCT` |
| Each LED color at its own value, all about as bright as violet at 33% (84 of 255), the user's name for the brightness; the ceiling 106 of 255 | the layer-1 light was too bright (12-04: "这个mo的灯有点太亮了": a quarter), then still (12-06: "1/8估计太暗了 1/5试试吧"), then a fifth too dark (12-06: "亮度不然一会儿提高一些"); then even ("你有方法可以把亮度做统一吗", 12-06): QMK's CIE 1931 curve leaves about 12 of 255 steps at a quarter, and a WS2812B's green looks about 1.7 times as bright as its red and 3.6 times its blue (690, 405, 190 mcd), so each value was solved from those, an estimate rather than a measurement; then 33% ("我们统一一种叫法就好 也就是25%对吧 你可以增加到33%"); Vial has no brightness control for this keyboard | `phoenix/config.h`, `RGBLIGHT_LIMIT_VAL`; `keymap.c`, the segments |
| The LED follows the layers, colored by family and all saturated: layer 1 violet (R1's, held or locked), the fn layer light pink once fn outlasts a tap, Look sky blue and Move deep blue (the WINKEYs), HYPER deep green and HHYPER light green, a step darker and lighter than the rest, steady, while they wait for their key, fn's own sticky wait HYPER's green with no layer, caps lock and Caps Word red over all. Karabiner holds the modes, so the keyboard guesses them from its own keys (` held 0.2 s, Karabiner's tap time; Move as Karabiner holds it: with Shift, L2 (Karabiner's Shift) or fn down first, for the whole press, or with Shift or L2 pressed after, while it's down, or Esc held; a tap Karabiner would count (0.2 s, nothing between) of R3 or fn, and the next key that types) and turns each one's marker layer on while it lasts | "我觉得我们确实可以加上一些灯 以体现我们在不同的mode下" and "相似的功能需要在一个色系里" (12-06); the modes as layers in the restructure of 12-07; fn + ` since 12-07, which Karabiner makes WINKEY2 as it does Shift + `; Shift let go kept Move and ` then fn Look, as Karabiner does, and Karabiner's 200 ms (12-08); after a test flash of the colors (lime dropped: "黄绿好难看"; no blinking: "不要闪烁"); HHYPER teal was too close to jade ("我得知道我当前是hyper还是hhyper") and orange too far ("我还是希望他们是相似的感觉"), so a paler green, as pink is to violet ("粉色和紫色在我看起来也差不多是同色系"); a lone R3 tap turns HYPER or HHYPER off, in Karabiner and here ("先double R3 然后我再按R3 不能一下子关掉"); then, after picking among candidates on the keyboard (a picker build, 13:33, dropped after: "切颜色这个功能也不要了"), greens dimmer, since this LED's green looks far brighter ("绿色稍微淡一些 现在的太亮了", "青色…包括绿色…比其他的颜色亮很多"), no yellow-green ("黄绿色不好看"), one deep and one light ("一种是浅绿一些 一种深绿一些"), and the pink as it was there ("你给fn的粉色很舒服"); with none of them on, a dark layer under them all keeps rgblight's own red from showing (the 10:21 build lacked it), and only the half plugged in works the LED out, RGBLIGHT_SPLIT carrying it to the other | `phoenix/led_mode.h`, `led_layers()`; `layers.h`, `layers_light()` and `layers_task()`; `keymap.c`: `process_record_user()`, `rgb_render_state()`, `housekeeping_task_user()` |
| R3's tap dance sends `QK_USER_0` (a tap or a hold) and `QK_USER_1` (two taps, or a tap then a hold), which `led_mode.h` turns into right ⌘ and right ⌥, Karabiner's HYPER and HHYPER, so the firmware sees each of them; that happens in `pre_process_record_user()`, before QMK's tap dance code can see them | Vial's tap dance sends right ⌘ itself with `register_code()`, past every hook. Vial sends a keycode like `QK_USER_0` as a made-up key event while the dance ends; further on, QMK's tap dance code took it for a key interrupting the dance and let ⌘ go before pressing it, so the 10:28 build left HYPER held after a tap ("按s就是打开浏览器了") | `phoenix/led_mode.h`, `led_pre_process()`; `keymap.c`, `pre_process_record_user()`; `../macos.json`, tap dance 0 |
| Tap dance 1, the bottom-left: a tap ⌘Space, a hold `QK_USER_5`, which `led_mode.h` turns into left Shift the way it turns R3's keys into ⌘ and ⌥, so Shift + ` lights Move | the hold was left Shift sent by Vial with `register_code()`, past every hook, so the LED never saw it | `phoenix/led_mode.h`, `led_pre_process()`; `../macos.json`, tap dance 1 `[LGUI(KC_SPC), QK_USER_5, 0, 0, 200]` |
| The top-right key (`QK_USER_2`) is layer 1 (R1's, the user's Layer 2) while held, as R1 is; tapped (let go within the tapping term, no key between), it locks it with QMK's Layer Lock, so letting go of R1 leaves it on; tapped again, or caps alone, it unlocks, caps sending nothing (R1 + caps stays ctrl) | one-handed volume and arrows while eating ("吃饭的时候 单手调音量啥的", 12-05); the same as R1's layer, Esc out ("让她们一样", "esc可以退出layer的lock", 12-06); held, the same as R1 ("如果我是按住的情况下 就别lock锁定了 就跟R1是一样的就行 只有单点才实在toggle") | `phoenix/layers.h`; `../macos.json`, layer 0 |
| Vial's 8 layers: 0 the base; 1 R1's, the left hand's symbols included (once a layer of their own, on with it); 2 fn's; 3 Look, 4 Move, 5 HYPER, 6 HHYPER, marker layers the firmware turns on while the mode lasts, empty in Vial; 7 spare | the layer restructure the user approved on 12-07 | `phoenix/layers.h`, `led_mode.h`; `../macos.json` |
| The key under ` (`QK_USER_3`) is F24, Karabiner's fn, and holds layer 2, the fn layer (a few media keys, the rest transparent), for as long as it's down. Tapped, it's fn's tap; held, fn + 1–4, fn + H J K L, fn + Q's app and the trackpad drag stay. The LED shows layer 2's pink only once fn outlasts a tap, so a quick tap for an app doesn't flash it; fn's light (its green when tapped, the pink when held) comes only when Karabiner takes the key for fn, pressed with no modifier down: L3 then fn is ⇧Tab and stays dark (12-09: "按住了L3 然后按fn 应该是shift tab 实际上也是 但是fn的灯亮了") | "单按的时候是fn呢 按住了当MO2…", "本身他可以调节亮度声音啥的 就比较像一个mo按键了" (12-06); its own layer since the restructure of 12-07 | `phoenix/layers.h`; `keymap.c`, `process_record_user()`, `layer_state_set_user()`; `../macos.json`, layers 0 and 2 |
| Both halves run this one build | they shipped with different builds | the flashing steps below |
| **The thumb rules go by place, not keycode**: L1 is the key at row 4, col 5 and R1 the key at row 9, col 5 (the keymap's [row][col]), whatever Vial puts there. Any key Vial puts on either place gets that thumb's rules: to drop a thumb's rules, take them out of `space_key.h` too, or the key put there inherits them | the user tries keys in Vial often (L1 went `LSFT_T(KC_SPC)` → `KC_SPC` → `LGUI_T(KC_SPC)` on 12-07), and the rules, keyed on `LSFT_T(KC_SPC)`, stopped applying once L1 held ⌘: caps + L1 gave Esc and a space | `phoenix/space_key.h`, the NOTE at `l1_at` and `r1_at`; the tests set their own places (`test_thumbs_at()`) |
| R1 is Enter, held layer 1 (`LT(1, KC_ENT)`): alone, let go within its own time (Vial's Quick Tap Term, QMK setting 25, 300 ms), Enter; later, nothing | "按我的来 L1 shift R1 MOD key" (12-05, the thumbs redone in Vial and Karabiner); a long press is a change of mind ("L1如果按的时间很长 就不要再发送空格了", 12-04); a time of its own, since any key makes it the layer at once ("有时候我按enter可能会稍微犹豫了一下", 12-07) | `phoenix/space_key.h`, `dual_tapping_term()`; `keymap.c`, `r1_alone_term()`; Retro Tapping (setting 24) off |
| R1 with any key: layer 1 at once, however quick the chord and whichever comes up first | "其实如果改成R1是MO了 误触会少很多吧？"; a chord let go early would otherwise send Enter, which runs a half-typed command | `phoenix/space_key.h`: for R1, Hold On Other Key Press always (`dual_hold_on_other_key_press()`) and Permissive Hold never (`dual_permissive_hold()`) |
| L1 is Space, held ⌘ (`LGUI_T(KC_SPC)`, set in Vial), as QMK's own tap-hold by Vial's settings: let go within the tapping term (QMK setting 7, 200 ms), a space, then the keys pressed meanwhile; still down then, ⌘ on every key pressed meanwhile, even one already let go, and on the keys after. **It needs Permissive Hold and Hold On Other Key Press off** (settings 22 and 23): turned on, a key tapped inside L1 (22), or any key pressed after it (23), would give ⌘ before 200 ms. A tap then a hold is a space and ⌘ | ⌘ moved to L1 in Vial on 12-07 ("cmd按的时候 比shift要少得多 而且都是app级别的指令", "给200ms的L1"), Shift to L2; the user tried it on the keyboard and kept QMK's own rules, so L1 + 2 held together is ⌘2 | `keymap.c`: `get_permissive_hold()` and `get_hold_on_other_key_press()` leave it to Vial (settings 22 and 23, both off); QMK's quick tap and Flow Tap stay off (`get_quick_tap_term()` 0, `is_flow_tap_key()` false) |
| L1's ⌘ goes out the moment L1 goes down, so a click inside the tapping term is a ⌘-click; its tap takes ⌘ back first, before the Space and the keys QMK held back meanwhile, so " e" stays a space and e, and a key pressed meanwhile gets ⌘ only by the rules above. Karabiner keeps this ⌘ lazy (the "Silakka54 <L_CMD> := lazy <L_CMD>" rule), so macOS gets it only with a key or a click, never alone before a space. Only for a ⌘ mod-tap at L1's place, under R1 and the lock too, and not with caps held. A click or a scroll with L1 let go within the tapping term would still leave a Space, since the keyboard counts that press as a tap; Karabiner drops it (the "Silakka54 <SPACE> after a click" rule, added after the flash once the user had tried it: L1's lazy ⌘ marks the next Space and unmarks it when let go alone). Every bare Space on this keyboard comes from L1: before moving Space to another key, take that rule out | the keyboard never sees the mouse, so a click within 200 ms of L1's press got no ⌘ ("L1鼠标 cmd能不能早点发？", 12-08); the user didn't want a ⌘ before every space ("我不希望每个空格之前还发了cmd"), which Karabiner's lazy ⌘ answers, then: "那要不然改一下吧 这样可以确保我按住L1+click没延迟" (12-09) | `phoenix/space_key.h`, `dual_cmd()` and `dual_cmd_decided()` (rule 5); `keymap.c`, `pre_process_record_user()` and `process_record_user()`; Karabiner's rule "Silakka54 thumbs" |
| Caps + L1: with caps held, L1 sends its tap the moment it goes down (a mod-tap's tap keycode, Space today; a plain key goes out at once anyway), each tap, until L1 comes up, so Karabiner's ⌃Space switches the input source as on the Magic Keyboard, whichever comes up first; caps itself goes out at once. Caps is told by its place when it comes up, as under R1 it's ctrl by then | "如果这样刷板后和我在magic keyboard的逻辑是一样的 那就改吧" (12-07), after a screenshot's ctrl came too late and L1 tapped again under caps typed a space | `phoenix/space_key.h`, `dual_caps()`; `keymap.c`, `pre_process_record_user()`; `../macos.json`, combo 0 cleared |
| R1 + L1: L1 is L1 on layer 1 too, whichever thumb went first and whether R1 is still down, as Vial's layer 1 leaves its place transparent: tapped, a Space, layer 1 kept (the user often types a space with R1 still held, `x == y`); held, ⌘ on layer 1's keys (R1 + L1 + E is ⌘[, + H J K L ⌘ and the arrows), then on the base's once R1 is let go; with layer 1 locked, the same, the lock kept. ⌘⌥ is fn + L1, which Karabiner makes ⌥⌘, either order | layer 1 had a ⌘⌥ key (`QK_USER_4`) at L1's place since 12-07 (for kitty's ⌘⌥←/→ with R1's arrows), so the order of the thumbs changed the modifier: L1 first, then R1 + E, was ⌘[, but R1 first, then L1 + E, ⌘⌥E. The user, 12-09: "我发现吧L1 R1先后顺序不同 这个modifier不一致 不太好 因为我发现cmd+[ 类似的按键 需要我按住L1 R1,我不希望顺序不同了 或者R1被松开了 导致L1的表现不一致" and "我觉得不让SYM的L1是cmd+opt了" | `../macos.json`, layer 1 (`KC_TRNS` at row 4, col 5); `phoenix/space_key.h`, `dual_cmd()`; Karabiner's `Silakka54 <FN><L_CMD>` rule |
| R1 + caps + a key whose base key is a digit: ⌃ and that digit, without layer 1's Shift; layer 1's other shifted digits keep it (R1 + caps + D is ⌃(); the digit goes up with its key | "我觉得SYM后的caps+数字 应该是纯净一些的" (12-08); before, a Karabiner rule made every ⌃⇧digit ⌃digit, so ⌃! couldn't be typed | `phoenix/layers.h`, `layers_ctrl_digit()` |
| The fn key sends F24 and L2 F23 (Vial's base layer): macOS has no keys past F20, so only Karabiner sees them; the F-keys count down by level (F-keys, below) | app-visible F-keys had run out; "这种看不到的键码为啥能用得不早用呢", "日文韩文啥的不考虑", "编号大到小没问题 21-24给键盘也没问题" (12-08) | `phoenix/led_mode.h`, `KARABINER_FN` and `KARABINER_SHIFT`; `../macos.json`, layer 0; Karabiner's `Silakka54 <F24>` and `<F23>` rules |
| Chordal Hold's layout all `'*'` | turning setting 26 on can't bring back the stuck space below | `keymap.c`, `chordal_hold_layout` |

vial-qmk defines `get_tapping_term()` (vial.c), `get_permissive_hold()`, `get_hold_on_other_key_press()` and
`get_quick_tap_term()` (qmk_settings.c) itself, so `build.sh` makes those four weak and ours take over.
With this build, `macos.json` has the 8 layers and tap dance 1 above, the tapping term 200 ms (L1's), Quick Tap
Term 300 ms (R1's time alone, setting 25; QMK's own quick tap stays off), Permissive Hold and Hold On Other Key
Press off (settings 22 and 23; L1 needs both off), Flow Tap 50 ms (setting 27, unused), Retro Tapping and
Chordal Hold off, and no combos: L1 + R1 fired when Chinese input's Space and Enter overlapped, and caps + L1
(term 300 ms by then) held caps back until L1 came, so a ctrl pressed mid-drag missed the mouse and a second L1
under caps typed a space; the firmware does caps + L1 since 12-07 17:49.

On the way there, 12-04: the first build (17:45) gave Chordal Hold (QMK setting 26) a layout in which only
Space and R2 shared a hand; the host tests showed that in this QMK a Space settled as a tap that way stays
held when Bspc is tapped inside it, a stuck space, so setting 26 went off at about 18:05. The 21:38 build
decided chords by a 150 ms term plus Permissive Hold (the key let go first gave layer 1), Bspc and Enter
waiting 250 ms; 22:15 made Enter like the rest ("先试试不加"); 23:59 decided by when the key goes down alone;
12-05 00:15 by lingering, after a timing test of the user's own presses; 00:39 protected H J K L (a side
agent's note: " just" typed fast gave ctrl + J); 14:38 also by both keys being down at the chord term, after
a second test, of L1 + a. 17:13 moved layer 1 to R1 (Enter on a tap, layer 1 with any key) and made L1
Space/Shift, leaning to the space, by the same rules, per key. 12-07: R1 got its own time alone; L1 became ⌘
in Vial, out of reach of the rules keyed on `LSFT_T(KC_SPC)`, and after the user tried it, kept QMK's own
tap-hold, its linger and chord rules gone; the rules left find the thumbs by place.

Dropped on 12-04, when the user chose to keep L1 a plain layer key ("L1还是好好的当MO吧"): L1 + a trackpad
click as cmd + click (back on 12-09, once L1 held ⌘: its ⌘ at the press, above), L1 + Tab picking among apps, and a rule keeping layer 1's cmd letters from turning into
a space and a letter. L3's cmd does the first two as it is, and the cmd letters leave layer 1.

## F-keys

Each F-key past F12 has one owner, and the numbers count down by level: the bigger, the closer to the keyboard
("从24开始 到16 越大就越底层 越小就越软件层面", 12-08). One family of functions shares one key, told apart by its
modifiers ("以后一些相似功能都绑定到一个f keys上吧"). macOS has no keys past F20, so F21–F24 only carry the
keyboard's own signals to Karabiner, which swallows them; apps can hear F13–F20.

| Key | Owner | Level |
| --- | --- | --- |
| F24 | fn, the key under ` (with layer 2 while held); Karabiner makes it macOS's fn | keyboard → Karabiner |
| F23 | L2; Karabiner makes it left ⇧, a lone tap the input switch | keyboard → Karabiner |
| F22, F21 | free, for the keyboard's next signals, F22 first | keyboard → Karabiner |
| F20 | Neru: R1 + A labels (F20), R1 + Q or Y grid (⇧F20), R1 + U scroll (⌃F20), R1 + Z nudge (⌘⇧F20), R1 + V vim (⌘F20), R1 + X a click where the pointer is (⌃⇧F20) | keyboard → a tool for every app |
| F19 | kitty's pane mode: Karabiner sends it on a lone ⌃S release (kitty's `pane_mode.py`) | Karabiner → one app |
| F18–F16 | free, for the next app keys, F18 first | apps |
| F15, F14 | macOS's display brightness shortcuts (fn + 1/2 sends the brightness keys themselves) | macOS |
| F13 | free | apps |

## Tests

`./test.sh` copies `tests/space_key` and the keymap's headers into vial-qmk's `tests/phoenix` and runs them
with QMK's host test framework on vial-qmk's own tap-hold, tap dance and Layer Lock code (warnings allowed:
macOS's clang rejects some of its older C and C++). Each fixture puts L1 and R1 where its keymap has them
(`test_thumbs_at()`) and leaves its upper layers transparent wherever it sets nothing, as Vial's empty keys are
(`silakka.hpp`). The 99 cases, shaped on the user's measured presses:
- R1 alone (quick, slow within its 300 ms, long) and with a key (struck together, a quick chord let go first,
  the key let go first, J, Bspc, two keys).
- L1 alone (150 ms: a space; 300 ms: ⌘ only); let go within 200 ms, a space and the key (a roll, t tapped
  inside and L1 up at 150 ms, let go before 200 ms, J struck together or with a slow thumb, Bspc rolled);
  still down at 200 ms, ⌘ and the key (t after 250 ms, 2 tapped inside and L1 held to 200 ms, both down at
  200 ms, L1 let go first after 200 ms, a tap then a hold, keys after the first); Bspc with L1 held (after
  250 ms, tapped three times). With Permissive Hold on, four of them fail. Each has ⌘ from L1's press and, on a
  tap, ⌘ taken back before the space; ⌘ never goes out with a key on a tap (a tap, a roll, t inside, j struck, Bspc
  rolled), and R1 and D pressed inside a tap of L1 give a space and a plain [. With the take-back removed, 16 fail.
- R1 + L1, with layer 1 as Vial's (L1's place transparent): ⌘ at L1's press whichever thumb went first;
  L1 tapped under R1 (a Space, layer 1 kept), with D rolled inside (a Space and [); D struck quickly or after the term,
  R1 first or L1 first (⌘[ each); K and H with both held (⌘↑, ⌘←); R1 let go after ⌘[ (the base's d with ⌘)
  or inside L1's term (still ⌘ at 200 ms); L1 under the lock, tapped and held (a Space, ⌘↑, the lock kept);
  L1 held before R1 (⌘); each alone. With the early ⌘ skipped under R1 again, the 7 cases with R1 held first fail.
- Caps + L1: caps alone at once, three taps of L1 under caps (three spaces), caps let go first (the space
  stays until L1 is up), L1 after caps (L1 again), caps let go under R1 (L1 still ⌘ when held).
- By place: `LSFT_T(KC_SPC)` at L1's place is a space at once under caps, `LGUI_T(KC_SPC)` elsewhere waits
  as QMK's own, and neither sends its mod at the press; another layer tap at R1's place is layer 1 with any key, `LT(1, KC_ENT)` elsewhere QMK's own
  (Enter and the key). Found by keycode instead, these four fail and the rest pass.
- The modes: Look, Move by Shift, by L2, by fn and by Esc, Shift first keeping Move once let go, L2 after ` only
  while down, fn after ` staying Look, a typed ` staying plain, HYPER and HHYPER
  sending right ⌘ and ⌥, arming, replacing each other and disarming, fn toggling, fn under L3 or L2 arming nothing
  (Karabiner's ⇧Tab and ⇧, not its fn), holds and slow taps arming nothing, a letter or a space disarming and a held ⌘ not. Their marker layers and lights: ` held (Look, then
  Move with Shift), Esc held (Move), HYPER's and HHYPER's taps, fn armed (green, no layer), no pink with fn held under L3.
- R3 through a copy of vial.c's tap dance code: a tap, a tap then a letter, two taps, two taps then a letter,
  a tap then R1, a tap then a hold, a hold. Each presses ⌘ or ⌥ and lets it go; the old placement fails 3.
  The bottom-left's tap dance 1: a hold (left Shift), a hold with ` (Move), a tap (⌘Space).
- The layer keys: the lock key held (layer 1 while held, alone past a tap, while locked) and tapped (the
  lock, lit violet), R1 tapped or held keeping it, the lock key again and caps unlocking, R1 with caps as
  ctrl, locked or not, fn held (F24 and layer 2) and tapped (an F24 tap arming fn, no pink), layer 2's pink
  waiting past a tap, fn tapped while locked, R1 bringing layer 1, L1 while locked a space, R1 + caps + a digit
  key (⌃ and the digit), + X (⌃!, its Shift kept), caps let go first (the digit up with its key), R1 + the digit
  key alone (its symbol).
Earlier versions of them found the stuck space above.

## Build

1. Tools, once: QMK's installer, `curl -fsSL https://install.qmk.fm | SKIP_UV=1 sh` (uv comes from
   Homebrew): Homebrew's zstd, clang-format, hidapi, libusb, dos2unix and git, the `qmk` command in
   `~/.local/bin`, its toolchains (GCC 15.2) in `~/.local/share/qmk`. About 1.8 GB.
2. Source, once: `git clone --depth 1 --recurse-submodules --shallow-submodules
   https://github.com/vial-kb/vial-qmk ~/.local/share/vial-qmk` (commit dd43959 of 2026-07-26, 1.3 GB).
3. `./build.sh`: puts `keyboard/` in place of vial-qmk's `keyboards/silakka54`, makes the four functions
   weak, and leaves `~/.local/share/vial-qmk/silakka54_phoenix.uf2`.

## Flash

Flashing wipes each half's Vial data (layout, combos, QMK settings), so each half comes back with the
maker's default layout until `../macos.json` is written back. `./flash.sh` (outside Claude Code's sandbox)
does it all and says on screen, with a Hammerspoon alert and a sound, when to switch the cable; on 12-04 a
cable pulled mid-write had left a half half-written (the user: "我有时候会早拔线 你拷贝完了能不能给个提示呢").

1. Run `./flash.sh`. Plug in one half and double-tap the reset button on its RP2040 (within 0.2 s): it
   shows up as the drive RPI-RP2, the script copies the `.uf2` on and the half restarts. (The left half also
   enters it when plugged in with `` ` `` held, which wipes its keymap.)
2. At "First half flashed", switch the cable to the other half and double-tap its reset.
3. At "Second half flashed. Keep the cable in", leave it: the script writes the layout, the combos and the
   QMK settings (`../vial.py apply ../macos.json`, which reads it all back and fails on a difference).
4. At "This half is written", switch to the first half; "Both halves written" ends it.
5. Check: `ioreg -p IOUSB -w0 | grep Silakka54` shows the name; type a quick Space, Bspc.

## Roll back

Put each half in RPI-RP2 as above and copy its own backup on:
`../firmware-backup/factory-left-20261204-142019.uf2` or `factory-right-20261204-142121.uf2`. They hold the
whole flash, keymap included, so each half is back as it came; then run `vial.py apply` again.
