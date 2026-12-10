// The Silakka54's two inner thumbs on QMK's own tap-hold code, with the rules of keymaps/phoenix/space_key.h
// and layers.h and the terms macos.json sets. Times are in ms, shaped on the user's measured presses (12-05). Each
// fixture puts L1 and R1 where its keymap has them (test_thumbs_at), as the keyboard finds them by their place.
// R1, LT(1, KC_ENT): layer 1 gives [ on D, F2 on Bspc, ] on F and F3 on J (standing for ctrl + J).
//   1. Alone: let go within its own time (300), Enter, a slow press too; later, nothing.
//   2. With a key: layer 1 at once, however quick the chord and whichever comes up first, Bspc and J too.
// L1, LGUI_T(KC_SPC), QMK's own tap-hold by the tapping term (200), its ⌘ out the moment it goes down (for a
// click, which the keyboard never sees):
//   3. Alone: ⌘ at once; let go within 200, ⌘ back, then a space; held past 200, ⌘ alone.
//   4. Let go within 200: ⌘ back, a space, then the keys pressed meanwhile: rolls, nests, " just" and Bspc alike;
//      never ⌘ with the space or those keys, R1 and a symbol pressed meanwhile included.
//   5. Still down at 200: ⌘ on every key pressed meanwhile, even one let go, and on the keys after; a tap then
//      a hold is a space and ⌘.
//   6. Bspc: ⌘ + Bspc by the same rules, each later Bspc at once, before L1 comes up.
// R1 + L1, with layer 1 as Vial's: L1's place transparent, [ on D, ↑ on K and ← on H:
//   7. L1 is L1 whichever thumb went first, ⌘ at its press: tapped, a Space, layer 1 kept, a key rolled inside
//      too; still down at 200, ⌘ with layer 1's [ and arrows, D struck inside the term or after it; R1 let go,
//      before or after 200, ⌘ on the base's keys; layer 1 locked, R1 up, the same, the lock kept. R1 sends no
//      Enter, and each alone is as before.
// caps + L1:
//   8. Under caps held, L1 is a space at once, each tap, whichever comes up first; caps alone goes out at once.
// By place:
//   9. The rules follow the places, not the keycodes: Space/Shift at L1's place is a space at once under caps and
//      sends no Shift at its press, Space/⌘ elsewhere waits as QMK's own, no ⌘ at its press; another layer tap at
//      R1's place is its layer with any key at once, Enter/layer 1 elsewhere QMK's own.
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
using testing::Truly;

class EnterKey : public Silakka {
  protected:
    KeymapKey r1         = KeymapKey(0, 0, 0, LT(1, KC_ENT));
    KeymapKey d          = KeymapKey(0, 1, 0, KC_D);
    KeymapKey bspc       = KeymapKey(0, 3, 0, KC_BACKSPACE);
    KeymapKey f          = KeymapKey(0, 4, 0, KC_F);
    KeymapKey j          = KeymapKey(0, 5, 0, KC_J);
    KeymapKey d_layer    = KeymapKey(1, 1, 0, KC_LEFT_BRACKET);
    KeymapKey bspc_layer = KeymapKey(1, 3, 0, KC_F2);
    KeymapKey f_layer    = KeymapKey(1, 4, 0, KC_RIGHT_BRACKET);
    KeymapKey j_layer    = KeymapKey(1, 5, 0, KC_F3);

    void SetUp() override {
        Silakka::SetUp();
        set_layers({r1, d, bspc, f, j, d_layer, bspc_layer, f_layer, j_layer});
        test_thumbs_at(nullptr, &r1.position);
    }

    // R1 down, the key down `down` later: its layer-1 key at once. R1 comes up `r1_up` after the key went
    // down, before it; with r1_up 0, the key comes up first.
    void layer_1_at_once(KeymapKey &key, uint8_t layer_code, uint16_t down, uint16_t r1_up) {
        TestDriver driver;
        InSequence s;
        EXPECT_NO_REPORT(driver);
        r1.press();
        idle_for(down);
        VERIFY_AND_CLEAR(driver);

        EXPECT_REPORT(driver, (layer_code));
        key.press();
        run_one_scan_loop();
        VERIFY_AND_CLEAR(driver);

        if (r1_up) {
            EXPECT_NO_REPORT(driver);
            idle_for(r1_up - 1);
            r1.release();
            run_one_scan_loop();
            VERIFY_AND_CLEAR(driver);
        }
        EXPECT_EMPTY_REPORT(driver);
        idle_for(30);
        key.release();
        run_one_scan_loop();
        VERIFY_AND_CLEAR(driver);

        if (!r1_up) {
            EXPECT_NO_REPORT(driver);
            idle_for(100);
            r1.release();
            run_one_scan_loop();
            VERIFY_AND_CLEAR(driver);
        }
    }
};

