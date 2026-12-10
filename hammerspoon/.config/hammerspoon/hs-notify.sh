#!/bin/bash
# Show the user a card that stays until clicked, for any app or script that needs their attention: at the primary
# screen's top right, above other windows and on every space, without a sound; newer cards stack below. Call
# it by its stowed path, the same on every Mac with the hammerspoon package, so nothing needs a link.
#   ~/.config/hammerspoon/hs-notify.sh [--from NAME] [--timeout SECONDS] TITLE [SUMMARY]
#   ~/.config/hammerspoon/hs-notify.sh --dismiss | --clear
#   ~/.config/hammerspoon/hs-notify.sh --from trainer 'Training finished' 'Loss 2.31 at step 40k; see the log.'
#   TITLE              what happened or what you need, in a few words; cut at 60 columns
#   SUMMARY            a line or two more, when there is something to tell; cut at 160 columns
#   --from NAME        who is calling, shown in its own color; by default the Claude Code job's name, else the git
#                      repo's folder, else the current folder
#   --timeout SECONDS  close the card on its own after this long
#   --dismiss          close the newest card; --clear closes them all; both print nothing, for a hotkey
# The same NAME, TITLE and SUMMARY again within a minute show no second card, so a retry is always safe.
# Exits 0 once Hammerspoon has the card or the command, with no cards to close too; 1 when Hammerspoon can't be
# reached (a sandboxed caller, such as a Claude Code agent, runs it with the sandbox off); 2 on bad usage.
#   1. Read the options; to show a card without --from, find the NAME.
#   2. Base64 each text, so no quote, bracket or newline in it can break the Lua.
#   3. Send the Lua to Hammerspoon with `hs -c`; it acts a moment later, so the call returns at once.
#   4. When `hs` gives no answer, ask once more whether the card arrived before reporting a failure.
set -euo pipefail
HS=/opt/homebrew/bin/hs  # a full path, as Karabiner's shell_command runs with a bare PATH
HS_TIMEOUT=5             # seconds; `hs -c` loses its reply while Hammerspoon is busy


# ═════════════════════════ Helpers ══════════════════════════

# Print the header of this file, which is the usage.
function usage() { awk 'NR > 1 && !/^#/ { exit } NR > 1 { sub(/^# ?/, ""); print }' "$0"; }

# Print an error and exit, with 1 unless told otherwise.
function die() { echo "hs-notify: $1" >&2; exit "${2:-1}"; }

# The caller's name without --from: the Claude Code job's, else the git repo's folder, else the current folder.
function default_name() {
  local name
  if [[ -n "${CLAUDE_JOB_DIR:-}" ]] \
    && name="$(plutil -extract name raw -o - "$CLAUDE_JOB_DIR/state.json" 2> /dev/null)" && [[ -n "$name" ]]; then
    echo "$name"
  elif name="$(git rev-parse --show-toplevel 2> /dev/null)"; then
    basename "$name"
  else
    basename "$PWD"
  fi
}

# Base64 a text on one line, which a Lua string can hold as is.
function b64() { printf '%s' "$1" | base64 | tr -d '\n'; }


# ════════════════════════ The cards ═════════════════════════

# Comes first in every call. The global hsNotifyCards holds the cards on screen, oldest first.
IFS= read -r -d '' COMMON_LUA << 'LUA' || true  # NOTE: not in $(...), where bash 3.2 trips on the comments' quotes
hsNotifyCards = hsNotifyCards or {}
hsNotifyCards.timers = hsNotifyCards.timers or {}  -- the timers of after(), until they fire
hsNotifyCards.recent = hsNotifyCards.recent or {}  -- when each card id last came, for a minute
local W, pad, gap, margin = 360, 14, 10, 12  -- card width, shadow room, gap between cards, room to the edges
local screen = hs.screen.primaryScreen():frame()
local x, top = screen.x + screen.w - margin - W - pad, screen.y + 32 + margin - pad  -- 32: sketchybar's height

-- Run fn in s seconds. NOTE: Hammerspoon stops a timer once nothing refers to it, so hsNotifyCards holds it till then.
local function after(s, fn)
  local t
  t = hs.timer.doAfter(s, function() hsNotifyCards.timers[t] = nil; fn() end)
  hsNotifyCards.timers[t] = true
