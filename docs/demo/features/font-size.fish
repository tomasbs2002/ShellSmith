function font-size
    set n "$argv[1]"
    string match -qr '^[1-9]\d*$' -- $n
    or return 1
    echo font_size $n
end