// 1. R1 alone

TEST_F(EnterKey, quick_tap_types_enter) {
    TestDriver driver;
    InSequence s;
    EXPECT_NO_REPORT(driver);
    r1.press();
    idle_for(100);
    VERIFY_AND_CLEAR(driver);

    EXPECT_REPORT(driver, (KC_ENTER));
    EXPECT_EMPTY_REPORT(driver);
    r1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

// A hesitant press, past L1's 200 but within R1's 300, is still Enter.
TEST_F(EnterKey, slow_tap_within_its_time_types_enter) {
    TestDriver driver;
    InSequence s;
    EXPECT_NO_REPORT(driver);
    r1.press();
    idle_for(250);
    VERIFY_AND_CLEAR(driver);

    EXPECT_REPORT(driver, (KC_ENTER));
    EXPECT_EMPTY_REPORT(driver);
    r1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

TEST_F(EnterKey, long_press_alone_types_nothing) {
    TestDriver driver;
    InSequence s;
    EXPECT_NO_REPORT(driver);
    r1.press();
    idle_for(500);
    r1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

// 2. R1 with a key

TEST_F(EnterKey, struck_together_gives_layer_1) {
    layer_1_at_once(d, KC_LEFT_BRACKET, 3, 70);
}

// The once-measured quick chord: the key at 31, the thumb up at 136; no Enter.
TEST_F(EnterKey, quick_chord_let_go_first_gives_layer_1) {
    layer_1_at_once(d, KC_LEFT_BRACKET, 31, 105);
}

TEST_F(EnterKey, key_let_go_first_gives_layer_1) {
    layer_1_at_once(d, KC_LEFT_BRACKET, 90, 0);
}

TEST_F(EnterKey, j_with_r1_gives_layer_1_at_once) {
    layer_1_at_once(j, KC_F3, 20, 0);
}

TEST_F(EnterKey, backspace_soon_after_r1_gives_layer_1) {
    layer_1_at_once(bspc, KC_F2, 40, 0);
}

TEST_F(EnterKey, two_keys_with_r1_held_both_give_layer_1) {
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_LEFT_BRACKET));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_RIGHT_BRACKET));
    EXPECT_EMPTY_REPORT(driver);
    r1.press();
    idle_for(50);
    d.press();
    idle_for(30);
    d.release();
    idle_for(5);
    f.press();
    run_one_scan_loop();
    f.release();
    run_one_scan_loop();
    idle_for(100);
    r1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

class SpaceCmd : public Silakka {
  protected:
    KeymapKey l1   = KeymapKey(0, 0, 0, LGUI_T(KC_SPC));
    KeymapKey t    = KeymapKey(0, 1, 0, KC_T);
    KeymapKey j    = KeymapKey(0, 2, 0, KC_J);
    KeymapKey bspc = KeymapKey(0, 3, 0, KC_BACKSPACE);
    KeymapKey two  = KeymapKey(0, 4, 0, KC_2);

    void SetUp() override {
        Silakka::SetUp();
        set_layers({l1, t, j, bspc, two});
        test_thumbs_at(&l1.position, nullptr);
    }

    // L1 down: ⌘ at once, and nothing more while QMK waits.
    void press_l1(TestDriver &driver) {
        EXPECT_REPORT(driver, (KC_LEFT_GUI));
        l1.press();
        run_one_scan_loop();
        VERIFY_AND_CLEAR(driver);
    }

    // L1 down; the key down and up at the given times; L1 up last, before 200: ⌘ back, then a space and the key,
    // at L1's release.
    void nested_types_both(KeymapKey &key, uint8_t code, uint16_t down, uint16_t up, uint16_t l1_up) {
        TestDriver driver;
        InSequence s;
        press_l1(driver);
        EXPECT_NO_REPORT(driver);
        idle_for(down - 1);
        key.press();
        idle_for(up - down);
        key.release();
        idle_for(l1_up - up);
        VERIFY_AND_CLEAR(driver);

        EXPECT_EMPTY_REPORT(driver);
        EXPECT_REPORT(driver, (KC_SPACE));
        EXPECT_REPORT(driver, (KC_SPACE, code));
        EXPECT_REPORT(driver, (KC_SPACE));
        EXPECT_EMPTY_REPORT(driver);
        l1.release();
        run_one_scan_loop();
        VERIFY_AND_CLEAR(driver);
    }

