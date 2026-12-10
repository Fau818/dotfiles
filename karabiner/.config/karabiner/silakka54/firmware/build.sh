#!/bin/sh
# Build the Silakka54's firmware in vial-qmk and print the .uf2's path.
# Usage: build.sh [keymap]   (default phoenix, ours; vial_led is the maker's original, for comparison)
#   1. Put keyboard/ in place of vial-qmk's own keyboards/silakka54, which lacks the maker's split settings
#      and the LED keymap the keyboard shipped with.
#   2. Make vial-qmk's get_tapping_term() (vial.c), get_permissive_hold(), get_hold_on_other_key_press() and
#      get_quick_tap_term() (qmk_settings.c) weak, so our keymap's can take over (keymaps/phoenix/space_key.h);
#      a second run finds them weak already.
#   3. Run make with QMK's toolchain (~/.local/share/qmk) first on PATH.
#   4. The .uf2 lands in vial-qmk's top folder; README.md says how to flash it.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
VIAL_QMK=${VIAL_QMK:-$HOME/.local/share/vial-qmk}
KEYMAP=${1:-phoenix}
rm -rf "$VIAL_QMK/keyboards/silakka54"
cp -R "$HERE/keyboard" "$VIAL_QMK/keyboards/silakka54"
weaken() {  # weaken <file> <the function's first line, as a basic regex>
    sed -i '' "s/^$2\$/__attribute__((weak)) &/" "$VIAL_QMK/quantum/$1"
    grep -q "^__attribute__((weak)) $2\$" "$VIAL_QMK/quantum/$1"
}
weaken vial.c 'uint16_t get_tapping_term(uint16_t keycode, keyrecord_t \*record) {'
weaken qmk_settings.c 'bool get_permissive_hold(uint16_t keycode, keyrecord_t \*record) {'
weaken qmk_settings.c 'bool get_hold_on_other_key_press(uint16_t keycode, keyrecord_t \*record) {'
weaken qmk_settings.c 'uint16_t get_quick_tap_term(uint16_t keycode, keyrecord_t \*record) {'
PATH="$HOME/.local/share/qmk/bin:$HOME/.local/bin:$PATH" make -C "$VIAL_QMK" "silakka54:$KEYMAP"
ls -l "$VIAL_QMK/silakka54_$KEYMAP.uf2"
