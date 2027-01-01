compress_indices() {
    local n=$#
    if (( n == 0 )); then
        printf '\n'
        return
    fi

    local -a args=("$@")
    local result=""
    local start=${args[0]}
    local prev=${args[0]}

    for (( i=1; i<n; i++ )); do
        local curr=${args[i]}
        if (( curr == prev + 1 )); then
            prev=$curr
        else
            if (( start == prev )); then
                local seg="$start"
            else
                local seg="$start-$prev"
            fi
            if [[ -n "$result" ]]; then
                result="$result,$seg"
            else
                result="$seg"
            fi
            start=$curr
            prev=$curr
        fi
    done

    if (( start == prev )); then
        local seg="$start"
    else
        local seg="$start-$prev"
    fi
    if [[ -n "$result" ]]; then
        result="$result,$seg"
    else
        result="$seg"
    fi

    printf '%s\n' "$result"
}
