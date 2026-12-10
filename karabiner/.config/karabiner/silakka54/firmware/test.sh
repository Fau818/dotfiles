#!/bin/sh
# Run the host tests of our thumb rules, the LED's modes and the layer keys on vial-qmk's own code; prints gtest's
# summary.
#   1. Copy tests/space_key and keymaps/phoenix's space_key.h, led_mode.h and layers.h into vial-qmk's
#      tests/phoenix/space_key.
#   2. make test with warnings allowed: macOS's clang rejects some of vial-qmk's older C and C++.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
VIAL_QMK=${VIAL_QMK:-$HOME/.local/share/vial-qmk}
DEST="$VIAL_QMK/tests/phoenix/space_key"
KEYMAP="$HERE/keyboard/keymaps/phoenix"
rm -rf "$DEST"
mkdir -p "$DEST"
cp "$HERE"/tests/space_key/* "$KEYMAP/space_key.h" "$KEYMAP/led_mode.h" "$KEYMAP/layers.h" "$DEST/"
PATH="$HOME/.local/share/qmk/bin:$HOME/.local/bin:$PATH" make -C "$VIAL_QMK" test:phoenix/space_key \
    ALLOW_WARNINGS=yes EXTRAFLAGS="-Wno-c++11-narrowing -Wno-strict-prototypes"
