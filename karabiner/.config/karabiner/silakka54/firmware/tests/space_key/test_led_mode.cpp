// The modes (keymaps/phoenix/led_mode.h), guessed from the keys this keyboard sends, their marker layers and the
// LED's light (layers.h).
//   1. Look: ` held past 200 ms; Move: ` with Shift, L2 (F23) or fn (F24) down first, for the whole press, or
//      with Shift or L2 pressed after it, while that's down, or Esc, past 200 ms; a typed ` stays plain.
//   2. HYPER_KEY and HHYPER_KEY send right ⌘ and right ⌥. HYPER's tap disarms HYPER or HHYPER, or else arms
//      HYPER; HHYPER's disarms HHYPER, or else arms it in HYPER's place; fn's F24 toggles fn. Only taps Karabiner counts
//      arm: quick, no key between, and fn's with no modifier down (under L3's ⌥ or L2's Shift, it isn't fn).
//   3. A key that types disarms, L1's space too; L1 held for ⌘ doesn't.
//   4. R3 as Vial's tap dance 0 sends HYPER_KEY and HHYPER_KEY (test_keymap.c): each of its ends presses right ⌘
//      or right ⌥ and lets it go again.
//   5. Each mode's marker layer is on while the mode is, lit in its color; fn armed lights green with none.
//   6. The bottom-left's hold, tap dance 1, sends SHIFT_KEY: left Shift while held, Move with `; its tap ⌘Space.
#include "keyboard_report_util.hpp"
#include "keycode.h"
#include "test_common.hpp"
#include "action_tapping.h"
#include "test_fixture.hpp"
#include "test_keymap_key.hpp"
#include "silakka.hpp"

using testing::_;
using testing::AnyNumber;
using testing::InSequence;

class LedMode : public Silakka {
  protected:
    KeymapKey grave  = KeymapKey(0, 0, 0, KC_GRV);
    KeymapKey esc    = KeymapKey(0, 1, 0, KC_ESC);
    KeymapKey shift  = KeymapKey(0, 2, 0, KC_LSFT);
    KeymapKey l2     = KeymapKey(0, 3, 0, KC_F23);
    KeymapKey fn     = KeymapKey(0, 4, 0, KC_F24);
    KeymapKey hyper  = KeymapKey(0, 5, 0, QK_USER_0);
    KeymapKey hhyper = KeymapKey(0, 6, 0, QK_USER_1);
    KeymapKey a      = KeymapKey(0, 7, 0, KC_A);
    KeymapKey l1     = KeymapKey(0, 8, 0, LGUI_T(KC_SPC));
    KeymapKey l3     = KeymapKey(0, 9, 0, KC_LALT);

    void SetUp() override {
        Silakka::SetUp();
        set_layers({grave, esc, shift, l2, fn, hyper, hhyper, a, l1, l3});
        test_thumbs_at(&l1.position, nullptr);
    }

    // Which marker layers are on, as a bit each: Look, Move, HYPER, HHYPER.
    int markers() {
        return layer_state_is(LOOK_LAYER) | layer_state_is(MOVE_LAYER) << 1 | layer_state_is(HYPER_LAYER) << 2 |
               layer_state_is(HHYPER_LAYER) << 3;
    }

    void tap(KeymapKey &key) {
        key.press();
        idle_for(30);
        key.release();
        idle_for(30);
    }
};

// 1. Look and Move

TEST_F(LedMode, grave_held_is_look) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    grave.press();
    idle_for(150);
    EXPECT_EQ(test_led_mode(), PLAIN);
    idle_for(60);
    EXPECT_EQ(test_led_mode(), LOOK);
    grave.release();
    run_one_scan_loop();
    EXPECT_EQ(test_led_mode(), PLAIN);
}

TEST_F(LedMode, typed_grave_stays_plain) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    grave.press();
    idle_for(60);
    EXPECT_EQ(test_led_mode(), PLAIN);
    grave.release();
    idle_for(200);
    EXPECT_EQ(test_led_mode(), PLAIN);
}

