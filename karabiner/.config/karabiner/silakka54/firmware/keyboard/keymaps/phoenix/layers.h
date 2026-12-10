// Phoenix: the layers above the base (Vial's numbering), the keys besides R1 that reach them, and the light each
// gives. For process_record_user(), layer_state_set_user(), housekeeping_task_user() and the LED in keymap.c,
// and the host tests in ../../../tests/space_key. Layer 1 is R1's, the symbols included; 2 is fn's, a few media
// keys; 3 to 6 mark the modes (led_mode.h), empty in Vial; 7 is spare.
//   1. LOCK_KEY (the top-right) is layer 1 while held, as R1 is. Tapped (let go within the tapping term, no key
//      between), it locks layer 1 with QMK's Layer Lock, so letting go of R1 leaves it on; tapped again, it
//      unlocks it. While it's locked, the caps key (left ctrl on layer 1) unlocks it and sends nothing, unless R1
//      is down (by its place, space_key.h's NOTE): then it's ctrl, as R1 + caps always is.
//   2. FN_KEY (under `) sends KARABINER_FN, Karabiner's fn, and holds layer 2 for as long as it's down, so a tap is fn's
//      tap as before.
//   3. The light: a mode's marker first, then layer 1's violet, then layer 2's pink once FN_KEY outlasts a tap,
//      so a quick tap for an app doesn't flash it, and only if it went down as Karabiner's fn (led_mode.h rule 2).
//   4. Layer 1 with ctrl held (R1 + caps): a key whose base key is a digit types that digit instead of its layer 1
//      symbol, so R1 + caps + 1 is ⌃1; the other symbol keys keep their Shift (R1 + caps + D, the other (, ⌃().
#pragma once

#include "quantum.h"
#include "space_key.h"
#include "led_mode.h"

#define LOCK_KEY QK_USER_2
#define FN_KEY QK_USER_3
#define FN_LAYER 2

static bool     fn_down;
static uint16_t fn_at;       // when it went down
static uint16_t lock_at;     // when LOCK_KEY went down
static bool     lock_other;  // another key went down since

static matrix_row_t ctrl_digit_keys[MATRIX_ROWS];  // the keys down that type their base digit (rule 4), by place

// For layer_state_set_user(): state with the marker layers as led_mode.h guesses the modes now.
static inline layer_state_t layers_state(layer_state_t state) {
    return (state & ~LED_LAYERS) | led_layers(timer_read());
}

// For housekeeping_task_user(): the marker layers follow the guesses as time passes.
static inline void layers_task(void) {
    if ((layer_state & LED_LAYERS) != led_layers(timer_read())) {
        layer_state_set(layer_state);
    }
}

// For the LED: whether FN_KEY is down less than Karabiner's tap time.
static inline bool layers_fn_may_tap(uint16_t now) {
    return fn_down && TIMER_DIFF_16(now, fn_at) < KARABINER_ALONE_MS;
}

// The LED's lights; keymap.c lists their colors in this order.
enum layers_light {
    LIGHT_OFF, LIGHT_TYPE, LIGHT_FN, LIGHT_LOOK, LIGHT_MOVE, LIGHT_APP, LIGHT_HHYPER, LIGHT_CAPS, LIGHT_NONE
};

// For the LED: the light the layers in `on` give at `now` (rule 3), fn armed lighting HYPER's green; caps lock and
// Caps Word come before it.
static inline uint8_t layers_light(layer_state_t on, uint16_t now) {
    return layer_state_cmp(on, MOVE_LAYER)                                          ? LIGHT_MOVE
         : layer_state_cmp(on, LOOK_LAYER)                                          ? LIGHT_LOOK
         : layer_state_cmp(on, HHYPER_LAYER)                                        ? LIGHT_HHYPER
         : layer_state_cmp(on, HYPER_LAYER) || led.armed == LED_FN                  ? LIGHT_APP
         : layer_state_cmp(on, 1)                                                   ? LIGHT_TYPE
         : layer_state_cmp(on, FN_LAYER) && led.fn_plain && !layers_fn_may_tap(now) ? LIGHT_FN
                                                                                    : LIGHT_NONE;
}

// For process_record_user(): the keycode led_mode.h follows for a key: FN_KEY's KARABINER_FN.
static inline uint16_t layers_sends(uint16_t keycode) {
    return keycode == FN_KEY ? KARABINER_FN : keycode;
}

// For layers_process(): a key that goes down under layer 1 with ctrl held, on a base digit, presses that digit
// instead, and lets it go when the key comes up (rule 4). False for every other key and event.
static inline bool layers_ctrl_digit(keyrecord_t *record) {
    keypos_t at = record->event.key;
    if (at.row >= MATRIX_ROWS) {
        return false;  // Vial's made-up keys
    }
    matrix_row_t bit   = (matrix_row_t)1 << at.col;
    uint16_t     digit = keymap_key_to_keycode(0, at);
    if (record->event.pressed) {
        if (!layer_state_is(1) || !(get_mods() & MOD_BIT(KC_LEFT_CTRL)) || digit < KC_1 || digit > KC_0) {
            return false;
        }
        ctrl_digit_keys[at.row] |= bit;
        register_code(digit);
        return true;
    }
    if (ctrl_digit_keys[at.row] & bit) {
        ctrl_digit_keys[at.row] &= ~bit;
        unregister_code(digit);
        return true;
    }
    return false;
}

// For process_record_user(): LOCK_KEY, FN_KEY, the caps key's press while layer 1 is locked, and a digit under
// ctrl (rule 4) stop here (false); every other key goes on (true).
static inline bool layers_process(uint16_t keycode, keyrecord_t *record) {
    bool down = record->event.pressed;
    if (keycode == LOCK_KEY) {
        if (down) {
            lock_at    = record->event.time;
            lock_other = false;
            layer_on(1);
        } else if (!lock_other && TIMER_DIFF_16(record->event.time, lock_at) < GET_TAPPING_TERM(keycode, record)) {
            layer_lock_invert(1);  // a tap
        } else if (!is_layer_locked(1)) {
            layer_off(1);
        }
        return false;
    }
    if (down) {
        lock_other = true;
    }
    if (keycode == FN_KEY) {
        fn_down = down;
        if (down) {
            fn_at = record->event.time;
            register_code(KARABINER_FN);
            layer_on(FN_LAYER);
        } else {
            unregister_code(KARABINER_FN);
            layer_off(FN_LAYER);
        }
        return false;
    }
    if (keycode == KC_LCTL && down && is_layer_locked(1) && !r1_down) {
        layer_lock_off(1);
        return false;
    }
    return !layers_ctrl_digit(record);
}
