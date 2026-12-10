// The layer keys of keymaps/phoenix/layers.h, on a small keymap: layer 1 gives ← on H, - on S and ctrl on caps;
// layer 2, fn's, F11 on S, standing for a media key.
//   1. The lock key held is layer 1 while held; tapped, it locks layer 1, lit violet; R1 tapped or held doesn't
//      unlock it; the lock key tapped again or caps does, caps sending nothing. R1 with caps is ctrl, locked or
//      not.
//   2. The fn key is F24 and layer 2 while down, so S gives F11 and H stays H. Its quick tap is an F24 tap that
//      arms fn, lit green with no marker layer; layer 2's pink waits for fn held past Karabiner's tap time, and
//      never comes with L3 down, when Karabiner makes fn ⇧.
//   3. R1 brings layer 1, the symbols with it.
//   4. L1, locked without R1: a space (with R1, test_space_key.cpp's R1 + L1).
//   5. R1 + caps + a key whose base key is a digit: ⌃ and that digit, not layer 1's symbol with Shift; layer 1's
//      other symbols keep their Shift. Here the 1 key and X both give ! on layer 1.
#include "keyboard_report_util.hpp"
#include "keycode.h"
#include "test_common.hpp"
#include "action_tapping.h"
#include "test_fixture.hpp"
#include "test_keymap_key.hpp"
#include "silakka.hpp"

using testing::_;
using testing::InSequence;

class Layers : public Silakka {
  protected:
    KeymapKey r1   = KeymapKey(0, 0, 0, LT(1, KC_ENT));
    KeymapKey lock = KeymapKey(0, 1, 0, QK_USER_2);
    KeymapKey fn   = KeymapKey(0, 2, 0, QK_USER_3);
    KeymapKey caps = KeymapKey(0, 3, 0, KC_CAPS);
    KeymapKey s    = KeymapKey(0, 4, 0, KC_S);
    KeymapKey h    = KeymapKey(0, 5, 0, KC_H);
    KeymapKey l1   = KeymapKey(0, 6, 0, LGUI_T(KC_SPC));
    KeymapKey one  = KeymapKey(0, 7, 0, KC_1);
    KeymapKey x    = KeymapKey(0, 8, 0, KC_X);
    KeymapKey l3   = KeymapKey(0, 9, 0, KC_LALT);

    void SetUp() override {
        Silakka::SetUp();
        set_layers({r1, lock, fn, caps, s, h, l1, one, x, l3, KeymapKey(1, 3, 0, KC_LCTL), KeymapKey(1, 4, 0, KC_MINUS),
                    KeymapKey(1, 5, 0, KC_LEFT), KeymapKey(1, 7, 0, KC_EXLM), KeymapKey(1, 8, 0, KC_EXLM),
                    KeymapKey(2, 4, 0, KC_F11)});
        test_thumbs_at(&l1.position, &r1.position);
    }

    void tap(KeymapKey &key) {
        key.press();
        run_one_scan_loop();
        key.release();
        run_one_scan_loop();
    }

    // A tap of key gives code, then nothing.
    void taps(TestDriver &driver, KeymapKey &key, uint16_t code) {
        InSequence seq;
        EXPECT_REPORT(driver, (code));
        EXPECT_EMPTY_REPORT(driver);
        tap(key);
        VERIFY_AND_CLEAR(driver);
    }

    // A tap of key sends nothing.
    void taps_nothing(TestDriver &driver, KeymapKey &key) {
        EXPECT_NO_REPORT(driver);
        tap(key);
        VERIFY_AND_CLEAR(driver);
    }
};

// 1. The lock

TEST_F(Layers, the_lock_key_locks_layer_1_lit_violet) {
    TestDriver driver;
    taps_nothing(driver, lock);
    EXPECT_EQ(test_light(), LIGHT_TYPE);
    taps(driver, h, KC_LEFT);
    taps(driver, s, KC_MINUS);
}

TEST_F(Layers, the_lock_key_held_is_layer_1_while_held) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_LEFT));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_H));
    EXPECT_EMPTY_REPORT(driver);
    lock.press();
    idle_for(30);
    tap(h);
    lock.release();
    run_one_scan_loop();
    tap(h);
    VERIFY_AND_CLEAR(driver);
}

TEST_F(Layers, the_lock_key_held_alone_past_a_tap_locks_nothing) {
    TestDriver driver;
    EXPECT_NO_REPORT(driver);
    lock.press();
    idle_for(400);
    lock.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
    taps(driver, h, KC_H);
}