// Shift first: Move for the whole press of `, as Karabiner keeps WINKEY2 once Shift is let go.
TEST_F(LedMode, shift_then_grave_is_move_for_the_whole_press) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    shift.press();
    run_one_scan_loop();
    grave.press();
    idle_for(210);
    EXPECT_EQ(test_led_mode(), MOVE);
    shift.release();
    run_one_scan_loop();
    EXPECT_EQ(test_led_mode(), MOVE);
    grave.release();
    run_one_scan_loop();
    EXPECT_EQ(test_led_mode(), PLAIN);
}

// ` first, then L2: Move while L2 is down, as Karabiner's "Silakka54 ~<F23> := <WINKEY2>".
TEST_F(LedMode, grave_then_l2_is_move_while_l2_is_down) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    grave.press();
    idle_for(50);
    l2.press();
    idle_for(160);
    EXPECT_EQ(test_led_mode(), MOVE);
    l2.release();
    run_one_scan_loop();
    EXPECT_EQ(test_led_mode(), LOOK);
    grave.release();
    run_one_scan_loop();
}

// Karabiner makes fn + ` WINKEY2, as it does Shift + `.
TEST_F(LedMode, grave_with_fn_is_move) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    fn.press();
    run_one_scan_loop();
    grave.press();
    idle_for(210);
    EXPECT_EQ(test_led_mode(), MOVE);
    fn.release();
    run_one_scan_loop();
    EXPECT_EQ(test_led_mode(), MOVE);
    grave.release();
    run_one_scan_loop();
    EXPECT_EQ(test_led_mode(), PLAIN);
}

// ` first, then fn: still Look, as Karabiner has no rule for fn after `.
TEST_F(LedMode, grave_then_fn_stays_look) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    grave.press();
    idle_for(50);
    fn.press();
    idle_for(160);
    EXPECT_EQ(test_led_mode(), LOOK);
    fn.release();
    grave.release();
    run_one_scan_loop();
}

TEST_F(LedMode, esc_held_is_move) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    esc.press();
    idle_for(210);
    EXPECT_EQ(test_led_mode(), MOVE);
    esc.release();
    run_one_scan_loop();
    EXPECT_EQ(test_led_mode(), PLAIN);
}

// 2. Armed

TEST_F(LedMode, hyper_tap_sends_right_gui_and_arms) {
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_RIGHT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    tap(hyper);
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(test_led_mode(), HYPER);
}

TEST_F(LedMode, hhyper_replaces_hyper_and_hyper_clears_either) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    tap(hyper);
    EXPECT_EQ(test_led_mode(), HYPER);
    tap(hhyper);
    EXPECT_EQ(test_led_mode(), HHYPER);
    tap(hyper);
    EXPECT_EQ(test_led_mode(), PLAIN);
    tap(hyper);
    EXPECT_EQ(test_led_mode(), HYPER);
    tap(hyper);
    EXPECT_EQ(test_led_mode(), PLAIN);
    tap(hhyper);
    EXPECT_EQ(test_led_mode(), HHYPER);
    tap(hhyper);
    EXPECT_EQ(test_led_mode(), PLAIN);
}

TEST_F(LedMode, hhyper_sends_right_alt) {
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_RIGHT_ALT));
    EXPECT_EMPTY_REPORT(driver);
    tap(hhyper);
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(test_led_mode(), HHYPER);
}

TEST_F(LedMode, fn_tap_toggles) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    tap(fn);
    EXPECT_EQ(test_led_mode(), FN);
    tap(fn);
    EXPECT_EQ(test_led_mode(), PLAIN);
}

// fn tapped with L3 down is Karabiner's ⇧Tab, with L2 down Shift + F24: neither arms its sticky fn. Alone again, it
// arms.
TEST_F(LedMode, fn_tapped_under_a_modifier_arms_nothing) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    l3.press();
    idle_for(30);
    tap(fn);
    EXPECT_EQ(test_led_mode(), PLAIN);
    l3.release();
    idle_for(30);
    l2.press();
    idle_for(30);
    tap(fn);
    EXPECT_EQ(test_led_mode(), PLAIN);
    l2.release();
    idle_for(30);
    tap(fn);
    EXPECT_EQ(test_led_mode(), FN);
}

