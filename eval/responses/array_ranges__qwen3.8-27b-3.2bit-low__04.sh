compress_indices() {
    if [ $# -eq 0 ]; then
        echo ""
        return
    fi

    local start=$1 prev=$1
    local parts=()

    shift
    for n in "$@"; do
        if [ "$n" -eq $((prev + 1)) ]; then
            prev=$n
        else
            if [ "$prev" -gt "$start" ]; then
                parts+=("${start}-${prev}")
            else
                parts+=("${start}")
            fi
            start=$n
            prev=$n
        fi
    done

    if [ "$prev" -gt "$start" ]; then
        parts+=("${start}-${prev}")
    else
        parts+=("${start}")
    fi

    local IFS=,
    echo "${parts[*]}"
}
