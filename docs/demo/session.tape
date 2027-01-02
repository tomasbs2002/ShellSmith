# Run in a fresh stage as described in README.md in this directory.
Output session.gif
Set Shell "fish"
Set FontFamily "DejaVu Sans Mono"
Set FontSize 24
Set Width 738
Set Height 436
Set Padding 24
Set Framerate 15
Set Theme "Catppuccin Mocha"
Set TypingSpeed 2ms
Hide
Type "fish_add_path --path $PWD; set -g fish_autosuggestion_enabled 0; set -g fish_color_command 80D8B0; set -g fish_color_param F5F2EB; set -g start $PWD; function fish_prompt; if test $PWD != $start; set_color 80D8B0; prompt_pwd --dir-length=0; end; set_color F5A623; printf '❯ '; set_color normal; end; clear"
Enter
Sleep 400ms
Show
Type@87ms "shellsmith create"
Enter
Wait+Screen@3s /What should the command do/
Type@36ms "I want to jump to a folder in ~/Projects by typing part of its name."
Sleep 1s
Enter
Wait+Screen@3s /first match/
Sleep 2.5s
Type@24ms "Show me the matches in alphabetical order and let me pick one by number. If I get the number wrong, leave me where I am."
Sleep 1.8s
Enter
Wait+Screen@3s /Choose a name/
Sleep 600ms
Type "4"
Enter
Wait+Screen@2s /Custom name/
Type@187ms "dev"
Sleep 700ms
Hide
Enter
Wait+Screen@3s /Propose isolated/
Show
Sleep 2s
Type "y"
Sleep 500ms
Hide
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
Show
Type@73ms "shellsmith test dev"
Enter
Wait+Screen@8s /untested/
Sleep 3.5s
Ctrl+L
Sleep 300ms
Type@140ms "dev api"
Enter
Wait+Screen@3s /Projects.atlas-api/
Sleep 1.4s
Type@140ms "dev atlas"
Enter
Wait+Screen@3s /Choose a folder number/
Sleep 1.2s
Type "2"
Sleep 450ms
Enter
Sleep 500ms
Wait+Screen@3s /Projects.atlas-web/
Sleep 3s