    // L1 down; the key down at `down`; L1 up at `l1_up`, before 200, the key still down: ⌘ back, then a space
    // and the key.
    void let_go_first_types_both(KeymapKey &key, uint8_t code, uint16_t down, uint16_t l1_up) {
        TestDriver driver;
        InSequence s;
        press_l1(driver);
        EXPECT_NO_REPORT(driver);
        idle_for(down - 1);
        key.press();
        idle_for(l1_up - down);
        VERIFY_AND_CLEAR(driver);

        EXPECT_EMPTY_REPORT(driver);
        EXPECT_REPORT(driver, (KC_SPACE));
        EXPECT_REPORT(driver, (KC_SPACE, code));
        EXPECT_REPORT(driver, (code));
        l1.release();
        run_one_scan_loop();
        VERIFY_AND_CLEAR(driver);

        EXPECT_EMPTY_REPORT(driver);
        idle_for(30);
        key.release();
        run_one_scan_loop();
        VERIFY_AND_CLEAR(driver);
    }

    // L1 held `down`, past the tapping term, ⌘ since its press; then the key: ⌘ and the key at once.
    void cmd_at_once(KeymapKey &key, uint8_t code, uint16_t down) {
        TestDriver driver;
        InSequence s;
        press_l1(driver);
        EXPECT_NO_REPORT(driver);
        idle_for(down - 1);
        VERIFY_AND_CLEAR(driver);

        EXPECT_REPORT(driver, (KC_LEFT_GUI, code));
        key.press();
        run_one_scan_loop();
        VERIFY_AND_CLEAR(driver);

        EXPECT_REPORT(driver, (KC_LEFT_GUI));
        EXPECT_EMPTY_REPORT(driver);
        key.release();
        run_one_scan_loop();
        l1.release();
        run_one_scan_loop();
        VERIFY_AND_CLEAR(driver);
    }
};

// 3. L1 alone

// ⌘ from the press, as a click inside the 150 ms would want it; then ⌘ back before the space.
TEST_F(SpaceCmd, alone_for_150_types_a_space) {
    TestDriver driver;
    InSequence s;
    press_l1(driver);
    EXPECT_NO_REPORT(driver);
    idle_for(149);
    VERIFY_AND_CLEAR(driver);

    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_SPACE));
    EXPECT_EMPTY_REPORT(driver);
    l1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

TEST_F(SpaceCmd, alone_for_300_is_cmd_only) {
    TestDriver driver;
    InSequence s;
    press_l1(driver);
    EXPECT_NO_REPORT(driver);
    idle_for(299);
    VERIFY_AND_CLEAR(driver);

    EXPECT_EMPTY_REPORT(driver);
    l1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(get_mods(), 0);
}

// 4. A space and the key

// " the": t down at 30, L1 up at 80.
TEST_F(SpaceCmd, roll_types_a_space_and_t) {
    let_go_first_types_both(t, KC_T, 30, 80);
}

// t from 50 to 100, L1 let go at 150.
TEST_F(SpaceCmd, t_tapped_inside_l1_let_go_at_150_types_a_space_and_t) {
    nested_types_both(t, KC_T, 50, 100, 150);
}

// t down at 90, L1 let go at 190 with t still down.
TEST_F(SpaceCmd, let_go_before_200_types_a_space_and_t) {
    let_go_first_types_both(t, KC_T, 90, 190);
}

// " just" typed fast: L1 comes up 5 ms after j.
TEST_F(SpaceCmd, j_struck_with_l1_types_a_space_and_j) {
    nested_types_both(j, KC_J, 20, 90, 95);
}

// " just" with a slow thumb: j down at 46, L1 up at 165, j still down.
TEST_F(SpaceCmd, j_with_a_slow_thumb_types_a_space_and_j) {
    let_go_first_types_both(j, KC_J, 46, 165);
}

// A space, then Bspc before L1 is up: the space is typed and deleted.
TEST_F(SpaceCmd, backspace_rolled_after_l1_types_a_space_and_backspace) {
    let_go_first_types_both(bspc, KC_BACKSPACE, 40, 80);
}

