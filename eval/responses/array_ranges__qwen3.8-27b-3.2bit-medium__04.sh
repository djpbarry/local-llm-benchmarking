compress_indices() {
    local -a nums=("$@")
    local n=${#nums[@]}

    if (( n == 0 )); then
        printf '\n'
        return
    fi

    local -a parts=()
    local start=${nums[0]}
    local prev=${nums[0]}

    for (( i = 1; i < n; i++ )); do
        if (( nums[i] == prev + 1 )); then
            prev=${nums[i]}
        else
            if (( prev > start )); then
                parts+=("${start}-${prev}")
            else
                parts+=("${start}")
            fi
            start=${nums[i]}
            prev=${nums[i]}
        fi
    done

    if (( prev > start )); then
        parts+=("${start}-${prev}")
    else
        parts+=("${start}")
    fi

    local IFS=,
    printf '%s\n' "${parts[*]}"
}
