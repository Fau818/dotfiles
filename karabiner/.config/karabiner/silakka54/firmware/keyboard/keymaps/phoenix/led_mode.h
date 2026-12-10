// Phoenix: the modes Karabiner holds, guessed from the keys this keyboard sends, for the LED and the marker layers
// (Vial's 3 to 6, empty there); it sends every key as before. For pre_process_record_user() and
// process_record_user() in keymap.c, layers.h, and the host tests in ../../../tests/space_key.
//   1. Move, as Karabiner holds it: ` held past LED_HOLD_MS with Shift (a Shift this keyboard sends, or L2's
//      KARABINER_SHIFT) or fn (KARABINER_FN) already down, for the whole press; ` held first, then Shift or L2,
//      while that's down; or Esc held past LED_HOLD_MS. Look: ` held past LED_HOLD_MS otherwise. The delay,
//      Karabiner's tap time, keeps a typed ` or ~ from flashing.
//   2. Armed: HYPER, HHYPER or fn tapped, waiting for the next key, as Karabiner's sticky taps do. A tap is a
//      press and release within KARABINER_ALONE_MS with no other key between. HYPER's tap turns HYPER or HHYPER
//      off, or else HYPER on; HHYPER's turns HHYPER off, or else on in HYPER's place; fn's toggles fn, but only
//      when Karabiner takes it for fn: pressed with no modifier down (a ⌘ ⌥ ⇧ ⌃ this keyboard holds, L2's
//      KARABINER_SHIFT or caps, Karabiner's ⌃), as its fn rule allows none; with L3 it's ⇧Tab. Any key that
//      types, or a tap-hold key's tap, disarms it.
//   3. Otherwise plain.
//   4. Marker layers: Look's or Move's while it's guessed, HYPER's or HHYPER's while armed; fn armed has none.
// R3 is Vial tap dance 0: a tap or a hold sends HYPER_KEY, two taps or a tap then a hold HHYPER_KEY (vial.c also
// makes two taps with a key inside the term two HYPER_KEY taps, and three or more taps one HYPER_KEY tap each).
// Tap dance 1's hold, on the bottom-left, sends SHIFT_KEY. led_pre_process() turns them into right ⌘, right ⌥
// (Karabiner's HYPER and HHYPER) and left Shift, so it sees every press and release of them. Vial sends such a key
// as a made-up key event while the dance ends. It must stop in pre_process_record_user(): further on, QMK's tap
// dance code takes it for a key that interrupts the dance, ends the dance again and lets the key go before
// pressing it, so the modifier stays held.
#pragma once

#include "quantum.h"

#define LED_HOLD_MS 200
#define KARABINER_ALONE_MS 200  // Karabiner's basic.to_if_alone_timeout_milliseconds
#define HYPER_KEY QK_USER_0
#define HHYPER_KEY QK_USER_1
#define SHIFT_KEY QK_USER_5
// Codes only Karabiner reads: macOS has no keys past F20, so no app sees them. The F-keys count down by level, F24
// the lowest (../../../README.md, "F-keys").
#define KARABINER_FN KC_F24     // FN_KEY sends it (layers.h): fn
#define KARABINER_SHIFT KC_F23  // L2 sends it (Vial's base layer): Shift, a lone tap the input switch
#define LOOK_LAYER 3
#define MOVE_LAYER 4
#define HYPER_LAYER 5
#define HHYPER_LAYER 6
#define LAYER_BIT(layer) ((layer_state_t)1 << (layer))
#define LED_LAYERS (LAYER_BIT(LOOK_LAYER) | LAYER_BIT(MOVE_LAYER) | LAYER_BIT(HYPER_LAYER) | LAYER_BIT(HHYPER_LAYER))

typedef enum { LED_PLAIN, LED_LOOK, LED_MOVE, LED_HYPER, LED_HHYPER, LED_FN } led_mode_t;

static struct {
    bool       grave, esc, l2, fn;    // held: `, Esc, KARABINER_SHIFT, KARABINER_FN
    bool       caps;                  // the caps key held, Karabiner's right ⌃
    bool       fn_plain;              // KARABINER_FN went down with no modifier down, so Karabiner's fn (rule 2)
    bool       grave_move;            // Shift, L2 or fn was down as ` went down (rule 1)
    uint16_t   grave_at, esc_at;      // since when
    uint16_t   tap_key;               // HYPER_KEY, HHYPER_KEY or KARABINER_FN while it's down
    uint16_t   tap_at;                // when it went down
    bool       other;                 // another key went down since
    led_mode_t armed;                 // LED_HYPER, LED_HHYPER, LED_FN or LED_PLAIN
} led;

