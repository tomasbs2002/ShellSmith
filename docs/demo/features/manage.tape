Output manage.gif
Set Width 608
Set Height 450
Source docs/demo/features/setup.tape
Type@70ms "shellsmith list"
Enter
Wait+Screen@3s /projects/
Sleep 1s
Type@70ms "shellsmith show projects"
Enter
Wait+Screen@3s /cd ~/
Sleep 2s
Ctrl+L
Sleep 300ms
Type@70ms "shellsmith rename projects pj"
Enter
Wait+Screen@3s /Rename projects to pj/
Sleep 2s
Type "y"
Enter
Wait+Screen@3s /Renamed projects to pj/
Sleep 1s
Ctrl+L
Sleep 300ms
Type@70ms "shellsmith list"
Enter
Sleep 300ms
Wait+Screen@3s /pj/
Sleep 2s
