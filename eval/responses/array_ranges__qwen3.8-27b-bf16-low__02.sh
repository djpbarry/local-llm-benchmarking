compress_indices() {
    if (( $# == 0 )); then
        echo ""
        return
    fi

    local -a parts=()
    local start prev

    start=$1
    prev=$1
    shift

    for num in "$@"; do
        if (( num == prev + 1 )); then
            prev=$num
        else
            if (( start == prev )); then
                parts+=("$start")
            else
                parts+=("$start-$prev")
            fi
            start=$num
            prev=$num
        fi
    done

    if (( start == prev )); then
        parts+=("$start")
    else
        parts+=("$start-$prev")
    fi

    local IFS=','
    echo "${parts[*]}"
}
