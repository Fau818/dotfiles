# ╔══════════════════════════════════════════════════════════╗
# ║                        Zsh Config                        ║
# ╚══════════════════════════════════════════════════════════╝

# ┌──────────────────────────────────────────────────────────┐
# │               Powerlevel10k Instant Prompt               │
# └──────────────────────────────────────────────────────────┘

if [[ -r "${XDG_CACHE_HOME:-$HOME/.cache}/p10k-instant-prompt-${(%):-%n}.zsh" ]]; then
  source "${XDG_CACHE_HOME:-$HOME/.cache}/p10k-instant-prompt-${(%):-%n}.zsh"
fi
# Source p10k configuration
[[ ! -f "${ZDOTDIR:-$HOME}/.p10k.zsh" ]] || source "${ZDOTDIR:-$HOME}/.p10k.zsh"


# ┌──────────────────────────────────────────────────────────┐
# │                 Phoenix ZSH Preferences                  │
# └──────────────────────────────────────────────────────────┘

setopt interactive_comments

typeset -U fpath
fpath=($ZDOTDIR/completions $ZCACHEDIR/completions $XDG_DATA_HOME/zsh/site-functions $fpath)


# ═════════════════════════ Aliases ══════════════════════════

# ─── Basic ──────────────────────────────────────────────────
# alias sudo='sudo -E '
alias vi='vi -i NONE'
alias mv='mv -v'
alias wget="wget --hsts-file=$XDG_CACHE_HOME/.wget-hsts"
alias ctaz='tar -zcvf' xtaz='tar -zxvf'
alias gcmm='git commit -m' gcmmd='gcmm "$(date)"'


# ─── Tools ──────────────────────────────────────────────────
# ┄┄┄ Kitty
[[ "$TERM" == 'xterm-kitty' ]] && alias kssh='kitty +kitten ssh'
# ┄┄┄ Rsync
(( $+commands[rsync] )) && alias frsync='rsync -razvhP'
# ┄┄┄ Mysql
(( $+commands[mysql] )) && alias mysqlStart='mysql.server start' mysqlStop='mysql.server stop'
# ┄┄┄ Neovim
(( $+commands[nvim] )) && alias vim=nvim
# ┄┄┄ Thefuck
(( $+commands[thefuck] )) && eval "$(thefuck --alias)" && alias ff=fuck
# ┄┄┄ Yabai
(( $+commands[yabai] )) && alias yabai_sudo='echo "$(whoami) ALL=(root) NOPASSWD: sha256:$(shasum -a 256 "${commands[yabai]}" | cut -d " " -f 1) ${commands[yabai]} --load-sa" | sudo tee /private/etc/sudoers.d/yabai > /dev/null'
# ┄┄┄ Ripgrep
(( $+commands[rg] )) && alias rg="rg --ignore-file '$XDG_CONFIG_HOME/git/ignore' --hyperlink-format=kitty"


# ═════════════════════════ Plugins ══════════════════════════

# ─── Core ───────────────────────────────────────────────────
source "$ZPLUGINDIR/colorful_print.zsh"
source "$ZPLUGINDIR/cache.zsh"
source "$ZPLUGINDIR/vpn.zsh"
source "$ZPLUGINDIR/bash.zsh"


# ─── Tools ──────────────────────────────────────────────────
source "$ZPLUGINDIR/homebrew.zsh"
source "$ZPLUGINDIR/ssh.zsh"
source "$ZPLUGINDIR/docker.zsh"
source "$ZPLUGINDIR/python.zsh"
source "$ZPLUGINDIR/utils.zsh"
source "$ZPLUGINDIR/stow.zsh"
source "$ZPLUGINDIR/pinstall.zsh"


# ─── Zinit ──────────────────────────────────────────────────
source "$ZPLUGINDIR/zinit.zsh"


# ─── After Zinit ────────────────────────────────────────────
# NOTE: For plugins whose completions need compinit, which runs in zinit.
source "$ZPLUGINDIR/gcloud.zsh"

# Eza (NOTE: After zinit, or OMZL::theme-and-appearance.zsh overrides ls.)
(( $+commands[eza] )) && alias ls='eza --icons --time-style=iso'


# ═══════════════════════ Completions ════════════════════════

# NOTE: Generated into `$ZCACHEDIR/completions` on first use and refreshed whenever the tool itself is upgraded.

# ┄┄┄ Python
cached_compdef ruff ruff generate-shell-completion zsh
cached_compdef uv uv generate-shell-completion zsh

# ┄┄┄ Rust
cached_compdef cargo rustup completions zsh cargo
cached_compdef rustup rustup completions zsh rustup

# ┄┄┄ Codeforces
# NOTE: `$ZCACHEDIR/completions` comes first in `$fpath`, so this `_cf` wins over zsh-completions' (Cloud Foundry's `cf`).
cached_compdef cf cf completion zsh
