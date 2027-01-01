compress_indices() {
    (( $# == 0 )) && { echo; return; }

    local -a a=("$@")
    local n=${#a[@]}
    local out=()
    local start=${a[0]}
    local prev=${a[0]}

    for (( i=1; i<n; i++ )); do
        local curr=${a[i]}
        if (( curr == prev + 1 )); then
            prev=$curr
        else
            if (( start == prev )); then
                out+=("$start")
            else
                out+=("$start-$prev")
            fi
            start=$curr
            prev=$curr
        fi
    done

    if (( start == prev )); then
        out+=("$start")
    else
        out+=("$start-$prev")
    fi

    local IFS=,
    echo "${out[*]}"
}
