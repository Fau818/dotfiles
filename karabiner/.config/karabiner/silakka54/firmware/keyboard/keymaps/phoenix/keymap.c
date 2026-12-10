// Copyright 2023 QMK
// SPDX-License-Identifier: GPL-2.0-or-later
//
// Phoenix's keymap: the maker's vial_led keymap (github.com/Squalius-cephalus/silakka54, firmware/keymaps/
// vial_led) with our changes, each marked "Phoenix:" and listed in the README two folders up.
// The layout itself lives in Vial (silakka54/macos.json, written by vial.py); the layers below are only
// what a wiped keyboard starts with.

#include QMK_KEYBOARD_H
#include "qmk_settings.h"
#include "space_key.h"
#include "led_mode.h"
#include "layers.h"

const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {

    [0] = LAYOUT(
        KC_ESC,  KC_1,    KC_2,    KC_3,    KC_4,    KC_5,                               KC_6,    KC_7,    KC_8,    KC_9,    KC_0,    KC_MINS,
        KC_TAB,  KC_Q,    KC_W,    KC_E,    KC_R,    KC_T,                               KC_Y,    KC_U,    KC_I,    KC_O,    KC_P,    KC_BSPC,
        KC_LCTL, KC_A,    KC_S,    KC_D,    KC_F,    KC_G,                               KC_H,    KC_J,    KC_K,    KC_L,    KC_SCLN, KC_QUOT,
        KC_LSFT, KC_Z,    KC_X,    KC_C,    KC_V,    KC_B,                               KC_N,    KC_M,    KC_COMM, KC_DOT,  KC_SLSH, KC_RSFT,
                                            KC_LGUI, MO(1), KC_SPC,           KC_ENT,  KC_RCTL,  KC_RALT
    ),
    [1] = LAYOUT(
        KC_GRV,   KC_F1,   KC_F2,   KC_F3,   KC_F4,   KC_F5,                              KC_F6,   KC_F7,   KC_F8,   KC_F9,   KC_F10,  KC_F11,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_PGUP, KC_PGDN, KC_HOME, KC_END,  KC_DEL,  KC_F12,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_LEFT, KC_DOWN, KC_UP,   KC_RGHT, KC_LBRC, KC_RBRC,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
                                            KC_TRNS, KC_TRNS, KC_TRNS,           KC_TRNS,  KC_TRNS,  KC_TRNS
    ),
    [2] = LAYOUT(
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
                                            KC_TRNS, KC_TRNS, KC_TRNS,           KC_TRNS,  KC_TRNS,  KC_TRNS
    ),
    [3] = LAYOUT(
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
                                            KC_TRNS, KC_TRNS, KC_TRNS,           KC_TRNS,  KC_TRNS,  KC_TRNS
    ),
    [4] = LAYOUT(
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
                                            KC_TRNS, KC_TRNS, KC_TRNS,           KC_TRNS,  KC_TRNS,  KC_TRNS
    ),
    [5] = LAYOUT(
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
                                            KC_TRNS, KC_TRNS, KC_TRNS,           KC_TRNS,  KC_TRNS,  KC_TRNS
    ),
    [6] = LAYOUT(
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
                                            KC_TRNS, KC_TRNS, KC_TRNS,           KC_TRNS,  KC_TRNS,  KC_TRNS
    ),
    [7] = LAYOUT(
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,                            KC_TRNS,  KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
                                            KC_TRNS, KC_TRNS, KC_TRNS,           KC_TRNS,  KC_TRNS,  KC_TRNS
    )
};

// Phoenix: Chordal Hold stays off (QMK setting 26): in this QMK, a tap-hold key it settles as a tap stays
// held when the other key is tapped inside it, a stuck space (found 12-04 by the host tests). Every key is
// '*', so turning the setting on changes nothing.
const char chordal_hold_layout[MATRIX_ROWS][MATRIX_COLS] PROGMEM =
    LAYOUT(
        '*', '*', '*', '*', '*', '*',  '*', '*', '*', '*', '*', '*',
        '*', '*', '*', '*', '*', '*',  '*', '*', '*', '*', '*', '*',
        '*', '*', '*', '*', '*', '*',  '*', '*', '*', '*', '*', '*',
        '*', '*', '*', '*', '*', '*',  '*', '*', '*', '*', '*', '*',
                       '*', '*', '*',  '*', '*', '*'
    );

