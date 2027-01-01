compress_indices() {
    if [ $# -eq 0 ]; then
        echo ""
        return
    fi

    local start=$1 prev=$1 end=$1
    local -a parts=()

    shift

    for n in "$@"; do
        if [ "$n" -eq $((prev + 1)) ]; then
            end=$n
        else
            if [ "$end" -gt "$start" ]; then
                parts+=("${start}-${end}")
            else
                parts+=("$start")
            fi
            start=$n
            end=$n
        fi
        prev=$n
    done

    if [ "$end" -gt "$start" ]; then
        parts+=("${start}-${end}")
    else
        parts+=("$start")
    fi

    local IFS=,
    echo "${parts[*]}"
}
