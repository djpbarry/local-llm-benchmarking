compress_indices() {
    if [ $# -eq 0 ]; then
        echo
        return
    fi

    local out="" start prev cur
    start=$1
    prev=$1
    shift

    for cur in "$@"; do
        if [ "$cur" -eq "$((prev + 1))" ]; then
            prev=$cur
        else
            if [ "$start" -eq "$prev" ]; then
                out="${out:+$out,}$start"
            else
                out="${out:+$out,}$start-$prev"
            fi
            start=$cur
            prev=$cur
        fi
    done

    if [ "$start" -eq "$prev" ]; then
        out="${out:+$out,}$start"
    else
        out="${out:+$out,}$start-$prev"
    fi

    echo "$out"
}