TEST_F(Layers, the_lock_key_held_while_locked_keeps_the_lock) {
    TestDriver driver;
    taps_nothing(driver, lock);
    {
        InSequence seq;
        EXPECT_REPORT(driver, (KC_LEFT));
        EXPECT_EMPTY_REPORT(driver);
        lock.press();
        idle_for(30);
        tap(h);
        lock.release();
        run_one_scan_loop();
        VERIFY_AND_CLEAR(driver);
    }
    taps(driver, h, KC_LEFT);
}

TEST_F(Layers, r1_tapped_or_held_keeps_the_lock) {
    TestDriver driver;
    taps_nothing(driver, lock);
    taps(driver, r1, KC_ENTER);
    {
        InSequence seq;
        EXPECT_REPORT(driver, (KC_LEFT));
        EXPECT_EMPTY_REPORT(driver);
        r1.press();
        idle_for(30);
        tap(h);
        idle_for(30);
        r1.release();
        run_one_scan_loop();
        VERIFY_AND_CLEAR(driver);
    }
    taps(driver, h, KC_LEFT);
}

TEST_F(Layers, the_lock_key_again_unlocks) {
    TestDriver driver;
    taps_nothing(driver, lock);
    taps_nothing(driver, lock);
    taps(driver, h, KC_H);
}

TEST_F(Layers, caps_unlocks_and_sends_nothing) {
    TestDriver driver;
    taps_nothing(driver, lock);
    taps_nothing(driver, caps);
    taps(driver, h, KC_H);
    taps(driver, s, KC_S);
}

TEST_F(Layers, r1_with_caps_while_locked_is_ctrl_and_keeps_the_lock) {
    TestDriver driver;
    taps_nothing(driver, lock);
    {
        InSequence seq;
        EXPECT_REPORT(driver, (KC_LEFT_CTRL));
        EXPECT_REPORT(driver, (KC_LEFT_CTRL, KC_LEFT));
        EXPECT_REPORT(driver, (KC_LEFT_CTRL));
        EXPECT_EMPTY_REPORT(driver);
        r1.press();
        idle_for(30);
        caps.press();
        run_one_scan_loop();
        tap(h);
        caps.release();
        run_one_scan_loop();
        idle_for(30);
        r1.release();
        run_one_scan_loop();
        VERIFY_AND_CLEAR(driver);
    }
    taps(driver, h, KC_LEFT);
}

TEST_F(Layers, unlocked_r1_with_caps_is_ctrl) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_LEFT_CTRL));
    EXPECT_EMPTY_REPORT(driver);
    r1.press();
    idle_for(30);
    tap(caps);
    idle_for(30);
    r1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

// 2. The fn key

TEST_F(Layers, fn_held_is_f24_with_layer_2) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_F24));
    EXPECT_REPORT(driver, (KC_F24, KC_F11));
    EXPECT_REPORT(driver, (KC_F24));
    EXPECT_REPORT(driver, (KC_F24, KC_H));
    EXPECT_REPORT(driver, (KC_F24));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_S));
    EXPECT_EMPTY_REPORT(driver);
    fn.press();
    run_one_scan_loop();
    EXPECT_TRUE(layer_state_is(FN_LAYER));
    tap(s);
    tap(h);
    fn.release();
    run_one_scan_loop();
    EXPECT_FALSE(layer_state_is(FN_LAYER));
    tap(s);
    VERIFY_AND_CLEAR(driver);
}

// A quick tap, as for an app: no pink while it's down, then fn armed in HYPER's green, with no marker layer.
TEST_F(Layers, fn_tap_is_an_f24_tap_that_arms_fn_without_pink) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_F24));
    EXPECT_EMPTY_REPORT(driver);
    fn.press();
    idle_for(30);
    EXPECT_EQ(test_light(), LIGHT_NONE);
    fn.release();
    idle_for(30);
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(test_led_mode(), FN);
    EXPECT_EQ(test_light(), LIGHT_APP);
    EXPECT_FALSE(layer_state_is(HYPER_LAYER));
}

// L3 held, then fn: Karabiner's ⇧ (⇧⌥, alone ⇧Tab), not its fn, so no pink however long fn stays down.
TEST_F(Layers, fn_held_under_l3_lights_no_pink) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(testing::AnyNumber());
    l3.press();
    idle_for(30);
    fn.press();
    idle_for(300);
    EXPECT_TRUE(layer_state_is(FN_LAYER));
    EXPECT_EQ(test_light(), LIGHT_NONE);
    fn.release();
    idle_for(30);
    l3.release();
    idle_for(30);
    EXPECT_EQ(test_light(), LIGHT_NONE);
}