// A report with ⌘ and a key, here the space or a key typed after it.
static bool cmd_with_a_key(const report_keyboard_t &report) {
    for (size_t k = 0; k < sizeof(report.keys); k++) {
        if (report.keys[k]) {
            return report.mods & MOD_BIT(KC_LEFT_GUI);
        }
    }
    return false;
}

// A tap, a roll of t, t tapped inside, j struck with it, Bspc rolled, all let go within 200: ⌘ goes out with
// no key, the user's " e" never ⌘E; and none is left down.
TEST_F(SpaceCmd, cmd_never_goes_out_with_a_key_on_a_tap) {
    TestDriver driver;
    EXPECT_ANY_REPORT(driver).Times(AnyNumber());
    EXPECT_CALL(driver, send_keyboard_mock(Truly(cmd_with_a_key))).Times(0);
    l1.press();
    idle_for(80);
    l1.release();
    idle_for(60);
    l1.press();
    idle_for(30);
    t.press();
    idle_for(50);
    l1.release();
    idle_for(30);
    t.release();
    idle_for(60);
    l1.press();
    idle_for(50);
    t.press();
    idle_for(50);
    t.release();
    idle_for(50);
    l1.release();
    idle_for(60);
    l1.press();
    idle_for(20);
    j.press();
    idle_for(70);
    j.release();
    idle_for(5);
    l1.release();
    idle_for(60);
    l1.press();
    idle_for(40);
    bspc.press();
    idle_for(40);
    l1.release();
    idle_for(30);
    bspc.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(get_mods(), 0);
}

// 5. ⌘

TEST_F(SpaceCmd, t_after_l1_held_250_gives_cmd_t) {
    cmd_at_once(t, KC_T, 250);
}

// 2 from 100 to 130, L1 let go at 200, the tapping term: ⌘2, though 2 came up long before.
TEST_F(SpaceCmd, two_tapped_inside_l1_held_to_200_gives_cmd_2) {
    TestDriver driver;
    InSequence s;
    press_l1(driver);
    EXPECT_NO_REPORT(driver);
    idle_for(99);
    two.press();
    idle_for(30);
    two.release();
    idle_for(TAPPING_TERM - 130);
    VERIFY_AND_CLEAR(driver);

    EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_2));
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    l1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

// t down at 150, both held to 260: ⌘T from 200.
TEST_F(SpaceCmd, both_down_at_200_gives_cmd_t) {
    TestDriver driver;
    InSequence s;
    press_l1(driver);
    EXPECT_NO_REPORT(driver);
    idle_for(149);
    t.press();
    idle_for(TAPPING_TERM - 150);
    VERIFY_AND_CLEAR(driver);

    EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_T));
    idle_for(60);
    VERIFY_AND_CLEAR(driver);

    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    t.release();
    run_one_scan_loop();
    l1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

// t down at 70, L1 let go at 230 with t still down: ⌘T from 200, then t alone.
TEST_F(SpaceCmd, l1_let_go_first_after_200_gives_cmd_t) {
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_T));
    EXPECT_REPORT(driver, (KC_T));
    EXPECT_EMPTY_REPORT(driver);
    l1.press();
    idle_for(70);
    t.press();
    idle_for(160);
    l1.release();
    idle_for(30);
    t.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

// A shortcut after a space: tap L1, then hold it and type t.
TEST_F(SpaceCmd, tap_then_hold_gives_a_space_and_cmd_t) {
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_SPACE));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_T));
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    l1.press();
    idle_for(80);
    l1.release();
    idle_for(60);
    l1.press();
    idle_for(220);
    t.press();
    run_one_scan_loop();
    t.release();
    run_one_scan_loop();
    l1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

TEST_F(SpaceCmd, keys_after_the_first_follow_it) {
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_T));
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_J));
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    l1.press();
    idle_for(250);
    t.press();
    run_one_scan_loop();
    t.release();
    idle_for(20);
    j.press();
    run_one_scan_loop();
    j.release();
    run_one_scan_loop();
    l1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

// 6. Bspc

TEST_F(SpaceCmd, backspace_after_l1_held_250_gives_cmd_backspace) {
    cmd_at_once(bspc, KC_BACKSPACE, 250);
}