TEST_F(LedMode, hyper_held_over_a_key_arms_nothing) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    hyper.press();
    idle_for(20);
    a.press();
    idle_for(20);
    a.release();
    idle_for(20);
    hyper.release();
    run_one_scan_loop();
    EXPECT_EQ(test_led_mode(), PLAIN);
}

TEST_F(LedMode, slow_hyper_arms_nothing) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    hyper.press();
    idle_for(250);
    hyper.release();
    run_one_scan_loop();
    EXPECT_EQ(test_led_mode(), PLAIN);
}

// 3. Disarming

TEST_F(LedMode, a_letter_disarms) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    tap(hyper);
    tap(a);
    EXPECT_EQ(test_led_mode(), PLAIN);
}

TEST_F(LedMode, a_space_disarms_but_a_held_cmd_does_not) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    tap(hyper);
    l1.press();
    idle_for(400);
    l1.release();
    idle_for(30);
    EXPECT_EQ(test_led_mode(), HYPER);
    tap(l1);
    EXPECT_EQ(test_led_mode(), PLAIN);
}

// 4. R3 through Vial's tap dance

class R3Dance : public Silakka {
  protected:
    KeymapKey r3     = KeymapKey(0, 0, 0, TD(0));
    KeymapKey letter = KeymapKey(0, 1, 0, KC_S);
    KeymapKey r1     = KeymapKey(0, 2, 0, LT(1, KC_ENT));
    KeymapKey hyper  = KeymapKey(0, 8, 3, QK_USER_0);  // the stand-ins for Vial's made-up key (test_keymap.c)
    KeymapKey hhyper = KeymapKey(0, 9, 3, QK_USER_1);

    void SetUp() override {
        Silakka::SetUp();
        set_layers({r3, letter, r1, hyper, hhyper});
        test_thumbs_at(nullptr, &r1.position);
    }

    void tap(KeymapKey &key) {
        key.press();
        idle_for(30);
        key.release();
        idle_for(30);
    }
};

TEST_F(R3Dance, a_tap_taps_right_gui_and_arms_hyper) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_RIGHT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    tap(r3);
    idle_for(200);  // the dance ends 200 ms after the press
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(get_mods(), 0);
    EXPECT_EQ(test_led_mode(), HYPER);
}

TEST_F(R3Dance, a_tap_then_a_letter_taps_right_gui_before_the_letter) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_RIGHT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_S));
    EXPECT_EMPTY_REPORT(driver);
    tap(r3);
    tap(letter);
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(get_mods(), 0);
    EXPECT_EQ(test_led_mode(), PLAIN);
}

TEST_F(R3Dance, two_taps_tap_right_alt_and_arm_hhyper) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_RIGHT_ALT));
    EXPECT_EMPTY_REPORT(driver);
    tap(r3);
    tap(r3);
    idle_for(200);
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(get_mods(), 0);
    EXPECT_EQ(test_led_mode(), HHYPER);
}

// Two taps with a letter inside the dance's 200 ms: vial.c makes it two right ⌘ taps, so HYPER comes and goes.
TEST_F(R3Dance, two_taps_then_a_letter_tap_right_gui_twice) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_RIGHT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_RIGHT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_S));
    EXPECT_EMPTY_REPORT(driver);
    tap(r3);
    tap(r3);
    tap(letter);
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(get_mods(), 0);
    EXPECT_EQ(test_led_mode(), PLAIN);
}

// HYPER then Enter, as for playback: right ⌘ tapped, then Enter.
TEST_F(R3Dance, a_tap_then_r1_taps_right_gui_then_enter) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_RIGHT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_ENTER));
    EXPECT_EMPTY_REPORT(driver);
    tap(r3);
    tap(r1);
    idle_for(300);
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(get_mods(), 0);
}

TEST_F(R3Dance, a_tap_then_a_hold_holds_right_alt_until_let_go) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_RIGHT_ALT));
    EXPECT_EMPTY_REPORT(driver);
    tap(r3);
    r3.press();
    idle_for(300);
    r3.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(get_mods(), 0);
}

