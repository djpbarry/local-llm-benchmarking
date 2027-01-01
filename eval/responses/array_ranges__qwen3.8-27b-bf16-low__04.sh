compress_indices() {
    if (( $# == 0 )); then
        printf '\n'
        return
    fi

    local -a nums=("$@")
    local n=${#nums[@]}
    local result=""
    local start=0
    local i

    for (( i = 1; i < n; i++ )); do
        if (( nums[i] != nums[i - 1] + 1 )); then
            if (( i - 1 > start )); then
                result+=("${nums[start]}-${nums[i - 1]},")
            else
                result+=("${nums[start]},")
            fi
            start=$i
        fi
    done

    if (( n - 1 > start )); then
        result+=("${nums[start]}-${nums[n - 1]}")
    else
        result+=("${nums[start]}")
    fi

    printf '%s\n' "$result"
}
