# Run in a fresh stage as described in docs/demo/README.md.
Output example.gif
Set Shell "fish"
Set FontFamily "DejaVu Sans Mono"
Set FontSize 24
Set Width 634
Set Height 264
Set Padding 24
Set Framerate 15
Set Theme "Catppuccin Mocha"
Set TypingSpeed 2ms
Hide
Type "fish_add_path --path $PWD; set -g fish_autosuggestion_enabled 0; set -g fish_color_command 80D8B0; set -g fish_color_param F5F2EB; set -g start $PWD; function fish_prompt; if test $PWD != $start; set_color 80D8B0; printf '%s ' (prompt_pwd --dir-length=0); end; set_color F5A623; printf '❯ '; set_color normal; end; clear"
Enter
Sleep 400ms
Show
Type@105ms "shellsmith create"
Sleep 350ms
Hide
Enter
Wait+Screen@3s /What should the command do/
Type "I want to jump to a folder in ~/Projects by typing part of its name."
Sleep 200ms
Show
Sleep 3.6s
Hide
Enter
Wait+Screen@3s /first match/
Type "Show me the matches in alphabetical order and let me pick one by number. If I get the number wrong, leave me where I am."
Sleep 200ms
Enter
Wait+Screen@3s /Choose a name/
Type "4"
Enter
Wait+Screen@2s /Custom name/
Show
Sleep 650ms
Type@187ms "dev"
Sleep 1.25s
Hide
Enter
Wait+Screen@3s /Propose isolated/
Type "y"
Enter
Wait+Screen@3s /Approve this plan/
Type "y"
Enter
Wait+Screen@8s /Install to/
Type "y"
Enter
Wait+Screen@3s /Installed/
Sleep 300ms
Type "source ~/.config/fish/functions/dev.fish"
Enter
Sleep 300ms
Ctrl+L
Sleep 300ms
Type "dev api"
Sleep 200ms
Show
Sleep 550ms
Enter
Wait+Screen@3s /Projects.atlas-api/
Sleep 2s
Type@140ms "dev atlas"
Enter
Wait+Screen@3s /Choose a folder number/
Sleep 2s
Type "2"
Sleep 450ms
Enter
Sleep 500ms
Wait+Screen@3s /Projects.atlas-web/
Sleep 3s