// Phoenix: the tap dances' keys become right ⌘, right ⌥ and left Shift and stop here (led_mode.h says why here),
// and so does L1 under caps, its tap at once. Then R1's tap and hold as space_key.h describes, L1 and R1 going by
// their place (its NOTE), and L1's ⌘ at its press. vial.c and qmk_settings.c define get_tapping_term(),
// get_permissive_hold(), get_hold_on_other_key_press() and get_quick_tap_term() too, made weak by
// ../../../build.sh; a tap dance keeps its own term there, and so it does here.
bool pre_process_record_user(uint16_t keycode, keyrecord_t *record) {
    if (!led_pre_process(keycode, record) || !dual_caps(keycode, record)) {
        return false;
    }
    dual_track(record);
    dual_cmd(keycode, record);
    return true;
}

// Phoenix: L1's early ⌘ taken back on its tap (space_key.h); the keys the modes' guesses follow (led_mode.h), as
// what they send; then the layer keys (layers.h).
bool process_record_user(uint16_t keycode, keyrecord_t *record) {
    dual_cmd_decided(keycode, record);
    return led_process(layers_sends(keycode), record) && layers_process(keycode, record);
}

// Phoenix: R1's own time alone, Enter if let go within it: Vial's Quick Tap Term (QMK setting 25), 300 ms when 0.
// Any key while R1 is down makes it the layer at once, so a longer time only turns a change of mind into an Enter
// ("有时候我按enter可能会稍微犹豫了一下", 12-07). L1 and the rest keep the tapping term (setting 7).
uint16_t r1_alone_term(void) {
    return QS.quick_tap_term ? QS.quick_tap_term : 300;
}

// Phoenix: Vial's settings, except for R1, found by its place (space_key.h's NOTE).
uint16_t get_tapping_term(uint16_t keycode, keyrecord_t *record) {
#ifdef VIAL_TAP_DANCE_ENABLE
    if (keycode >= QK_TAP_DANCE && keycode <= QK_TAP_DANCE_MAX) {
        vial_tap_dance_entry_t td;
        if (dynamic_keymap_get_tap_dance(keycode & 0xFF, &td) == 0) {
            return td.custom_tapping_term;
        }
    }
#endif
    return dual_tapping_term(record, qs_get_tapping_term(keycode, record));
}

bool get_permissive_hold(uint16_t keycode, keyrecord_t *record) {
    return dual_permissive_hold(record, QS_tapping_permissive_hold);
}

bool get_hold_on_other_key_press(uint16_t keycode, keyrecord_t *record) {
    return dual_hold_on_other_key_press(record, QS_tapping_hold_on_other_key_press);
}

// Phoenix: QMK's quick tap and Flow Tap stay off, so L1 is its plain tap-hold: a Space tapped then held is ⌘, never
// a run of spaces, and one pressed right after a letter waits for the tapping term like any other. Setting 25 is
// R1's time alone instead; setting 27 is unused.
uint16_t get_quick_tap_term(uint16_t keycode, keyrecord_t *record) {
    return 0;
}

bool is_flow_tap_key(uint16_t keycode) {
    return false;
}

// Phoenix: the LED, colored by family (hue in degrees; QMK's hue is degrees * 256 / 360), following the layers
// (layers.h's layers_light()): layer 1 violet (held on R1 or locked) and the fn layer light pink, windows blue
// (Look sky, Move deep blue), apps green while HYPER or fn (deep green) or HHYPER (light green) waits for its key,
// all steady ("不要闪烁"), caps lock and Caps Word red over all; the base layer leaves it off. Its segments, in
// layers.h's LIGHT_ order: rgb_off lies under them all, always on, so with none of them on the LED is dark rather
// than rgblight's own color (red). Eight segments, rgblight's most.
const rgblight_segment_t PROGMEM rgb_off[]     = RGBLIGHT_LAYER_SEGMENTS({0, 1, HSV_OFF});

