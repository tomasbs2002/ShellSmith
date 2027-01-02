function scale
    test (count $argv) -eq 1
    and test "$argv[1]" -gt 0
    or return 2
    wlr-randr --output eDP-1 \
        --scale "$argv[1]"
end
