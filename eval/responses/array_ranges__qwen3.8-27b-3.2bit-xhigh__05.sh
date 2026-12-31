compress_indices() {
    local -a parts=()
    local start='' prev='' num

    for num in "$@"; do
        if [[ -z $prev ]]; then
            start=$num
            prev=$num
        elif (( num == prev + 1 )); then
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

    if [[ -n $prev ]]; then
        if (( start == prev )); then
            parts+=("$start")
        else
            parts+=("$start-$prev")
        fi
    fi

    if (( ${#parts[@]} )); then
        local IFS=,
        printf '%s\n' "${parts[*]}"
    else
        printf '\n'
    fi
}