end

-- Slide the cards up into the room a closed one left.
local function restack()
  if hsNotifyCards.slide then hsNotifyCards.slide:stop() end  -- one slide at a time; the field also keeps it alive
  local moves, y, step = {}, top, 0
  for _, card in ipairs(hsNotifyCards) do
    local f = card:frame()
    moves[#moves + 1] = {card = card, from = f.y, to = y}
    y = y + f.h - 2 * pad + gap
  end
  hsNotifyCards.slide = hs.timer.doUntil(function() return step == 8 end, function()
    step = step + 1
    local t = 1 - (1 - step / 8) ^ 3  -- ease out
    for _, m in ipairs(moves) do m.card:topLeft({x = m.card:frame().x, y = m.from + (m.to - m.from) * t}) end
  end, 0.02)
end

-- Close a card and restack the rest; a card closed already is left alone.
local function dismiss(c)
  for i, card in ipairs(hsNotifyCards) do
    if card == c then table.remove(hsNotifyCards, i); c:delete(0.2); return restack() end
  end
end
LUA

# Draws a card, after a line that sets who, title, summary (strings), timeout (seconds or nil) and id (a string).
IFS= read -r -d '' CARD_LUA << 'LUA' || true
-- The same card again within a minute is dropped, even when the first was closed meanwhile: it's a retry.
local now = hs.timer.secondsSinceEpoch()
for key, at in pairs(hsNotifyCards.recent) do if now - at > 60 then hsNotifyCards.recent[key] = nil end end
if hsNotifyCards.recent[id] then return end
hsNotifyCards.recent[id] = now

after(0, function()
  local tx, tw = 26, W - 48  -- the text's left edge in the card, and the width it wraps at
  local frameW = tw + 4      -- a text frame's width, with room to spare so a line can't wrap again
  local c = hs.canvas.new({x = x, y = top, w = W + 2 * pad, h = 100})

  -- Clip s to n columns on one line, ending in an ellipsis; a CJK or other wide character takes two columns.
  local function clip(s, n)
    s = s:gsub('[%c%s]+', ' '):match('^ *(.-) *$')
    if not utf8.len(s) then s = s:gsub('[\128-\255]', '?') end
    local width, cut = 0, nil
    for pos, code in utf8.codes(s) do
      width = width + (code >= 0x2E80 and 2 or 1)
      if width > n - 1 and not cut then cut = pos end
      if width > n then return s:sub(1, cut - 1):match('^(.-) *$') .. '…' end
    end
    return s
  end

  -- Style s for the card; a line too long for its frame ends in an ellipsis instead of wrapping.
  local function text(s, size, color, font)
    return hs.styledtext.new(s, {font = {name = font or 'Helvetica Neue', size = size}, color = color,
      paragraphStyle = {lineSpacing = 2, lineBreak = 'truncateTail'}})
  end

  -- Break s into lines of the text's width, measured as style(line) draws them, and return the result styled.
  -- NOTE: hs.canvas can't measure wrapped text, so the lines are found here and joined with newlines.
  local function wrap(s, style)
    local noStart = '，。、；：？！）」』】》,.;:?!)'  -- marks that never start a line
    local function fits(t) return c:minimumTextSize(style((t:gsub(' +$', '')))).w <= tw end
    local units, kind = {''}, 'start'  -- the pieces a line may break between: after a space, around a wide character
    for ch in s:gmatch(utf8.charpattern) do
      local wide = utf8.codepoint(ch) >= 0x2E80
      if ch ~= ' ' and (wide or kind == 'wide' or kind == 'space') and not noStart:find(ch, 1, true) then
        units[#units + 1] = ''
      end
      units[#units] = units[#units] .. ch
      kind = ch == ' ' and 'space' or wide and 'wide' or 'narrow'
    end
    local lines, line, i = {}, '', 1
    while i <= #units do
      local u = units[i]
      if fits(line .. u) then
        line, i = line .. u, i + 1
      elseif line ~= '' then
        lines[#lines + 1], line = line:gsub(' +$', ''), ''
      else  -- a word longer than a line: break it where the line is full
        local keep = utf8.offset(u, 2)
        for pos in utf8.codes(u) do
          if pos > 1 and not fits(u:sub(1, pos - 1)) then break end
          if pos > 1 then keep = pos end
        end
        lines[#lines + 1], units[i] = u:sub(1, keep - 1), u:sub(keep)
      end
    end
    if line ~= '' or #lines == 0 then lines[#lines + 1] = line:gsub(' +$', '') end
    return style(table.concat(lines, '\n'))
  end

  who, title, summary = clip(who, 32), clip(title, 60), clip(summary, 160)
  local palette = {'#fb7185', '#fb923c', '#facc15', '#a3e635', '#34d399', '#22d3ee', '#60a5fa', '#a78bfa', '#e879f9'}
  local hash = 2166136261  -- FNV-1a, so a name always gets the same color
  for i = 1, #who do hash = ((hash ~ who:byte(i)) * 16777619) & 0xFFFFFFFF end
  local accent = {hex = palette[hash % #palette + 1]}

  local function cross(alpha) return text('×', 16, {white = 1, alpha = alpha}) end
  local header = text(who, 13, accent, 'HelveticaNeue-Medium')
    .. text('  ·  ' .. os.date('%H:%M'), 13, {white = 1, alpha = 0.4})
  local heading = wrap(title, function(s) return text(s, 14.5, {white = 0.96}, 'HelveticaNeue-Medium') end)
  local body = summary ~= '' and wrap(summary, function(s) return text(s, 13.5, {white = 1, alpha = 0.68}) end) or nil
  local headerH, headingH = c:minimumTextSize(header).h, c:minimumTextSize(heading).h
  local bodyH = body and c:minimumTextSize(body).h or 0
  local headingY = 12 + headerH + 4  -- the heading's top in the card, below the header line
  local H = headingY + headingH + (body and 4 + bodyH or 0) + 14
  local y = top
  for _, card in ipairs(hsNotifyCards) do y = y + card:frame().h - 2 * pad + gap end
  c:frame({x = x, y = y, w = W + 2 * pad, h = H + 2 * pad})

  c:appendElements(
    {type = 'rectangle', action = 'strokeAndFill', frame = {x = pad, y = pad, w = W, h = H},
     roundedRectRadii = {xRadius = 14, yRadius = 14}, fillColor = {red = 0.10, green = 0.11, blue = 0.14, alpha = 0.95},
     strokeColor = {white = 1, alpha = 0.08}, strokeWidth = 1, withShadow = true,
     shadow = {blurRadius = 14, color = {white = 0, alpha = 0.45}, offset = {h = -4, w = 0}},
     trackMouseUp = true, trackMouseEnterExit = true},
    {type = 'rectangle', action = 'fill', frame = {x = pad + 12, y = pad + 14, w = 3, h = H - 28},
     roundedRectRadii = {xRadius = 1.5, yRadius = 1.5}, fillColor = accent},
    {type = 'text', text = header, frame = {x = pad + tx, y = pad + 12, w = tw - 14, h = headerH + 2}},
    {type = 'text', text = cross(0.4), frame = {x = pad + W - 28, y = pad + 8, w = 18, h = 22}},
    {type = 'text', text = heading, frame = {x = pad + tx, y = pad + headingY, w = frameW, h = headingH + 2}})
  if body then
    local bodyY = headingY + headingH + 4
    c:appendElements({type = 'text', text = body, frame = {x = pad + tx, y = pad + bodyY, w = frameW, h = bodyH + 2}})
  end
  c:level(hs.canvas.windowLevels.floating)
  c:behavior({'canJoinAllSpaces', 'stationary', 'fullScreenAuxiliary'})
  c:clickActivating(false)  -- a click closes the card without bringing Hammerspoon forward

  c:mouseCallback(function(_, event)  -- a click closes the card; hovering lights up its edge and ×
    if event == 'mouseUp' then return dismiss(c) end
    local hover = event == 'mouseEnter'
    c[1].strokeColor = {white = 1, alpha = hover and 0.16 or 0.08}
    c[4].text = cross(hover and 0.85 or 0.4)
  end)
  if timeout then after(timeout, function() dismiss(c) end) end
  table.insert(hsNotifyCards, c)

  -- Fade in by hand, from an unseen card: hs.canvas:show's own fade-in skips the fade here and pops the card up.
  local function fadeIn(step)
    for _, card in ipairs(hsNotifyCards) do
      if card == c then
        c:alpha(step / 10)
        if step < 10 then after(0.02, function() fadeIn(step + 1) end) end
        return
      end
    end
  end
  c:alpha(0)
  c:show()
  fadeIn(1)
end)
LUA


# ═══════════════════════════ Main ═══════════════════════════

action='show' from='' timeout='' id='' texts=()
while (( $# > 0 )); do
  case "$1" in
    -h | --help) usage; exit 0 ;;
    --dismiss | --clear) action="${1#--}" ;;
    --from) (( $# > 1 )) || die '--from needs a name' 2; from="$2"; shift ;;
    --from=*) from="${1#*=}" ;;
    --timeout) (( $# > 1 )) || die '--timeout needs a number of seconds' 2; timeout="$2"; shift ;;
    --timeout=*) timeout="${1#*=}" ;;
    --) shift; texts+=("$@"); break ;;
    --*) die "unknown option $1; see hs-notify --help" 2 ;;
    *) texts+=("$1") ;;
  esac
  shift
done

case "$action" in
  dismiss)
    (( ${#texts[@]} == 0 )) || die '--dismiss takes no TITLE' 2
    lua='after(0, function() if #hsNotifyCards > 0 then dismiss(hsNotifyCards[#hsNotifyCards]) end end)' ;;
  clear)
    (( ${#texts[@]} == 0 )) || die '--clear takes no TITLE' 2
    lua='after(0, function() for i = #hsNotifyCards, 1, -1 do dismiss(hsNotifyCards[i]) end end)' ;;
  show)
    (( ${#texts[@]} > 0 )) && [[ "${texts[0]}" == *[^[:space:]]* ]] \
      || die 'a TITLE is needed; see hs-notify --help' 2
    (( ${#texts[@]} <= 2 )) || die 'too many arguments: quote the TITLE and the SUMMARY' 2
    [[ -z "$timeout" ]] || [[ "$timeout" =~ ^[0-9]*[.]?[0-9]+$ && ! "$timeout" =~ ^[0.]+$ ]] \
      || die '--timeout needs a positive number of seconds' 2
    who="${from:-$(default_name)}"
    id="$(printf '%s\0' "$who" "${texts[0]}" "${texts[1]:-}" | cksum)"  # the card's id: a checksum of its texts
    id="${id%% *}"
    lua="local who, title, summary, timeout, id = hs.base64.decode('$(b64 "$who")'),"
    lua+=" hs.base64.decode('$(b64 "${texts[0]}")'), hs.base64.decode('$(b64 "${texts[1]:-}")'), ${timeout:-nil},"
    lua+=" '$id'"$'\n'"$CARD_LUA" ;;
esac

[[ -x "$HS" ]] || HS="$(command -v hs)" || die "can't find Hammerspoon's hs command"
error="$(/usr/bin/timeout "$HS_TIMEOUT" "$HS" -c "$COMMON_LUA"$'\n'"$lua" 2>&1 > /dev/null)" && exit 0
status=$?
if (( status == 124 )) && [[ -n "$id" ]]; then  # the reply was lost, but the card may have come all the same
  check="return hsNotifyCards and hsNotifyCards.recent and hsNotifyCards.recent['$id'] and 'seen' or 'unseen'"
  seen="$(/usr/bin/timeout "$HS_TIMEOUT" "$HS" -c "$check" 2> /dev/null)" || true
  if [[ "${seen##*$'\n'}" == 'seen' ]]; then exit 0; fi
fi
case "$status" in
  69) die "can't reach Hammerspoon: is it running? From a sandbox, such as Claude Code's, run this outside it." ;;
  124) die "Hammerspoon didn't answer within $HS_TIMEOUT s${id:+; the card may still come, and a retry is safe}" ;;
  *) die "hs failed: $error" ;;
esac
