# Checks password-less remote control requests (kitty.conf: `remote_control_password "" rc_from_nvim.py`).
# Anything printed in a kitty window can send one, so only what Neovim sends passes: `action open_url` for web and
# mailto links (from over ssh), and `action neighboring_window` to the next pane (at the edge of its windows).
# NOTE: kitty caches this module; restart kitty after editing it.

SIDES = {"left", "right", "up", "down"}


def is_cmd_allowed(pcmd, window, from_socket, extra_data):
  """Return True for `action open_url <web or mailto link>` or `action neighboring_window <side>`, else False."""
  payload = pcmd.get("payload")
  if pcmd.get("cmd") != "action" or not isinstance(payload, dict): return False

  words = str(payload.get("action", "")).split()
  if len(words) != 2: return False
  # file:// stays out, as macOS `open` would launch what it points to.
  if words[0] == "open_url": return words[1].startswith(("https://", "http://", "mailto:"))
  return words[0] == "neighboring_window" and words[1] in SIDES
