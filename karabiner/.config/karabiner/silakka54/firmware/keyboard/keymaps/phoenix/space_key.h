// Phoenix: the two inner thumbs, L1 (Space, held ⌘) and R1 (Enter, held layer 1), found by their place, whatever
// keycode Vial gives them (the NOTE below). For pre_process_record_user(), process_record_user(),
// get_tapping_term(), get_permissive_hold() and get_hold_on_other_key_press() in keymap.c, layers.h, and the host
// tests in ../../../tests/space_key.
//   1. L1 is QMK's own tap-hold, by Vial's settings: let go within the tapping term (QMK setting 7), its tap,
//      then the keys pressed meanwhile; still down then, its hold, on every key pressed meanwhile, even one let go.
//      That needs Permissive Hold off (setting 22): on, a key tapped inside L1 would give ⌘ before the term; and
//      Hold On Other Key Press off (23): on, any key pressed after L1 would.
//   2. R1 is its hold (layer 1) the moment another key goes down, so a quick symbol chord never sends a stray
//      Enter; never by Permissive Hold.
//   3. R1 alone: let go within its own time (keymap.c), Enter; later, nothing, Retro Tapping being off, since a
//      long press means a change of mind.
//   4. With caps held, L1 sends its tap the moment it goes down, each tap, so caps + L1 is ⌃Space as on the
//      Magic Keyboard, whichever comes up first (dual_caps).
//   5. L1's ⌘ goes out the moment L1 goes down, so a click inside the tapping term, which the keyboard never sees,
//      is a ⌘-click. Its tap takes ⌘ back before the Space and the keys held back meanwhile, so " e" stays a space
//      and e. Karabiner keeps this ⌘ lazy: macOS gets it only with a key or a click, never alone. Only for a ⌘
//      mod-tap at L1's place, under R1 and the lock too (layer 1 leaves L1 transparent), not under caps (rule 4).
#pragma once

#include "quantum.h"

// NOTE: L1 and R1 are found by matrix position (row 4 col 5, row 9 col 5), not by keycode, so their rules
// \     follow whatever Vial puts on those two keys. To drop a thumb's rules, take them out here too, or the
// \     key Vial puts there inherits them.
static keypos_t l1_at = {.col = 5, .row = 4};  // not const: the host tests put them where their keymaps have them
static keypos_t r1_at = {.col = 5, .row = 9};

static bool r1_down;  // for layers.h

uint16_t r1_alone_term(void);  // R1's own time alone, from keymap.c

static inline bool at_l1(keyrecord_t *record) {
    return KEYEQ(record->event.key, l1_at);
}

static inline bool at_r1(keyrecord_t *record) {
    return KEYEQ(record->event.key, r1_at);
}

// For pre_process_record_user(): keeps r1_down.
static inline void dual_track(keyrecord_t *record) {
    if (at_r1(record)) {
        r1_down = record->event.pressed;
    }
}

// The tapping term of record's key, given the one it would have otherwise: R1's own (rule 3).
static inline uint16_t dual_tapping_term(keyrecord_t *record, uint16_t usual) {
    return at_r1(record) ? r1_alone_term() : usual;
}

// Whether Permissive Hold applies to record's key, given whether it would otherwise: never to R1 (rule 2).
static inline bool dual_permissive_hold(keyrecord_t *record, bool usual) {
    return usual && !at_r1(record);
}

// Whether another key going down makes record's key its hold at once, given whether it would otherwise: always
// R1's (rule 2). QMK asks only when a key goes down while it's still undecided.
static inline bool dual_hold_on_other_key_press(keyrecord_t *record, bool usual) {
    return usual || at_r1(record);
}

static bool     dual_caps_held;  // caps is down
static keypos_t dual_caps_at;    // where
static bool     dual_caps_l1;    // L1 went down under it, and its tap is down
static uint8_t  dual_caps_tap;   // which

// For pre_process_record_user(), before QMK's tap-hold code: L1 under caps, a mod-tap's tap at once (rule 4); a
// plain key goes out at once anyway. False when it took the event.
static inline bool dual_caps(uint16_t keycode, keyrecord_t *record) {
    bool down = record->event.pressed;
    if (down && keycode == KC_CAPS) {
        dual_caps_held = true;
        dual_caps_at   = record->event.key;
    } else if (!down && dual_caps_held && KEYEQ(record->event.key, dual_caps_at)) {
        dual_caps_held = false;  // by its place: under R1 its keycode is ctrl by the time it comes up
    } else if (down && dual_caps_held && at_l1(record) && IS_QK_MOD_TAP(keycode)) {
        dual_caps_l1  = true;
        dual_caps_tap = QK_MOD_TAP_GET_TAP_KEYCODE(keycode);
        register_code(dual_caps_tap);
        return false;
    } else if (!down && dual_caps_l1 && at_l1(record)) {
        dual_caps_l1 = false;
        unregister_code(dual_caps_tap);
        return false;
    }
    return true;
}

static bool dual_cmd_early;  // L1's ⌘ went out at its press, and QMK hasn't decided L1 yet

static inline bool dual_is_cmd_tap(uint16_t keycode) {
    return IS_QK_MOD_TAP(keycode) && QK_MOD_TAP_GET_MODS(keycode) == MOD_LGUI;
}

// For pre_process_record_user(), after dual_caps(): L1 down sends its ⌘ at once (rule 5).
static inline void dual_cmd(uint16_t keycode, keyrecord_t *record) {
    if (record->event.pressed && at_l1(record) && dual_is_cmd_tap(keycode)) {
        dual_cmd_early = true;
        register_mods(MOD_BIT(KC_LEFT_GUI));
    }
}

// For process_record_user(), as QMK decides L1: its hold keeps the ⌘, QMK's from then on; its tap, or any other
// keycode found there by then, takes it back first.
static inline void dual_cmd_decided(uint16_t keycode, keyrecord_t *record) {
    if (!dual_cmd_early || !at_l1(record)) {
        return;
    }
    dual_cmd_early = false;
    if (!record->event.pressed || !dual_is_cmd_tap(keycode) || record->tap.count > 0) {
        unregister_mods(MOD_BIT(KC_LEFT_GUI));
    }
}
