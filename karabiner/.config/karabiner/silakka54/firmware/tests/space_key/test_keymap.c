// The keymap glue of keymaps/phoenix/keymap.c for the tests, around the same space_key.h, led_mode.h and layers.h
// (test.sh copies them here), with QMK's plain terms in place of Vial's settings, as macos.json has them: the
// tapping term, R1's own time alone, and Permissive Hold and Hold On Other Key Press off. Each fixture puts L1 and
// R1 where its keymap has them (test_thumbs_at). The tap dances are vial.c's code, copied below.
#include "quantum.h"
#include "space_key.h"
#include "led_mode.h"
#include "layers.h"

uint16_t r1_alone_term(void) {
    return R1_TERM;
}

bool pre_process_record_user(uint16_t keycode, keyrecord_t *record) {
    if (!led_pre_process(keycode, record) || !dual_caps(keycode, record)) {
        return false;
    }
    dual_track(record);
    dual_cmd(keycode, record);
    return true;
}

bool process_record_user(uint16_t keycode, keyrecord_t *record) {
    dual_cmd_decided(keycode, record);
    return led_process(layers_sends(keycode), record) && layers_process(keycode, record);
}

layer_state_t layer_state_set_user(layer_state_t state) {
    return layers_state(state);
}

void housekeeping_task_user(void) {
    layers_task();
}

// For the tests, which can't reach the headers' state: where a fixture's L1 and R1 are (NULL for one it lacks),
// a fresh start (the modes' guesses, the fn key, L1's early ⌘, the digits under ctrl and Layer Lock), the mode
// now and the LED's light now.
void test_thumbs_at(const keypos_t *l1, const keypos_t *r1) {
    static const keypos_t none = {.col = MATRIX_COLS, .row = MATRIX_ROWS};  // no key's place
    l1_at = l1 ? *l1 : none;
    r1_at = r1 ? *r1 : none;
}

void test_led_reset(void) {
    memset(&led, 0, sizeof(led));
    fn_down        = false;
    dual_cmd_early = false;
    memset(ctrl_digit_keys, 0, sizeof(ctrl_digit_keys));
    layer_lock_all_off();
}

int test_led_mode(void) {
    return led_mode(timer_read());
}

int test_light(void) {
    return layers_light(layer_state, timer_read());
}

bool test_fn_may_tap(void) {
    return layers_fn_may_tap(timer_read());
}

// The tap dances, as macos.json has them with their 200 ms terms: 0, R3 [QK_USER_0, QK_USER_0, QK_USER_1,
// QK_USER_1], and 1, the bottom-left [LGUI(KC_SPC), QK_USER_5, 0, 0]. Vial sends a keycode above QK_MODS_MAX as a
// made-up key event: action_exec() at a position outside the matrix that looks up as that keycode. Here the
// stand-ins are spare positions, (8, 3), (9, 3) and (7, 3), where the tests put QK_USER_0, QK_USER_1 and QK_USER_5.
#define TD_TERM 200

enum { SINGLE_TAP = 1, SINGLE_HOLD, DOUBLE_TAP, DOUBLE_HOLD, DOUBLE_SINGLE_TAP, MORE_TAPS };

typedef struct {
    uint16_t on_tap, on_hold, on_double_tap, on_tap_hold;
} td_entry_t;

static const td_entry_t td_entries[] = {
    {QK_USER_0, QK_USER_0, QK_USER_1, QK_USER_1},
    {LGUI(KC_SPC), QK_USER_5, 0, 0},
};

static uint8_t dance_state[ARRAY_SIZE(td_entries)];

static void vial_keycode_event(uint16_t keycode, bool pressed) {
    keypos_t key = {.col = keycode == QK_USER_0 ? 8 : keycode == QK_USER_1 ? 9 : 7, .row = 3};
    action_exec((keyevent_t){.type = KEY_EVENT, .key = key, .pressed = pressed, .time = timer_read() | 1});
}

static void vial_keycode_down(uint16_t keycode) {
    if (keycode <= QK_MODS_MAX) {
        register_code16(keycode);
    } else {
        vial_keycode_event(keycode, true);
    }
}

static void vial_keycode_up(uint16_t keycode) {
    if (keycode <= QK_MODS_MAX) {
        unregister_code16(keycode);
    } else {
        vial_keycode_event(keycode, false);
    }
}

