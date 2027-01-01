compress_indices() {
    local n=$#
    if (( n == 0 )); then
        echo ""
        return
    fi

    local -a nums=("$@")
    local result=""
    local start=${nums[0]}
    local prev=${nums[0]}

    for (( i=1; i<n; i++ )); do
        local curr=${nums[i]}
        if (( curr == prev + 1 )); then
            prev=$curr
        else
            if (( start == prev )); then
                result+="$start,"
            else
                result+="${start}-${prev},"
            fi
            start=$curr
            prev=$curr
        fi
    done

    if (( start == prev )); then
        result+="$start"
    else
        result+="${start}-${prev}"
    fi

    echo "$result"
}
