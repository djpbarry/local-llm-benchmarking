compress_indices() {
    local -a nums=("$@")
    local n=${#nums[@]}

    if (( n == 0 )); then
        printf '\n'
        return
    fi

    local prefix="" i=0
    while (( i < n )); do
        local j=$(( i + 1 ))
        while (( j < n )) && (( nums[j] == nums[j - 1] + 1 )); do
            (( j++ ))
        done
        if (( j - i >= 2 )); then
            prefix+=,"${nums[i]}-${nums[j - 1]}"
        else
            prefix+=,"${nums[i]}"
        fi
        i=$j
    done

    printf '%s\n' "${prefix#,}"
}
