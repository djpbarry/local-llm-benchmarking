compress_indices() {
    local -a nums=("$@")
    local count=${#nums[@]}
    if (( count == 0 )); then
        printf '\n'
        return
    fi

    local -a parts=()
    local start=${nums[0]}
    local prev=${nums[0]}
    local curr i

    for (( i = 1; i < count; i++ )); do
        curr=${nums[i]}
        if (( curr == prev + 1 )); then
            prev=$curr
        else
            if (( start == prev )); then
                parts+=("$start")
            else
                parts+=("$start-$prev")
            fi
            start=$curr
            prev=$curr
        fi
    done

    if (( start == prev )); then
        parts+=("$start")
    else
        parts+=("$start-$prev")
    fi

    local IFS=','
    printf '%s\n' "${parts[*]}"
}
