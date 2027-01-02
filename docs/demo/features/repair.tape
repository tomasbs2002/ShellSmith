Output repair.gif
Set Width 752
Set Height 760
Source docs/demo/features/setup.tape
Type "shellsmith repair font-size"
Enter
Wait+Screen@3s /What did you run/
Type@60ms "It doesn't accept the command when I write 12.5."
Sleep 1s
Hide
Enter
Wait+Screen@3s /propose functional/
Type "y"
Enter
Wait+Screen@3s /Approve this plan/
Type "y"
Enter
Wait+Screen@8s /Replace/
Show
Sleep 9s
Type "y"
Enter
Wait+Screen@3s /Updated/
Sleep 1s
Hide
Type@2ms "source ~/.config/fish/functions/font-size.fish"
Enter
Sleep 300ms
Ctrl+L
Sleep 300ms
Show
Type "font-size 12.5"
Enter
Wait+Screen@3s /font_size 12.5/
Sleep 3s
