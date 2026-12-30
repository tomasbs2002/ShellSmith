# Run in a fresh stage as described in docs/demo/README.md.
Output example.gif
Set Shell "fish"
Set FontFamily "DejaVu Sans Mono"
Set FontSize 24
Set Width 780
Set Height 436
Set Padding 24
Set Framerate 15
Set Theme "Catppuccin Mocha"
Set TypingSpeed 2ms
Hide
Type "set -g fish_color_command 80D8B0; set -g fish_color_param F5F2EB; set -g start $PWD; function fish_prompt; if test $PWD != $start; set_color 80D8B0; prompt_pwd --dir-length=0; end; set_color F5A623; printf '❯ '; set_color normal; end; clear"
Enter
Sleep 400ms
Show
Type@65ms "./shellsmith create"
Enter
Wait+Screen@3s /What should the command do/
Type@27ms "Jump to a folder in ~/Projects by part of its name. Ask me how to handle ties."
Sleep 1s
Enter
Wait+Screen@3s /first match/
Sleep 2.5s
Type@18ms "Show a numbered list in alphabetical order and let me choose. Match literal text ignoring case. Stay put on bad input or no match."
Sleep 1.8s
Enter
Wait+Screen@3s /Choose a name/
Sleep 600ms
Type "4"
Enter
Wait+Screen@2s /Custom name/
Type@140ms "dev"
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
Type@55ms "./shellsmith test dev"
Enter
Wait+Screen@8s /untested/
Sleep 3.5s
Ctrl+L
Sleep 300ms
Type@105ms "dev api"
Enter
Wait+Screen@3s /Projects.atlas-api/
Sleep 1.4s
Type@105ms "dev atlas"
Enter
Wait+Screen@3s /Choose a folder number/
Sleep 1.2s
Type "2"
Sleep 450ms
Enter
Sleep 500ms
Wait+Screen@3s /Projects.atlas-web/
Sleep 3s
