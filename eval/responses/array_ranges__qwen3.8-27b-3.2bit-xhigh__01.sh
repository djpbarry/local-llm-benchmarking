compress_indices() {
    if (( $# == 0 )); then
        printf '\n'
        return
    fi

    local -a parts=()
    local start prev cur
    start=$1
    prev=$1
    shift

    for cur in "$@"; do
        if (( cur == prev + 1 )); then
            prev=$cur
        else
            if (( start == prev )); then
                parts+=("$prev")
            else
                parts+=("${start}-${prev}")
            fi
            start=$cur
            prev=$cur
        fi
    done

    if (( start == prev )); then
        parts+=("$prev")
    else
        parts+=("${start}-${prev}")
    fi

    local IFS=,
    printf '%s\n' "${parts[*]}"
}
