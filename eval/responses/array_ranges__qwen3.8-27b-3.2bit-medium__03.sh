compress_indices() {
    if (( $# == 0 )); then
        echo
        return
    fi

    local start=$1 prev=$1 cur
    local parts=()

    for cur in "${@:2}"; do
        if (( cur == prev + 1 )); then
            prev=$cur
        else
            if (( start == prev )); then
                parts+=("$start")
            else
                parts+=("$start-$prev")
            fi
            start=$cur
            prev=$cur
        fi
    done

    if (( start == prev )); then
        parts+=("$start")
    else
        parts+=("$start-$prev")
    fi

    local IFS=,
    echo "${parts[*]}"
}