// L1 held, Bspc tapped three times (the first down at 80, up at 140): ⌘ + Bspc once L1 reaches 200, the other
// two at once, all before L1 comes up.
TEST_F(SpaceCmd, backspace_tapped_three_times_with_l1_held_gives_cmd_backspace_each_time) {
    TestDriver driver;
    InSequence s;
    press_l1(driver);
    EXPECT_NO_REPORT(driver);
    idle_for(79);
    bspc.press();
    idle_for(60);
    bspc.release();
    idle_for(30);
    VERIFY_AND_CLEAR(driver);

    EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_BACKSPACE));
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    idle_for(35);
    VERIFY_AND_CLEAR(driver);

    for (int i = 0; i < 2; i++) {
        EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_BACKSPACE));
        EXPECT_REPORT(driver, (KC_LEFT_GUI));
        idle_for(40);
        bspc.press();
        run_one_scan_loop();
        idle_for(60);
        bspc.release();
        run_one_scan_loop();
        VERIFY_AND_CLEAR(driver);
    }

    EXPECT_EMPTY_REPORT(driver);
    idle_for(50);
    l1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

class R1L1 : public Silakka {
  protected:
    KeymapKey r1   = KeymapKey(0, 0, 0, LT(1, KC_ENT));
    KeymapKey l1   = KeymapKey(0, 1, 0, LGUI_T(KC_SPC));
    KeymapKey d    = KeymapKey(0, 2, 0, KC_D);
    KeymapKey k    = KeymapKey(0, 3, 0, KC_K);
    KeymapKey lock = KeymapKey(0, 4, 0, QK_USER_2);
    KeymapKey h    = KeymapKey(0, 5, 0, KC_H);

    // Layer 1 as Vial's: L1's place transparent (set_layers() leaves it so), [ on D, ↑ on K, ← on H.
    void SetUp() override {
        Silakka::SetUp();
        set_layers({r1, l1, d, k, lock, h, KeymapKey(1, 2, 0, KC_LEFT_BRACKET), KeymapKey(1, 3, 0, KC_UP),
                    KeymapKey(1, 5, 0, KC_LEFT)});
        test_thumbs_at(&l1.position, &r1.position);
    }

    // key down for `ms`, then up.
    void tap(KeymapKey &key, uint16_t ms = 1) {
        key.press();
        idle_for(ms);
        key.release();
        run_one_scan_loop();
    }

    // thumb down, held `ms`: L1's ⌘ the moment it goes down, R1 nothing; then nothing more.
    void thumb_down(TestDriver &driver, KeymapKey &thumb, uint16_t ms) {
        if (&thumb == &l1) {
            EXPECT_REPORT(driver, (KC_LEFT_GUI));
        } else {
            EXPECT_NO_REPORT(driver);
        }
        thumb.press();
        run_one_scan_loop();
        VERIFY_AND_CLEAR(driver);

        EXPECT_NO_REPORT(driver);
        idle_for(ms - 1);
        VERIFY_AND_CLEAR(driver);
    }

    // `first` down, `second` 50 later, D tapped `d_at` after that: ⌘[ once L1 has been down 200, whichever thumb
    // went first; then L1 up and R1 up, no Enter.
    void cmd_bracket(KeymapKey &first, KeymapKey &second, uint16_t d_at) {
        TestDriver driver;
        InSequence s;
        thumb_down(driver, first, 50);
        thumb_down(driver, second, d_at);

        EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_LEFT_BRACKET));
        EXPECT_REPORT(driver, (KC_LEFT_GUI));
        tap(d, 30);
        idle_for(TAPPING_TERM);
        VERIFY_AND_CLEAR(driver);

        EXPECT_EMPTY_REPORT(driver);
        l1.release();
        run_one_scan_loop();
        idle_for(30);
        r1.release();
        run_one_scan_loop();
        VERIFY_AND_CLEAR(driver);
    }
};

// 7. R1 + L1

// A space while R1 is held, as in `x == y`: ⌘ back before the Space, and K is still layer 1's ↑.
TEST_F(R1L1, l1_tapped_under_r1_types_a_space_and_keeps_layer_1) {
    TestDriver driver;
    InSequence s;
    thumb_down(driver, r1, 50);
    thumb_down(driver, l1, 30);

    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_SPACE));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_UP));
    EXPECT_EMPTY_REPORT(driver);
    l1.release();
    run_one_scan_loop();
    idle_for(30);
    tap(k);
    idle_for(30);
    r1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(get_mods(), 0);
}