TEST_F(Layers, layer_2_lights_pink_once_fn_outlasts_a_tap) {
    TestDriver driver;
    EXPECT_REPORT(driver, (KC_F24));
    fn.press();
    idle_for(150);
    EXPECT_TRUE(test_fn_may_tap());
    EXPECT_EQ(test_light(), LIGHT_NONE);
    idle_for(60);
    EXPECT_FALSE(test_fn_may_tap());
    EXPECT_EQ(test_light(), LIGHT_FN);
    VERIFY_AND_CLEAR(driver);
    EXPECT_EMPTY_REPORT(driver);
    fn.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

TEST_F(Layers, fn_tapped_while_locked_keeps_layer_1) {
    TestDriver driver;
    taps_nothing(driver, lock);
    taps(driver, fn, KC_F24);
    taps(driver, s, KC_MINUS);
}

// 3. R1

TEST_F(Layers, r1_brings_layer_1_with_the_symbols) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_MINUS));
    EXPECT_EMPTY_REPORT(driver);
    r1.press();
    idle_for(30);
    tap(s);
    idle_for(30);
    r1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

// 4. L1

// Layer 1 leaves L1's place transparent, as Vial's does, so L1 is the base's: ⌘ at its press, taken back before
// the space.
TEST_F(Layers, l1_while_locked_without_r1_is_a_space) {
    TestDriver driver;
    taps_nothing(driver, lock);
    {
        InSequence seq;
        EXPECT_REPORT(driver, (KC_LEFT_GUI));
        EXPECT_EMPTY_REPORT(driver);
        EXPECT_REPORT(driver, (KC_SPACE));
        EXPECT_EMPTY_REPORT(driver);
        tap(l1);
        VERIFY_AND_CLEAR(driver);
    }
    taps(driver, h, KC_LEFT);
}

// 5. Digits under ctrl

TEST_F(Layers, r1_with_caps_types_the_digit_not_its_symbol) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_LEFT_CTRL));
    EXPECT_REPORT(driver, (KC_LEFT_CTRL, KC_1));
    EXPECT_REPORT(driver, (KC_LEFT_CTRL));
    EXPECT_EMPTY_REPORT(driver);
    r1.press();
    run_one_scan_loop();
    caps.press();
    run_one_scan_loop();
    tap(one);
    caps.release();
    run_one_scan_loop();
    r1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

TEST_F(Layers, r1_with_caps_keeps_the_shift_of_a_symbol_off_a_digit) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_LEFT_CTRL));
    EXPECT_REPORT(driver, (KC_LEFT_CTRL, KC_LEFT_SHIFT));
    EXPECT_REPORT(driver, (KC_LEFT_CTRL, KC_LEFT_SHIFT, KC_1));
    EXPECT_REPORT(driver, (KC_LEFT_CTRL, KC_LEFT_SHIFT));
    EXPECT_REPORT(driver, (KC_LEFT_CTRL));
    EXPECT_EMPTY_REPORT(driver);
    r1.press();
    run_one_scan_loop();
    caps.press();
    run_one_scan_loop();
    tap(x);
    caps.release();
    run_one_scan_loop();
    r1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

// ctrl let go first: the digit stays down until its key comes up, then goes with it.
TEST_F(Layers, the_digit_lets_go_with_its_key) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_LEFT_CTRL));
    EXPECT_REPORT(driver, (KC_LEFT_CTRL, KC_1));
    EXPECT_REPORT(driver, (KC_1));
    EXPECT_EMPTY_REPORT(driver);
    r1.press();
    run_one_scan_loop();
    caps.press();
    run_one_scan_loop();
    one.press();
    run_one_scan_loop();
    caps.release();
    run_one_scan_loop();
    one.release();
    run_one_scan_loop();
    r1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

TEST_F(Layers, r1_without_caps_types_the_symbol) {
    TestDriver driver;
    InSequence seq;
    EXPECT_REPORT(driver, (KC_LEFT_SHIFT));
    EXPECT_REPORT(driver, (KC_LEFT_SHIFT, KC_1));
    EXPECT_REPORT(driver, (KC_LEFT_SHIFT));
    EXPECT_EMPTY_REPORT(driver);
    r1.press();
    run_one_scan_loop();
    tap(one);
    r1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}
