#!/usr/bin/env zsh

# Watch one app's windows as yabai sees them, to find what a rule should match.
# Usage: watch_windows.sh <app>   (e.g. `watch_windows.sh Dia`, quit with Ctrl-C)
#   1. Print the app's current windows.
#   2. Add signals that print each window event: created, title_changed, focused, destroyed.
#   3. On exit, remove the signals.
# NOTE: Rules match a window once, when it is created, so the `created` line shows the title
# \     a rule sees and whether the rules left it managed or floating.

events=(created title_changed focused destroyed)

# Print one window as a line; `$1` is the event, `$2` the window id.
function print_window() {
  local event="$1" id="$2"
  if [[ "$event" == 'destroyed' ]]; then  # the window is gone, only its id is left
    printf '%s  %-13s %6s\n' "$(date +%T)" "$event" "$id"
    return
  fi
  yabai -m query --windows --window "$id" 2> /dev/null | jq -r '[
      .id,
      (if ."is-native-fullscreen" then "fullscreen" elif ."is-floating" then "float" else "managed" end),
      (if ."can-resize" then "resize" else "fixed" end),
      .layer,
      "\(.role)/\(.subrole)",
      "\(.frame.w | floor)x\(.frame.h | floor)",
      (.title | @json)
    ] | @tsv' | while IFS=$'\t' read -r wid state resize layer role size title; do
      printf '%s  %-13s %6s  %-10s %-6s  %-6s  %-28s %9s  %s\n' \
        "$(date +%T)" "$event" "$wid" "$state" "$resize" "$layer" "$role" "$size" "$title"
    done
}

# A signal calls the script back with `--print <event>`, and yabai passes the window id.
if [[ "$1" == '--print' ]]; then
  print_window "$2" "$YABAI_WINDOW_ID"
  exit
fi

app="$1"
if [[ -z "$app" ]]; then
  echo 'Usage: watch_windows.sh <app>' >&2
  exit 1
fi

function cleanup() {
  kill "$tail_pid" 2> /dev/null
  for event in $events; do yabai -m signal --remove "watch_windows_$event" 2> /dev/null; done
  rm -f "$log"
}

log="$(mktemp -t watch_windows)"
trap cleanup EXIT
trap 'exit 130' INT TERM HUP  # leave through the EXIT trap

printf '%-8s  %-13s %6s  %-10s %-6s  %-6s  %-28s %9s  %s\n' \
  time event id state resize layer role/subrole size title
yabai -m query --windows | jq -r --arg app "$app" '.[] | select(.app == $app) | .id' | while read -r id; do
  print_window existing "$id"
done

for event in $events; do
  yabai -m signal --add label="watch_windows_$event" event="window_$event" app="^${app}\$" \
    action="'${0:A}' --print $event >> '$log'"
done
tail -f "$log" &  # in the background, so `wait` lets the traps run at once
tail_pid=$!
wait "$tail_pid"
