/* SPDX-License-Identifier: GPL-2.0-or-later */

#pragma once

// Phoenix: the name macOS, Vial and Karabiner show (keyboard.json's "silakka54" comes first in the build)
#undef PRODUCT
#define PRODUCT "Phoenix’s Silakka54"

#define DYNAMIC_KEYMAP_LAYER_COUNT 8
#define VIAL_KEYBOARD_UID {0x97, 0xD0, 0xA5, 0x97, 0x57, 0x48, 0xD0, 0x4F}
#define VIAL_UNLOCK_COMBO_ROWS { 0, 0 }
#define VIAL_UNLOCK_COMBO_COLS { 0, 1 }

// Phoenix: the LED's ceiling, of 255. keymap.c gives each color its own value, so they look about equally bright;
// deep blue needs the most
#define RGBLIGHT_LIMIT_VAL 106

// RP2040 Zero internal WS2812 LED Configuration
#define RGBLIGHT_LED_COUNT 1
#define WS2812_DI_PIN GP16
#define RGBLIGHT_LAYERS
#define RGBLIGHT_SPLIT