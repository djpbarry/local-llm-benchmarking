compress_indices() {
    if [ $# -eq 0 ]; then
        printf '\n'
        return
    fi

    local result=""
    local start=$1 prev=$1
    shift

    for num in "$@"; do
        if [ "$num" -eq $((prev + 1)) ]; then
            prev=$num
        else
            if [ "$start" -ne "$prev" ]; then
                result+="${result:+,}${start}-${prev}"
            else
                result+="${result:+,}${start}"
            fi
            start=$num
            prev=$num
        fi
    done

    if [ "$start" -ne "$prev" ]; then
        result+="${result:+,}${start}-${prev}"
    else
        result+="${result:+,}${start}"
    fi

    printf '%s\n' "$result"
}
