// The Silakka54's tap-hold settings, as macos.json sets them, with the thumb rules of space_key.h: tapping
// term 200 ms, for L1 and the rest, R1's own 300 ms alone, Permissive Hold and Hold On Other Key Press decided
// per key (off, but R1 holds on any key), Chordal Hold and Retro Tapping off (not defined), quick tap off.
#pragma once

#include "test_common.h"

#define TAPPING_TERM 200
#define R1_TERM 300  // keymap.c's r1_alone_term(): Vial's Quick Tap Term (setting 25)
#define QUICK_TAP_TERM 0  // keymap.c's get_quick_tap_term(): a tap then a hold is the hold
#define TAPPING_TERM_PER_KEY
#define PERMISSIVE_HOLD
#define PERMISSIVE_HOLD_PER_KEY
#define HOLD_ON_OTHER_KEY_PRESS_PER_KEY