TEST_F(R3Dance, a_hold_holds_right_gui_until_let_go) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_RIGHT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    r3.press();
    idle_for(400);
    r3.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(get_mods(), 0);
    EXPECT_EQ(test_led_mode(), PLAIN);
}

// 5. Marker layers and lights

// ` held: Look's layer from 200 ms, sky blue; Shift with it, Move's instead, deep blue; neither once ` is up.
TEST_F(LedMode, look_and_move_layers_follow_the_grave_key) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    grave.press();
    idle_for(150);
    EXPECT_EQ(markers(), 0);
    idle_for(60);
    EXPECT_EQ(markers(), 1);
    EXPECT_EQ(test_light(), LIGHT_LOOK);
    shift.press();
    run_one_scan_loop();
    EXPECT_EQ(markers(), 2);
    EXPECT_EQ(test_light(), LIGHT_MOVE);
    shift.release();
    run_one_scan_loop();
    EXPECT_EQ(markers(), 1);
    grave.release();
    run_one_scan_loop();
    EXPECT_EQ(markers(), 0);
    EXPECT_EQ(test_light(), LIGHT_NONE);
}

TEST_F(LedMode, move_layer_while_esc_is_held) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    esc.press();
    idle_for(210);
    EXPECT_EQ(markers(), 2);
    EXPECT_EQ(test_light(), LIGHT_MOVE);
    esc.release();
    run_one_scan_loop();
    EXPECT_EQ(markers(), 0);
}

// HYPER's tap: its layer, deep green; HHYPER's tap, its layer in HYPER's place, light green; a letter, neither.
TEST_F(LedMode, hyper_and_hhyper_layers_while_armed) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    tap(hyper);
    EXPECT_EQ(markers(), 4);
    EXPECT_EQ(test_light(), LIGHT_APP);
    tap(hhyper);
    EXPECT_EQ(markers(), 8);
    EXPECT_EQ(test_light(), LIGHT_HHYPER);
    tap(a);
    EXPECT_EQ(markers(), 0);
    EXPECT_EQ(test_light(), LIGHT_NONE);
}

TEST_F(LedMode, fn_armed_lights_green_without_a_marker_layer) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    tap(fn);
    EXPECT_EQ(test_led_mode(), FN);
    EXPECT_EQ(markers(), 0);
    EXPECT_EQ(test_light(), LIGHT_APP);
}

// 6. The bottom-left's Shift through Vial's tap dance

class ShiftDance : public Silakka {
  protected:
    KeymapKey bottom_left = KeymapKey(0, 0, 0, TD(1));
    KeymapKey grave       = KeymapKey(0, 1, 0, KC_GRV);
    KeymapKey shift       = KeymapKey(0, 7, 3, QK_USER_5);  // the stand-in for Vial's made-up key (test_keymap.c)

    void SetUp() override {
        Silakka::SetUp();
        set_layers({bottom_left, grave, shift});
        test_thumbs_at(nullptr, nullptr);
    }
};

TEST_F(ShiftDance, a_hold_holds_left_shift_until_let_go) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_LEFT_SHIFT));
    EXPECT_EMPTY_REPORT(driver);
    bottom_left.press();
    idle_for(300);
    bottom_left.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(get_mods(), 0);
}

// Held past the dance's 200 ms, then ` held: Move, as Karabiner's Shift + `.
TEST_F(ShiftDance, a_hold_with_grave_is_move) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    bottom_left.press();
    idle_for(250);
    grave.press();
    idle_for(210);
    EXPECT_EQ(test_led_mode(), MOVE);
    EXPECT_TRUE(layer_state_is(MOVE_LAYER));
    grave.release();
    run_one_scan_loop();
    bottom_left.release();
    run_one_scan_loop();
    EXPECT_EQ(get_mods(), 0);
}

TEST_F(ShiftDance, a_tap_is_cmd_space) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_SPACE));
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    bottom_left.press();
    idle_for(30);
    bottom_left.release();
    idle_for(200);
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(get_mods(), 0);
}
