compress_indices() {
    if [ $# -eq 0 ]; then
        echo ""
        return
    fi

    local args=( "$@" )
    local n=${#args[@]}
    local result=()
    local start=${args[0]}
    local prev=${args[0]}

    for (( i=1; i<n; i++ )); do
        local cur=${args[i]}
        if (( cur == prev + 1 )); then
            prev=$cur
        else
            if (( start == prev )); then
                result+=("$start")
            else
                result+=("$start-$prev")
            fi
            start=$cur
            prev=$cur
        fi
    done

    if (( start == prev )); then
        result+=("$start")
    else
        result+=("$start-$prev")
    fi

    local IFS=','
    echo "${result[*]}"
}