// " [" typed fast with R1 held: D down 30 after L1, L1 up 20 later: ⌘ back, a Space, then layer 1's [.
TEST_F(R1L1, l1_and_d_rolled_under_r1_give_a_space_and_a_bracket) {
    TestDriver driver;
    InSequence s;
    thumb_down(driver, r1, 50);
    thumb_down(driver, l1, 30);

    EXPECT_NO_REPORT(driver);
    d.press();
    idle_for(20);
    VERIFY_AND_CLEAR(driver);

    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_SPACE));
    EXPECT_REPORT(driver, (KC_SPACE, KC_LEFT_BRACKET));
    EXPECT_REPORT(driver, (KC_LEFT_BRACKET));
    EXPECT_EMPTY_REPORT(driver);
    l1.release();
    run_one_scan_loop();
    idle_for(30);
    d.release();
    run_one_scan_loop();
    idle_for(30);
    r1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(get_mods(), 0);
}

// D down 225 after the second thumb, L1 past its term by then.
TEST_F(R1L1, r1_then_l1_held_then_d_gives_cmd_bracket) {
    cmd_bracket(r1, l1, TAPPING_TERM + 25);
}

TEST_F(R1L1, l1_then_r1_held_then_d_gives_cmd_bracket) {
    cmd_bracket(l1, r1, TAPPING_TERM + 25);
}

// The quick chord: D down 50 after the second thumb and up 30 later, inside L1's term; ⌘[ once L1 reaches 200.
TEST_F(R1L1, r1_l1_and_d_struck_quickly_give_cmd_bracket_at_200) {
    cmd_bracket(r1, l1, 50);
}

TEST_F(R1L1, l1_r1_and_d_struck_quickly_give_cmd_bracket_at_200) {
    cmd_bracket(l1, r1, 50);
}

// R1, then L1 held past 200: ⌘ with layer 1's arrows, ↑ on K and ← on H.
TEST_F(R1L1, l1_held_under_r1_gives_cmd_and_the_arrows) {
    TestDriver driver;
    InSequence s;
    thumb_down(driver, r1, 50);
    thumb_down(driver, l1, TAPPING_TERM + 25);

    EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_UP));
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_LEFT));
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    tap(k, 30);
    idle_for(30);
    tap(h, 30);
    idle_for(30);
    l1.release();
    run_one_scan_loop();
    idle_for(30);
    r1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

// ⌘[ under R1, then R1 let go with L1 still down: ⌘ stays, now on the base's d.
TEST_F(R1L1, r1_let_go_under_l1_leaves_cmd_on_the_base) {
    TestDriver driver;
    InSequence s;
    thumb_down(driver, r1, 50);
    thumb_down(driver, l1, TAPPING_TERM + 25);

    EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_LEFT_BRACKET));
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_D));
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    tap(d, 30);
    idle_for(30);
    r1.release();
    run_one_scan_loop();
    idle_for(30);
    tap(d, 30);
    idle_for(30);
    l1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

// R1 let go 30 after L1, before L1 is decided: L1 is still ⌘ at 200, and D is the base's d with it.
TEST_F(R1L1, r1_let_go_inside_l1s_term_leaves_l1_as_it_was) {
    TestDriver driver;
    InSequence s;
    thumb_down(driver, r1, 50);
    thumb_down(driver, l1, 30);

    EXPECT_NO_REPORT(driver);
    r1.release();
    idle_for(TAPPING_TERM);
    VERIFY_AND_CLEAR(driver);

    EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_D));
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    tap(d, 30);
    idle_for(30);
    l1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

// Layer 1 locked, R1 up: L1 tapped is a Space, as for pausing a video; held past 200, ⌘ with layer 1's ↑; the
// lock stays.
TEST_F(R1L1, l1_under_the_lock_taps_a_space_holds_cmd_and_keeps_it) {
    TestDriver driver;
    InSequence s;
    EXPECT_NO_REPORT(driver);
    tap(lock);
    idle_for(30);
    VERIFY_AND_CLEAR(driver);

    thumb_down(driver, l1, 30);
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_SPACE));
    EXPECT_EMPTY_REPORT(driver);
    l1.release();
    run_one_scan_loop();
    idle_for(30);
    VERIFY_AND_CLEAR(driver);

    thumb_down(driver, l1, TAPPING_TERM + 25);
    EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_UP));
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_UP));
    EXPECT_EMPTY_REPORT(driver);
    tap(k, 30);
    idle_for(30);
    l1.release();
    run_one_scan_loop();
    idle_for(30);
    tap(k);
    VERIFY_AND_CLEAR(driver);
}

