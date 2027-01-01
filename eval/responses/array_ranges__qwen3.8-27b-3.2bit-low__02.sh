compress_indices() {
    local n=$#
    if (( n == 0 )); then
        echo
        return
    fi

    local -a arr=("$@")
    local result=""
    local run_start=${arr[0]}
    local prev=${arr[0]}
    local curr i

    for (( i=1; i<n; i++ )); do
        curr=${arr[i]}
        if (( curr == prev + 1 )); then
            prev=$curr
        else
            if (( run_start == prev )); then
                result+="${run_start},"
            else
                result+="${run_start}-${prev},"
            fi
            run_start=$curr
            prev=$curr
        fi
    done

    if (( run_start == prev )); then
        result+="${run_start}"
    else
        result+="${run_start}-${prev}"
    fi

    echo "$result"
}
