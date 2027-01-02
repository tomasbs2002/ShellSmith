Output edit.gif
Set Width 648
Set Height 660
Source docs/demo/features/setup.tape
Type "shellsmith edit mkcd"
Enter
Wait+Screen@3s /What should change/
Type@56ms "Can you warn me if I forget to quote a folder name?"
Sleep 1s
Enter
Wait+Screen@3s /Replace/
Sleep 5s
Type "y"
Enter
Wait+Screen@3s /Updated/
Sleep 500ms
Hide
Type@2ms "source ~/.config/fish/functions/mkcd.fish"
Enter
Sleep 300ms
Ctrl+L
Sleep 300ms
Show
Type@80ms "mkcd Trip photos"
Enter
Wait+Screen@3s /Usage: mkcd/
Sleep 1.5s
Type@80ms "mkcd 'Trip photos'"
Enter
Sleep 350ms
Type@70ms 'basename "$PWD"'
Enter
Sleep 400ms
Wait+Screen@3s /Trip photos/
Sleep 2.6s
