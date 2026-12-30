# Refresh the static README screenshot from the repository root on Linux.
# Requires VHS 2.0.0, DejaVu Sans Mono, Python 3 and Fish.
# Run in Bash.
#
# (
#   set -eu
#   stage=$(mktemp -d)
#   mkdir -p "$stage/home/.config/fish/functions"
#   cp docs/mkcd.fish "$stage/home/.config/fish/functions/"
#   cp -r shellsmith shellsmith_core docs/example.tape "$stage/"
#   cd "$stage"
#   export PATH="$(dirname "$(command -v vhs)"):/usr/bin:/bin"
#   env -i HOME="$PWD/home" PATH="$PATH" XDG_CACHE_HOME="$PWD/cache" LC_ALL=C.UTF-8 timeout 30s bash -ec '
#     ./shellsmith show mkcd
#     ./shellsmith test mkcd --syntax-only
#     vhs validate example.tape
#     vhs example.tape
#   '
#   echo "Review $stage/example.png before copying it to docs/example.png"
# )
#
# Expect the fixture source followed by
# Fish syntax passed. Functional behavior untested.

Set Shell "fish"
Set FontFamily "DejaVu Sans Mono"
Set FontSize 26
Set Width 930
Set Height 300
Set Padding 32
Set Theme "Catppuccin Mocha"
Set TypingSpeed 5ms
Hide
Type "set -g fish_color_command brgreen; set -g fish_color_param brblue; set -g fish_color_option bryellow; function fish_prompt; set_color brcyan; printf '❯ '; set_color normal; end; clear"
Enter
Sleep 300ms
Type "./shellsmith show mkcd"
Sleep 250ms
Enter
Wait+Screen@3s /end/
Sleep 400ms
Type "./shellsmith test mkcd --syntax-only"
Sleep 250ms
Enter
Wait+Screen@3s /Functional behavior untested/
Show
Sleep 500ms
Screenshot example.png