// Each value makes its color look about as bright as violet at 33% (84 of 255), the brightness the user chose.
// They were solved from the light each one sends out: QMK maps a value through the CIE 1931 curve (64 gives 12 of
// 255), then splits it among red, green and blue, and on a WS2812B green looks about 1.7 times as bright as red
// and 3.6 times as bright as blue (its 690, 405 and 190 mcd). The greens sit a step below and above the rest,
// one deep and one light with white in it, so HYPER and HHYPER stay apart; neither leans toward yellow or blue.
const rgblight_segment_t PROGMEM rgb_type[]    = RGBLIGHT_LAYER_SEGMENTS({0, 1, 191, 255, 84});  // violet, 270°
const rgblight_segment_t PROGMEM rgb_fn[]      = RGBLIGHT_LAYER_SEGMENTS({0, 1, 229, 200, 60});  // light pink, 322°
const rgblight_segment_t PROGMEM rgb_look[]    = RGBLIGHT_LAYER_SEGMENTS({0, 1, 146, 255, 69});  // sky blue, 205°
const rgblight_segment_t PROGMEM rgb_move[]    = RGBLIGHT_LAYER_SEGMENTS({0, 1, 167, 255, 106}); // deep blue, 235°
const rgblight_segment_t PROGMEM rgb_app[]     = RGBLIGHT_LAYER_SEGMENTS({0, 1, 89, 255, 49});   // deep green, 125°
const rgblight_segment_t PROGMEM rgb_hhyper[]  = RGBLIGHT_LAYER_SEGMENTS({0, 1, 85, 160, 57});   // light green, 120°
const rgblight_segment_t PROGMEM rgb_caps[]    = RGBLIGHT_LAYER_SEGMENTS({0, 1, 0, 255, 80});    // red

const rgblight_segment_t *const PROGMEM my_rgb_layers[] =
    RGBLIGHT_LAYERS_LIST(rgb_off, rgb_type, rgb_fn, rgb_look, rgb_move, rgb_app, rgb_hhyper, rgb_caps);

// QMK callback function that runs at the end of the keyboard initialization process
void keyboard_post_init_user(void) {
    rgblight_enable_noeeprom();
    rgblight_layers = my_rgb_layers;
    rgblight_set_layer_state(LIGHT_OFF, true);
}

static layer_state_t layers_on = 0;  // as layer_state_set_user() last returned them
static bool          caps_lock = false;
static bool          caps_word = false;

// Light the one segment that should show now, touching the LED only when that changes. Only the half plugged in
// sees the keys; RGBLIGHT_SPLIT carries its LED to the other.
static void rgb_render_state(void) {
    static uint8_t shown = LIGHT_NONE;
    if (!is_keyboard_master()) {
        return;
    }
    uint8_t want = caps_lock || caps_word ? LIGHT_CAPS : layers_light(layers_on, timer_read());
    if (want == shown) {
        return;
    }
    for (uint8_t i = LIGHT_TYPE; i < LIGHT_NONE; i++) {
        rgblight_set_layer_state(i, i == want);
    }
    shown = want;
}

// Called automatically when Caps Word state changes
void caps_word_set_user(bool active) {
    caps_word = active;
    rgb_render_state();
}

// Called when any LED state changes (caps lock, num lock, scroll lock)
bool led_update_user(led_t led_state) {
    caps_lock = led_state.caps_lock;
    rgb_render_state();
    return true;
}

// Update LED when layers change (unless overridden by caps states). Phoenix: the marker layers set first
// (layers.h).
layer_state_t layer_state_set_user(layer_state_t state) {
    state     = layers_state(state);
    layers_on = state;
    rgb_render_state();
    return state;
}

// Phoenix: Look and Move come with time alone, once ` or Esc has been held LED_HOLD_MS, and so does the fn layer's
// pink, once fn outlasts a tap
void housekeeping_task_user(void) {
    layers_task();
    rgb_render_state();
}