static void vial_keycode_tap(uint16_t keycode) {
    vial_keycode_down(keycode);
    vial_keycode_up(keycode);
}

static uint8_t dance_step(tap_dance_state_t *state) {
    if (state->count == 1) {
        if (state->interrupted || !state->pressed) return SINGLE_TAP;
        else return SINGLE_HOLD;
    } else if (state->count == 2) {
        if (state->interrupted) return DOUBLE_SINGLE_TAP;
        else if (state->pressed) return DOUBLE_HOLD;
        else return DOUBLE_TAP;
    }
    return MORE_TAPS;
}

static void on_dance(tap_dance_state_t *state, void *user_data) {
    uint16_t kc = td_entries[(uintptr_t)user_data].on_tap;
    if (kc) {
        if (state->count == 3) {
            vial_keycode_tap(kc);
            vial_keycode_tap(kc);
            vial_keycode_tap(kc);
        } else if (state->count > 3) {
            vial_keycode_tap(kc);
        }
    }
}

static void on_dance_finished(tap_dance_state_t *state, void *user_data) {
    uint8_t    index   = (uintptr_t)user_data;
    td_entry_t td      = td_entries[index];
    dance_state[index] = dance_step(state);
    switch (dance_state[index]) {
        case SINGLE_TAP:
            if (td.on_tap) vial_keycode_down(td.on_tap);
            break;
        case SINGLE_HOLD:
            if (td.on_hold) vial_keycode_down(td.on_hold);
            else if (td.on_tap) vial_keycode_down(td.on_tap);
            break;
        case DOUBLE_TAP:
            if (td.on_double_tap) {
                vial_keycode_down(td.on_double_tap);
            } else if (td.on_tap) {
                vial_keycode_tap(td.on_tap);
                vial_keycode_down(td.on_tap);
            }
            break;
        case DOUBLE_HOLD:
            if (td.on_tap_hold) {
                vial_keycode_down(td.on_tap_hold);
            } else if (td.on_tap) {
                vial_keycode_tap(td.on_tap);
                vial_keycode_down(td.on_hold ? td.on_hold : td.on_tap);
            } else if (td.on_hold) {
                vial_keycode_down(td.on_hold);
            }
            break;
        case DOUBLE_SINGLE_TAP:
            if (td.on_tap) {
                vial_keycode_tap(td.on_tap);
                vial_keycode_down(td.on_tap);
            }
            break;
    }
}

static void on_dance_reset(tap_dance_state_t *state, void *user_data) {
    uint8_t    index   = (uintptr_t)user_data;
    td_entry_t td      = td_entries[index];
    uint8_t    st      = dance_state[index];
    state->count       = 0;
    dance_state[index] = 0;
    switch (st) {
        case SINGLE_TAP:
        case DOUBLE_SINGLE_TAP:
            if (td.on_tap) vial_keycode_up(td.on_tap);
            break;
        case SINGLE_HOLD:
            if (td.on_hold) vial_keycode_up(td.on_hold);
            else if (td.on_tap) vial_keycode_up(td.on_tap);
            break;
        case DOUBLE_TAP:
            if (td.on_double_tap) vial_keycode_up(td.on_double_tap);
            else if (td.on_tap) vial_keycode_up(td.on_tap);
            break;
        case DOUBLE_HOLD:
            if (td.on_tap_hold) vial_keycode_up(td.on_tap_hold);
            else if (td.on_tap) vial_keycode_up(td.on_hold ? td.on_hold : td.on_tap);
            else if (td.on_hold) vial_keycode_up(td.on_hold);
            break;
    }
}

tap_dance_action_t tap_dance_actions[] = {
    {.fn = {on_dance, on_dance_finished, on_dance_reset, NULL}, .user_data = (void *)0},
    {.fn = {on_dance, on_dance_finished, on_dance_reset, NULL}, .user_data = (void *)1},
};

uint16_t get_tapping_term(uint16_t keycode, keyrecord_t *record) {
    if (IS_QK_TAP_DANCE(keycode)) {
        return TD_TERM;
    }
    return dual_tapping_term(record, TAPPING_TERM);
}

bool get_permissive_hold(uint16_t keycode, keyrecord_t *record) {
    return dual_permissive_hold(record, false);
}

bool get_hold_on_other_key_press(uint16_t keycode, keyrecord_t *record) {
    return dual_hold_on_other_key_press(record, false);
}