// L1 held past 200 first, then R1 and D: L1 keeps layer 0's ⌘, with D's [.
TEST_F(R1L1, l1_held_before_r1_stays_cmd) {
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_REPORT(driver, (KC_LEFT_GUI, KC_LEFT_BRACKET));
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    l1.press();
    idle_for(TAPPING_TERM + 25);
    r1.press();
    idle_for(30);
    tap(d);
    idle_for(30);
    r1.release();
    run_one_scan_loop();
    l1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

TEST_F(R1L1, r1_and_l1_alone_type_enter_and_a_space) {
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_ENTER));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_SPACE));
    EXPECT_EMPTY_REPORT(driver);
    tap(r1, 100);
    idle_for(30);
    tap(l1, 100);
    VERIFY_AND_CLEAR(driver);
}

// " [" typed fast: L1 down, R1 at 30 and D at 60 while QMK still waits on L1, L1 up at 100. L1's ⌘ went out at
// its press; its tap takes it back, and R1 + D is a plain [.
TEST_F(R1L1, r1_and_d_inside_a_tap_of_l1_give_a_space_and_a_bracket) {
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_SPACE));
    EXPECT_REPORT(driver, (KC_SPACE, KC_LEFT_BRACKET));
    EXPECT_REPORT(driver, (KC_LEFT_BRACKET));
    EXPECT_EMPTY_REPORT(driver);
    l1.press();
    idle_for(30);
    r1.press();
    idle_for(30);
    d.press();
    idle_for(40);
    l1.release();
    idle_for(30);
    d.release();
    idle_for(30);
    r1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
    EXPECT_EQ(get_mods(), 0);
}

class CapsSpace : public Silakka {
  protected:
    KeymapKey caps = KeymapKey(0, 0, 0, KC_CAPS);
    KeymapKey l1   = KeymapKey(0, 1, 0, LGUI_T(KC_SPC));
    KeymapKey r1   = KeymapKey(0, 2, 0, LT(1, KC_ENT));  // in the keymap only where a test holds it

    void SetUp() override {
        Silakka::SetUp();
        set_layers({caps, l1});
        test_thumbs_at(&l1.position, &r1.position);
    }

    // key down for `ms`, then up.
    void tap(KeymapKey &key, uint16_t ms = 1) {
        key.press();
        idle_for(ms);
        key.release();
        run_one_scan_loop();
    }
};

// 8. caps + L1

TEST_F(CapsSpace, caps_alone_goes_out_at_once) {
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_CAPS));
    caps.press();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
    EXPECT_EMPTY_REPORT(driver);
    idle_for(30);
    caps.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

TEST_F(CapsSpace, l1_tapped_three_times_under_caps_types_three_spaces) {
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_CAPS));
    for (int i = 0; i < 3; i++) {
        EXPECT_REPORT(driver, (KC_CAPS, KC_SPACE));
        EXPECT_REPORT(driver, (KC_CAPS));
    }
    EXPECT_EMPTY_REPORT(driver);
    caps.press();
    run_one_scan_loop();
    for (int i = 0; i < 3; i++) {
        idle_for(40);
        tap(l1, 30);
    }
    idle_for(30);
    caps.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

// The space goes down with L1, so caps let go first still leaves ctrl + Space behind it.
TEST_F(CapsSpace, caps_let_go_first_keeps_the_space_until_l1_is_up) {
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_CAPS));
    EXPECT_REPORT(driver, (KC_CAPS, KC_SPACE));
    EXPECT_REPORT(driver, (KC_SPACE));
    EXPECT_EMPTY_REPORT(driver);
    caps.press();
    run_one_scan_loop();
    idle_for(50);
    l1.press();
    run_one_scan_loop();
    idle_for(20);
    caps.release();
    run_one_scan_loop();
    idle_for(20);
    l1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

TEST_F(CapsSpace, l1_after_caps_is_let_go_is_l1_again) {
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_CAPS));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_SPACE));
    EXPECT_EMPTY_REPORT(driver);
    tap(caps, 30);
    idle_for(30);
    tap(l1, 30);
    VERIFY_AND_CLEAR(driver);
}

// Under R1, caps is ctrl by the time it comes up; L1 after it must be L1 again, ⌘ when held alone.
TEST_F(CapsSpace, caps_let_go_under_r1_leaves_l1_as_l1) {
    set_layers({caps, l1, r1, KeymapKey(1, 0, 0, KC_LEFT_CTRL)});
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_LEFT_CTRL));
    EXPECT_EMPTY_REPORT(driver);
    EXPECT_REPORT(driver, (KC_LEFT_GUI));
    EXPECT_EMPTY_REPORT(driver);
    r1.press();
    idle_for(30);
    tap(caps, 30);
    idle_for(30);
    r1.release();
    run_one_scan_loop();
    idle_for(30);
    tap(l1, TAPPING_TERM + 25);
    VERIFY_AND_CLEAR(driver);
}

