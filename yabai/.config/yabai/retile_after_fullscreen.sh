#!/usr/bin/env zsh

# Put a window back into the layout after it leaves native fullscreen (signal: window_resized).
#   1. Entering fullscreen: leave a marker for the window.
#   2. Leaving fullscreen (marker found): wait until its space is a normal one;
#   if yabai left the window out of the layout, float and un-float it, which is the only way yabai has to put a window back in.
# NOTE: On macOS 27, yabai re-tiles a window before the fullscreen space is gone, so the window is left unmanaged.

id="$YABAI_WINDOW_ID"
marker="${TMPDIR:-/tmp}/yabai_fullscreen_$id"

if [[ "$(yabai -m query --windows --window "$id" | jq '."is-native-fullscreen"')" == 'true' ]]; then
  touch "$marker"
  exit
fi
[[ -f "$marker" ]] || exit
rm -f "$marker"

for _ in {1..20}; do  # the fullscreen space animates away, up to 2s
  [[ "$(yabai -m query --spaces --window "$id" | jq '.[0]."is-native-fullscreen"')" == 'false' ]] && break
  sleep 0.1
done
# NOTE: A tiled window is a child in the layout's tree; a floating one stays as the user left it.
[[ -n "$(yabai -m query --windows --window "$id" | jq 'select(."is-floating" == false and ."split-child" == "none")')" ]] || exit
yabai -m window "$id" --toggle float && yabai -m window "$id" --toggle float
