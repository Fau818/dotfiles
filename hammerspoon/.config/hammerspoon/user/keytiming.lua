-- ╔══════════════════════════════════════════════════════════╗
-- ║                        Key Timing                        ║
-- ╚══════════════════════════════════════════════════════════╝

-- Records when each key goes down and up, for tuning the Silakka54's thumb keys
-- (`karabiner/.config/karabiner/silakka54/keytiming.py` reads the logs). Only for a test: init.lua doesn't
-- load it, since every key waits on Hammerspoon while it records. Returns the module.
--   start: hs -c 'require("user.keytiming").start()'
--   stop:  hs -c 'require("user.keytiming").stop()'   (a reload stops it too)
-- 1. The tap puts each key down and up (autorepeat skipped) and each modifier change in a buffer, and lets it go.
-- 2. Every few seconds the buffer is appended to `~/Library/Logs/keytiming/<YYYY-MM-DD>.log`:
--    `@ <local time> <ms>`, which ties the events' clock to the wall clock, then a line per event,
--    `<ms> <d|u|f> <key code> <flags>`: ms since boot, down, up or a modifier change, the macOS key code,
--    and the raw modifier flags in hex.
-- 3. Logs older than `keep_days` are deleted at each start.
-- 4. While it records, a watchdog turns the tap back on whenever macOS turns it off.

-- ══════════════════════ Configuration ═══════════════════════

local dir = os.getenv("HOME") .. "/Library/Logs/keytiming"  -- local only, out of git and iCloud
local keep_days = 30
local flush_seconds = 5


-- ════════════════════════ Recording ═════════════════════════

local M = { running = false }

local types = hs.eventtap.event.types
local autorepeat = hs.eventtap.event.properties.keyboardEventAutorepeat
local kinds = { [types.keyDown] = "d", [types.keyUp] = "u", [types.flagsChanged] = "f" }
local buffer, size = {}, 0  -- four slots an event: time (ns since boot), kind, key code, flags


---Buffer one event and let it through, doing no more, as every key waits for this to return
---@param event hs.eventtap.event
---@return boolean # false, so the event goes on
local function _record(event)
  local kind = kinds[event:getType()]
  if kind == "d" and event:getProperty(autorepeat) ~= 0 then return false end
  buffer[size + 1], buffer[size + 2], buffer[size + 3], buffer[size + 4] =
    event:timestamp(), kind, event:getKeyCode(), event:rawFlags()
  size = size + 4
  return false
end


---Append the buffered events to today's log; they're dropped if it can't be written, so memory stays small
local function _flush()
  if size == 0 then return end
  local lines = { string.format("@ %s %.3f", os.date("%Y-%m-%dT%H:%M:%S"), hs.timer.absoluteTime() / 1e6) }
  for i = 1, size, 4 do
    lines[#lines + 1] = string.format("%.3f %s %d %x", buffer[i] / 1e6, buffer[i + 1], buffer[i + 2], buffer[i + 3])
  end
  buffer, size = {}, 0
  hs.fs.mkdir(dir)
  local file = io.open(string.format("%s/%s.log", dir, os.date("%Y-%m-%d")), "a")
  if not file then return end
  file:write(table.concat(lines, "\n"), "\n")
  file:close()
end


---Delete the logs older than `keep_days`
local function _prune()
  hs.fs.mkdir(dir)
  local oldest = os.date("%Y-%m-%d", os.time() - keep_days * 86400)
  for name in hs.fs.dir(dir) do
    local day = name:match("^(%d%d%d%d%-%d%d%-%d%d)%.log$")
    if day and day < oldest then os.remove(dir .. "/" .. name) end
  end
end


-- ══════════════════════ Start and Stop ══════════════════════

---Start recording, until `stop()` or the next reload
function M.start()
  if M.running then return end
  M.tap = M.tap or hs.eventtap.new({ types.keyDown, types.keyUp, types.flagsChanged }, _record)
  M.flusher = hs.timer.doEvery(flush_seconds, _flush)
  M.watchdog = hs.timer.doEvery(10, function()
    if not M.tap:isEnabled() then M.tap:start() end
  end)
  _prune()
  M.running = true
  M.tap:start()
end


---Stop recording, writing out what's buffered
function M.stop()
  if not M.running then return end
  M.running = false
  M.tap:stop()
  M.flusher:stop()
  M.watchdog:stop()
  _flush()
end


local shutdown = hs.shutdownCallback  -- a reload or quit writes out what's buffered first
hs.shutdownCallback = function()
  _flush()
  if shutdown then shutdown() end
end

return M
