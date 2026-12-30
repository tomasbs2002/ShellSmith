function dev --description 'Jump to a project folder by partial name'
    if test (count $argv) -ne 1; or test -z "$argv[1]"
        echo 'Usage: dev <partial-name>' >&2
        return 1
    end

    set -l root "$HOME/Projects"
    if not test -d "$root"
        echo 'Projects directory does not exist.' >&2
        return 1
    end

    set -l pattern (string escape --style=regex -- "$argv[1]")
    set -l matches
    for folder in (find "$root" -mindepth 1 -type d -print0 | sort -zf | string split0)
        if string match -riq -- "$pattern" (path basename -- "$folder")
            set -a matches "$folder"
        end
    end

    switch (count $matches)
        case 0
            echo 'No matching folders.' >&2
            return 1
        case 1
            cd -- "$matches[1]"
        case '*'
            for i in (seq (count $matches))
                printf '%d) %s\n' $i (string replace -- "$root/" '' "$matches[$i]")
            end

            read -l -P 'Choose a folder number: ' choice; or return 1
            if not contains -- "$choice" (seq (count $matches))
                echo 'Invalid selection.' >&2
                return 1
            end
            cd -- "$matches[$choice]"
    end
end
