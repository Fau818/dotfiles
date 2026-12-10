# ╔══════════════════════════════════════════════════════════╗
# ║                          Utils                           ║
# ╚══════════════════════════════════════════════════════════╝

# ══════════════════════════ Zoxide ══════════════════════════

if (( $+commands[zoxide] )); then
  # ─── Init Zoxide ──────────────────────────────────────────
  cached_eval zoxide init zsh --cmd j


  # ─── Enhance Zoxide ───────────────────────────────────────
  _ZOXIDE_ECHO=1           # Set to 0 to disable echo
  _ZOXIDE_RETRACT_SECS=60  # How soon after a jump moving on to the next match marks it a miss
  _ZOXIDE_QUERY=() _ZOXIDE_DIRS=() _ZOXIDE_INDEX=0 _ZOXIDE_LANDED='' _ZOXIDE_LANDED_AT=0

  # Jump to the best zoxide match for `$@`; returns non-zero on failure.
  # - New query: searches afresh, skipping the current directory.
  # - Repeated: goes to the next match, undoing the last one's point.
  # - No match: picks with fzf.
  function j() {
    local -a query=("$@")
    local dir
    (( $# )) || query=("${_ZOXIDE_QUERY[@]}")

    # Query
    # NOTE: Keywords are compared quoted, so `j 'a b'` and `j a b` are different queries.
    if (( ${#_ZOXIDE_DIRS} )) && [[ "$PWD" == "$_ZOXIDE_LANDED" && "${(j: :)${(@q)query}}" == "${(j: :)${(@q)_ZOXIDE_QUERY}}" ]]; then
      (( SECONDS - _ZOXIDE_LANDED_AT <= _ZOXIDE_RETRACT_SECS )) && zoxide edit decrement "$PWD" > /dev/null
      _ZOXIDE_INDEX=$(( _ZOXIDE_INDEX % ${#_ZOXIDE_DIRS} + 1 ))
    else
      _ZOXIDE_QUERY=("${query[@]}") _ZOXIDE_DIRS=() _ZOXIDE_INDEX=1
      (( ${#query} )) && _ZOXIDE_DIRS=(${(f)"$(zoxide query --list --exclude "$PWD" -- "${query[@]}")"})
    fi

    # Jump
    if (( ! ${#_ZOXIDE_DIRS} )); then
      # Fallback: fzf with the keywords as its initial query
      dir="$(FZF_DEFAULT_OPTS="$FZF_DEFAULT_OPTS --query=${(qq)${(j: :)query}}" zoxide query --interactive)" && cd -- "$dir"
      return
    fi
    dir="${_ZOXIDE_DIRS[_ZOXIDE_INDEX]}"
    (( _ZOXIDE_ECHO )) && print -r -- "$_ZOXIDE_INDEX/${#_ZOXIDE_DIRS} $dir"
    cd -- "$dir" || { echo_error "zoxide: failed to enter $(echo_hl "$dir")."; return 1 }
    _ZOXIDE_LANDED="$PWD" _ZOXIDE_LANDED_AT=$SECONDS
  }
fi


# ═══════════════════════════ Yazi ═══════════════════════════

# SEE: https://yazi-rs.github.io/docs/quick-start#shell-wrapper
if (( $+commands[yazi] && ! $+functions[__yazi] )); then
  function __yazi() {
    local tmp="$(mktemp -t 'yazi-cwd.XXXXXX')" cwd
    yazi "$@" --cwd-file="$tmp"
    # NOTE: `$PWD` as in the official `y` (yazi keeps symlinks); unlike it, reads via `cat` and checks `-n`, not `-d`.
    if cwd="$(cat -- "$tmp")" && [[ -n "$cwd" && "$cwd" != "$PWD" ]]; then cd -- "$cwd"; fi
    rm -f -- "$tmp"
  }
  alias yazi=__yazi f=__yazi
fi


# ══════════════════════════ Surge ═══════════════════════════

if (( $+commands[surge-cli] )); then
  # Sync the Surge profiles between iCloud and `private/surge/` from any folder; `surge-sync status` previews it.
  alias surge-sync="$DOTFILE_PATH/private/surge/surge-sync"

  # Print the tailnet the way `tailscale status` does, from Surge's Tailscale policy `$1` (`PTailnet` by default):
  # this device first, then each peer as offline, `direct <address>` or `relay "<DERP region>"`, with its latency.
  function tstatus() {
    local json ip
    json=$(surge-cli --raw proxy-runtime-status "${1:-PTailnet}") || return
    # NOTE: Surge measures latency only over a direct path, so each other online peer gets one timed HTTPS round trip
    # \     to its Surge API (`http-api` in the profile), which answers even without the key.
    local rtt=$(
      for ip in ${(f)"$(jq -r '.tailscale.peers[]? | select(.online and .status != "direct") | .addresses[0]' <<< "$json")"}; do
        curl -sk --noproxy '*' -m 2 -o /dev/null -w "$ip %{time_appconnect} %{time_starttransfer}\n" "https://$ip:6171/" &
      done
      wait
    )
    rtt=$(awk '$2 > 0 && $3 > $2 { printf "%s\t%.0f\n", $1, ($3 - $2) * 1000 }' <<< "$rtt" \
      | jq -Rn '[inputs | split("\t") | {(.[0]): (.[1] | tonumber)}] | add // {}')

    local program='
      def short: split(".")[0];
      def path:
        if .online | not then "offline"
        elif .status == "direct" then "direct \(.directAddress)"
        elif .status == "relay" then "relay \"\(.derpRegionCode)\""
        else .status end;
      def latency:
        if .status == "direct" and .latencyMs then "\(.latencyMs) ms"
        elif $rtt[.addresses[0]] then "\($rtt[.addresses[0]]) ms"
        else "-" end;
      # NOTE: Surge reports when this device last talked to the peer, not when the peer was last online.
      def last_activity:
        .lastActivityAgo as $s
        | if $s == null then "-"
          elif $s < 60 then "\($s)s ago"
          elif $s < 3600 then "\($s / 60 | floor)m ago"
          else "\($s / 3600 | floor)h ago" end;

      .tailscale // ((.result // "Not a Tailscale policy") + "\n" | halt_error(1))
      | [.selfIPv4, (.selfName | short), "this device"],
        (.peers[] | [.addresses[0], (.name | short), path, latency, last_activity])
      | @tsv'
    jq -r --argjson rtt "$rtt" "$program" <<< "$json" | column -t -s $'\t'
  }
fi


# ═══════════════════════════ SSH ════════════════════════════

# ─── Kitty's Terminfo ───────────────────────────────────────
# ssh from kitty, which first gives a host reached by name alone kitty's terminfo (ssh sends `TERM=xterm-kitty`).
#   1. Once per host key, so a rebuilt server, whose new key ssh makes you accept, counts as new; options or a remote
#      command skip the check.
#   2. A short connection of its own installs the terminfo where it is missing; it shares no connection, since a
#      login that rides on one shows no MOTD. Then the login follows as usual.
#   3. If that fails, it says so and logs in anyway.
if [[ "$TERM" == 'xterm-kitty' ]] && (( $+commands[infocmp] )); then
  # The marker for host `$1`, named after the end of its key in known_hosts; empty while ssh doesn't know the host.
  function __ssh_terminfo_mark() {
    local name files key
    read -r name files < <(command ssh -G "$1" 2> /dev/null | awk '
      $1 == "hostname" { h = $2 } $1 == "port" { p = $2 } $1 == "hostkeyalias" { a = $2 }
      $1 == "userknownhostsfile" { $1 = ""; f = $0 }
      END { if (a != "" && a != "none") h = a; else if (p != 22) h = "[" h "]:" p; print h, f }')
    key=$(for file in ${=files}; do ssh-keygen -F "$name" -f "$file" 2> /dev/null; done | awk '!/^#/ { print $NF; exit }')
    [[ -n "$key" ]] && print -r -- "$XDG_STATE_HOME/ssh-terminfo/${${key[-20,-1]}//\//_}"
  }

  function ssh() {
    if (( $# == 1 )) && [[ "$1" != -* ]]; then
      local mark=$(__ssh_terminfo_mark "$1")
      if [[ -z "$mark" || ! -e "$mark" ]]; then
        local install='infocmp xterm-kitty > /dev/null 2>&1 || { mkdir -p ~/.terminfo && tic -x -o ~/.terminfo /dev/stdin 2> /dev/null; }'
        if infocmp -a xterm-kitty | command ssh -o ControlPath=none "$1" "$install"; then
          mark=$(__ssh_terminfo_mark "$1")  # The host's key is known by now.
          [[ -n "$mark" ]] && mkdir -p -- "${mark:h}" && : > "$mark"
        else
          echo_warn "ssh: could not give $(echo_hl "$1") kitty's terminfo; logging in anyway."
        fi
      fi
    fi
    command ssh "$@"
  }
fi


# ─── Command Marks ──────────────────────────────────────────
# Over ssh or in tmux, mark where each command starts and ends (OSC 133), as kitty's shell integration does on the
# Mac, so `notify_on_cmd_finish` covers those commands too; in tmux the marks pass through (`tmux.conf`).
if [[ -n "$SSH_CONNECTION" || -n "$TMUX" ]]; then
  function __mark_cmd() {
    [[ -t 1 ]] || return
    local mark=$'\e]133;'"$1"$'\a'
    [[ -n "$TMUX" ]] && mark=$'\ePtmux;\e'"$mark"$'\e\\'
    print -rn -- "$mark"
  }
  function __mark_cmd_start() { __mark_cmd 'C' }
  function __mark_cmd_end() { __mark_cmd "D;$?" }

  autoload -Uz add-zsh-hook
  add-zsh-hook preexec __mark_cmd_start
  add-zsh-hook precmd __mark_cmd_end
fi


# ══════════════════════════ Kitty ═══════════════════════════

# Neovim marks its kitty window while it runs (user vars `in_editor` and `nvim_nav`, nvim's `config/kitty.lua`), so
# kitty hands it cmd+v and ctrl+h/j/k/l, and unmarks it on quitting. One that crashed or was killed leaves the marks,
# and the shell would get those keys; a prompt means Neovim is gone, so clear them. Not from Neovim's own terminal.
if [[ "$TERM" == 'xterm-kitty' && -z "$NVIM" ]]; then
  function __clear_nvim_marks() {
    [[ -t 1 ]] && print -rn -- $'\e]1337;SetUserVar=in_editor\a\e]1337;SetUserVar=nvim_nav\a'
  }

  autoload -Uz add-zsh-hook
  add-zsh-hook precmd __clear_nvim_marks
fi
