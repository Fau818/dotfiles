// What the fixtures share: test_keymap.c's hooks, led_mode.h's and layers.h's numbers, and Silakka, a fixture
// whose tests start with the modes' guesses, the fn key, L1's ⌘ and Layer Lock fresh, and whose set_layers() leaves
// every layer above the base transparent wherever the fixture gives a key nothing there, as Vial's empty keys are,
// so a marker layer coming on changes no key.
#pragma once

#include "test_fixture.hpp"

extern "C" {
void test_thumbs_at(const keypos_t *l1, const keypos_t *r1);
void test_led_reset(void);
int  test_led_mode(void);
int  test_light(void);
bool test_fn_may_tap(void);
}

// led_mode.h's modes and marker layers, and layers.h's fn layer and lights, in their order there.
enum { PLAIN, LOOK, MOVE, HYPER, HHYPER, FN };
enum { FN_LAYER = 2, LOOK_LAYER, MOVE_LAYER, HYPER_LAYER, HHYPER_LAYER };
enum { LIGHT_OFF, LIGHT_TYPE, LIGHT_FN, LIGHT_LOOK, LIGHT_MOVE, LIGHT_APP, LIGHT_HHYPER, LIGHT_CAPS, LIGHT_NONE };

class Silakka : public TestFixture {
  protected:
    void SetUp() override {
        TestFixture::SetUp();
        test_led_reset();
    }

    // set_keymap(keys), then KC_TRNS on Vial's layers 1 to 7 wherever a base key has nothing.
    void set_layers(std::initializer_list<KeymapKey> keys) {
        set_keymap(keys);
        std::vector<keypos_t> base;
        for (const KeymapKey &key : keymap) {
            if (key.layer == 0) {
                base.push_back(key.position);
            }
        }
        for (layer_t layer = 1; layer < 8; layer++) {
            for (keypos_t at : base) {
                if (!find_key(layer, at)) {
                    add_key(KeymapKey(layer, at.col, at.row, KC_TRNS));
                }
            }
        }
    }
};