// A tap of mode's key, as rule 2 says.
static inline void led_arm(led_mode_t mode) {
    bool off  = mode == LED_HYPER ? led.armed == LED_HYPER || led.armed == LED_HHYPER : led.armed == mode;
    led.armed = off ? LED_PLAIN : mode;
}

// Whether a pressed key types something: a basic key (with modifiers or not) that isn't a modifier, or a tap-hold
// key's tap. Layer keys, modifiers, L2's KARABINER_SHIFT and holds don't.
static inline bool led_types(uint16_t keycode, keyrecord_t *record) {
    if (IS_QK_MOD_TAP(keycode) || IS_QK_LAYER_TAP(keycode)) {
        return record->tap.count > 0;
    }
    return keycode <= QK_MODS_MAX && !IS_MODIFIER_KEYCODE(keycode) && keycode != KARABINER_SHIFT;
}

// A press or release of a key whose tap arms a mode: HYPER_KEY, HHYPER_KEY or KARABINER_FN.
static inline void led_tap(uint16_t keycode, keyrecord_t *record) {
    uint16_t time = record->event.time;
    if (record->event.pressed) {
        led.tap_key = keycode;
        led.tap_at  = time;
        led.other   = false;
    } else if (led.tap_key == keycode && !led.other && TIMER_DIFF_16(time, led.tap_at) < KARABINER_ALONE_MS &&
               (keycode != KARABINER_FN || led.fn_plain)) {
        led_arm(keycode == HYPER_KEY ? LED_HYPER : keycode == HHYPER_KEY ? LED_HHYPER : LED_FN);
    }
}

// For pre_process_record_user(): HYPER_KEY, HHYPER_KEY and SHIFT_KEY become right ⌘, right ⌥ and left Shift and
// go no further (false); other keys go on (true).
static inline bool led_pre_process(uint16_t keycode, keyrecord_t *record) {
    uint8_t mod = keycode == HYPER_KEY  ? KC_RGUI
                : keycode == HHYPER_KEY ? KC_RALT
                : keycode == SHIFT_KEY  ? KC_LSFT
                                        : KC_NO;
    if (mod == KC_NO) {
        return true;
    }
    if (keycode != SHIFT_KEY) {
        led_tap(keycode, record);  // a Shift arms nothing
    }
    if (record->event.pressed) {
        register_code(mod);
    } else {
        unregister_code(mod);
    }
    return false;
}

// For process_record_user(): follow the other keys.
static inline bool led_process(uint16_t keycode, keyrecord_t *record) {
    bool     down = record->event.pressed;
    uint16_t time = record->event.time;
    if (keycode == KARABINER_FN) {
        led.fn = down;
        if (down) {
            led.fn_plain = !get_mods() && !led.l2 && !led.caps;
        }
        led_tap(keycode, record);
        return true;
    }
    if (down) {
        led.other = true;
        if (led_types(keycode, record)) {
            led.armed = LED_PLAIN;
        }
    }
    if (keycode == KC_GRV) {
        led.grave      = down;
        led.grave_at   = time;
        led.grave_move = down && ((get_mods() & MOD_MASK_SHIFT) || led.l2 || led.fn);
    } else if (keycode == KC_ESC || keycode == LSFT(KC_GRV)) {  // Esc, or R1 + ` (~): held, each is Move
        led.esc    = down;
        led.esc_at = time;
    } else if (keycode == KC_CAPS) {
        led.caps = down;
    } else if (keycode == KARABINER_SHIFT) {
        led.l2 = down;
    }
    return true;
}

// The mode at `now`.
static inline led_mode_t led_mode(uint16_t now) {
    bool grave = led.grave && TIMER_DIFF_16(now, led.grave_at) >= LED_HOLD_MS;
    bool move  = led.grave_move || (get_mods() & MOD_MASK_SHIFT) || led.l2;  // what makes a held ` Move
    if ((grave && move) || (led.esc && TIMER_DIFF_16(now, led.esc_at) >= LED_HOLD_MS)) {
        return LED_MOVE;
    }
    if (grave) {
        return LED_LOOK;
    }
    return led.armed;
}

// The marker layers on at `now` (rule 4).
static inline layer_state_t led_layers(uint16_t now) {
    led_mode_t mode = led_mode(now);
    return (mode == LED_LOOK ? LAYER_BIT(LOOK_LAYER) : 0) | (mode == LED_MOVE ? LAYER_BIT(MOVE_LAYER) : 0) |
           (led.armed == LED_HYPER ? LAYER_BIT(HYPER_LAYER) : 0) |
           (led.armed == LED_HHYPER ? LAYER_BIT(HHYPER_LAYER) : 0);
}
