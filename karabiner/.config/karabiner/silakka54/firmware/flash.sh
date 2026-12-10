#!/bin/sh
# Flash both Silakka54 halves with build.sh's .uf2, then write ../macos.json to each half, saying on screen
# (a Hammerspoon alert and a sound, in English) when to switch the cable, so none comes out mid-copy or
# mid-write. The first alert goes after 5 s; each step's stays until the next replaces it.
#   1. For each half: wait for the drive RPI-RP2 (reset double-tapped), copy the .uf2 on, wait for the
#      half to restart.
#   2. Write macos.json to the half plugged in now (vial.py apply, which reads all it wrote back and fails on a
#      difference); a cable pulled mid-write is retried once it's back.
#   3. Wait for the other half and do the same. Run outside Claude Code's sandbox; each wait gives up
#      after 20 minutes. With --write-only it skips flashing and only writes the layout back.
HERE=$(cd "$(dirname "$0")" && pwd)
trap 'hs -c "hs.alert.closeAll()" >/dev/null 2>&1; exit 1' INT TERM  # a stopped run leaves no alert up
UF2=${UF2:-$HOME/.local/share/vial-qmk/silakka54_phoenix.uf2}
VOL=/Volumes/RPI-RP2
export UV_CACHE_DIR=${UV_CACHE_DIR:-$HOME/.cache/uv}
stamp() { date '+%H:%M:%S'; }
say() {  # say <message> [seconds]: print it, show it on screen (by default for 20 minutes, a wait's longest,
          # so the next alert replaces it) and play a sound
    echo "$(stamp) $1"
    hs -c "hs.alert.closeAll(); hs.alert.show([[$1]], ${2:-1200})" >/dev/null 2>&1
    afplay /System/Library/Sounds/Glass.aiff >/dev/null 2>&1 &
}
wait_for() {  # wait_for <shell test>
    n=0
    until sh -c "$1"; do
        n=$((n + 1))
        [ $n -gt 1200 ] && { say "Waited 20 minutes: flashing stopped" 30; exit 1; }
        sleep 1
    done
}
present="ioreg -p IOUSB -w0 | grep -q Silakka54"
vial() { (cd "$HERE/.." && uv run --quiet --script vial.py "$@"); }

if [ "$1" != --write-only ]; then
say "Ready: double-tap reset on the half that's plugged in" 5
for half in 1 2; do
    echo "$(stamp) waiting for half $half as RPI-RP2"
    wait_for "[ -d $VOL ]"
    sleep 1
    # the half restarts as soon as the file is in, so cp may complain about the vanished drive
    cp "$UF2" "$VOL/" 2>/dev/null || true
    wait_for "[ ! -d $VOL ]"
    if [ $half = 1 ]; then
        say "First half flashed: unplug it, plug in the other half and double-tap its reset"
    else
        say "Second half flashed. Keep the cable in: writing the layout…"
    fi
done
fi

for half in this other; do
    wait_for "$present"
    sleep 2
    until vial apply macos.json >/dev/null 2>&1; do
        sh -c "$present" || say "The write was cut off: plug this half back in"
        wait_for "$present"
        sleep 2
    done
    if [ $half = this ]; then
        say "This half is written: unplug it and plug in the other half"
        wait_for "! sh -c '$present'"
    else
        say "Both halves written: all done" 10
    fi
done