class ThumbPlaces : public Silakka {
  protected:
    KeymapKey l1      = KeymapKey(0, 0, 0, LSFT_T(KC_SPC));  // L1's place, with its keycode until 12-07
    KeymapKey cmd     = KeymapKey(0, 1, 0, LGUI_T(KC_SPC));  // L1's keycode, at another place
    KeymapKey r1      = KeymapKey(0, 2, 0, LT(1, KC_TAB));   // R1's place, with another tap
    KeymapKey enter   = KeymapKey(0, 3, 0, LT(1, KC_ENT));   // R1's keycode, at another place
    KeymapKey caps    = KeymapKey(0, 4, 0, KC_CAPS);
    KeymapKey d       = KeymapKey(0, 5, 0, KC_D);
    KeymapKey d_layer = KeymapKey(1, 5, 0, KC_LEFT_BRACKET);

    void SetUp() override {
        Silakka::SetUp();
        set_layers({l1, cmd, r1, enter, caps, d, d_layer});
        test_thumbs_at(&l1.position, &r1.position);
    }
};

// 9. By place

TEST_F(ThumbPlaces, shift_space_at_l1s_place_is_a_space_at_once_under_caps) {
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_CAPS));
    EXPECT_REPORT(driver, (KC_CAPS, KC_SPACE));
    caps.press();
    run_one_scan_loop();
    l1.press();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);

    EXPECT_REPORT(driver, (KC_CAPS));
    EXPECT_EMPTY_REPORT(driver);
    idle_for(30);
    l1.release();
    run_one_scan_loop();
    caps.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

TEST_F(ThumbPlaces, cmd_space_elsewhere_waits_for_its_release_under_caps) {
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_CAPS));
    caps.press();
    run_one_scan_loop();
    cmd.press();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);

    EXPECT_REPORT(driver, (KC_CAPS, KC_SPACE));
    EXPECT_REPORT(driver, (KC_CAPS));
    EXPECT_EMPTY_REPORT(driver);
    idle_for(30);
    cmd.release();
    run_one_scan_loop();
    caps.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

// Only a ⌘ mod-tap at L1's place sends its mod at the press: Space/Shift there and Space/⌘ elsewhere wait.
TEST_F(ThumbPlaces, no_mod_goes_out_at_the_press_but_l1s_cmd) {
    TestDriver driver;
    InSequence s;
    EXPECT_NO_REPORT(driver);
    l1.press();
    idle_for(100);
    VERIFY_AND_CLEAR(driver);

    EXPECT_REPORT(driver, (KC_SPACE));
    EXPECT_EMPTY_REPORT(driver);
    l1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);

    EXPECT_NO_REPORT(driver);
    idle_for(30);
    cmd.press();
    idle_for(100);
    VERIFY_AND_CLEAR(driver);

    EXPECT_REPORT(driver, (KC_SPACE));
    EXPECT_EMPTY_REPORT(driver);
    cmd.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

TEST_F(ThumbPlaces, another_layer_tap_at_r1s_place_is_layer_1_with_any_key_at_once) {
    TestDriver driver;
    InSequence s;
    EXPECT_NO_REPORT(driver);
    r1.press();
    idle_for(30);
    VERIFY_AND_CLEAR(driver);

    EXPECT_REPORT(driver, (KC_LEFT_BRACKET));
    d.press();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);

    EXPECT_EMPTY_REPORT(driver);
    idle_for(30);
    d.release();
    run_one_scan_loop();
    idle_for(30);
    r1.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}

// D from 30 to 60 inside it, let go at 100: Enter and d, the stray Enter R1's place never sends.
TEST_F(ThumbPlaces, enter_layer_tap_elsewhere_is_qmks_own) {
    TestDriver driver;
    InSequence s;
    EXPECT_REPORT(driver, (KC_ENTER));
    EXPECT_REPORT(driver, (KC_ENTER, KC_D));
    EXPECT_REPORT(driver, (KC_ENTER));
    EXPECT_EMPTY_REPORT(driver);
    enter.press();
    idle_for(30);
    d.press();
    idle_for(30);
    d.release();
    idle_for(40);
    enter.release();
    run_one_scan_loop();
    VERIFY_AND_CLEAR(driver);
}
