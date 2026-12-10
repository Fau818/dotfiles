-- ╔══════════════════════════════════════════════════════════╗
-- ║                    Window Management                     ║
-- ╚══════════════════════════════════════════════════════════╝

-- ══════════════════════ Configuration ═══════════════════════

local gap = 8
local top = 32  -- the bar's room, as yabai's `external_bar`
hs.window.animationDuration = -1  -- Disable animation


-- ═════════════════════════ Layouts ══════════════════════════

---The bar's room on a screen: sketchybar is only on the main screen
---@param screen hs.screen
local function _top(screen) return screen:id() == hs.screen.primaryScreen():id() and top or 0 end


---The layouts on a screen, worked out on each use since windows move between screens
---@param screen hs.screen
---@return table layouts `left`, `right` and `maximum`, each {x, y, w, h}
local function _layouts(screen)
  local screen_frame = screen:frame()
  local y = screen_frame.y + gap + _top(screen)
  local h = screen_frame.h - (gap * 2) - _top(screen)
  local half_w = (screen_frame.w / 2) - (gap * 1.5)
  return {
    left    = { x = screen_frame.x + gap, y = y, w = half_w, h = h },
    right   = { x = screen_frame.x + (screen_frame.w / 2) + (gap / 2), y = y, w = half_w, h = h },
    maximum = { x = screen_frame.x + gap, y = y, w = screen_frame.w - (gap * 2), h = h },
  }
end


-- ════════════════════════ Functions ═════════════════════════

---Move and resize the focused window
---@param frame_of fun(window: hs.window): table where the window goes, {x, y, w, h}
local function _move_and_resize_window(frame_of)
  local special_app_list = { ["System Settings"] = true, ["Reminders"] = true, ["Quantumult X"] = true, ["Arc"] = false, ["AlDente"] = true }
  local window = hs.window.focusedWindow()
  if window then
    local position = frame_of(window)
    local is_standard = window:isStandard()
    local app_name = window:application():name()
    -- hs.alert.show(app_name)

    -- EXIT: Special treatment for `Battle.net`.
    if app_name == "Battle.net" then if window:title() == "Battle.net Login" then window:centerOnScreen() else window:move(position) end return end

    if special_app_list[app_name] ~= nil then
      if special_app_list[app_name] then window:centerOnScreen() else window:move(position) end
    elseif not is_standard then window:centerOnScreen()
    else window:move(position)
    end
  else hs.alert.show("ERROR: No active window!")
  end
end


---Whether a window fills a frame, give or take 5%: apps that size in steps, like terminals, never fill it exactly
---@param window hs.window
---@param frame table {x, y, w, h}
local function _fills(window, frame)
  local window_frame = window:frame()
  local overlap = window_frame:intersect(frame).area
  return overlap >= 0.95 * window_frame.area and overlap >= 0.95 * frame.w * frame.h
end


---A frame centered on the window's screen, no larger than the maximum layout
---@param window hs.window
---@param scale number the scale ratio from 0.0 to 1.0
local function _centered(window, scale)
  local screen = window:screen()
  local screen_frame = screen:frame()
  local maximum = _layouts(screen).maximum
  if screen_frame.w * scale > maximum.w or screen_frame.h * scale > maximum.h then return maximum end
  return {
    x = screen_frame.x + (screen_frame.w * (1 - scale)) / 2,
    y = screen_frame.y + (screen_frame.h * (1 - scale)) / 2 + _top(screen),
    w = screen_frame.w * scale,
    h = screen_frame.h * scale - _top(screen),
  }
end


---Center window
---@param scale number the scale ratio from 0.0 to 1.0
local function center_window(scale)
  _move_and_resize_window(function(window) return _centered(window, scale or 0.85) end)
end


---Cycle the window's size: centered 60%, centered 85%, the whole screen, then 60% again
local function cycle_window_size()
  _move_and_resize_window(function(window)
    local sizes = { _centered(window, 0.6), _centered(window, 0.85), _layouts(window:screen()).maximum }
    for i, frame in ipairs(sizes) do
      if _fills(window, frame) then return sizes[i % #sizes + 1] end
    end
    return sizes[1]  -- any other size, a tiled one's included, starts the cycle
  end)
end


---Move window to a half of its screen; one already there goes on to the facing half of the next screen that way
---@param side "left"|"right"
local function _move_window_to_half(side)
  _move_and_resize_window(function(window)
    local screen = window:screen()
    local half = _layouts(screen)[side]
    local next_screen = side == "left" and screen:toWest() or screen:toEast()
    if next_screen and _fills(window, half) then
      return _layouts(next_screen)[side == "left" and "right" or "left"]
    end
    return half
  end)
end


local function move_window_to_left_half() _move_window_to_half("left") end
local function move_window_to_right_half() _move_window_to_half("right") end
local function maximize_window() _move_and_resize_window(function(window) return _layouts(window:screen()).maximum end) end


-- ══════════════════════════ Return ══════════════════════════

return {
  move_window_to_left_half = move_window_to_left_half,
  move_window_to_right_half = move_window_to_right_half,
  maximize_window = maximize_window,
  center_window = center_window,
  cycle_window_size = cycle_window_size,
}
