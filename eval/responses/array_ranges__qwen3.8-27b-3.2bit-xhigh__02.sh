compress_indices() {
    local -a parts=()
    local prev='' start='' len=0

    for n in "$@"; do
        if [[ -z $prev ]]; then
            prev=$n
            start=$n
            len=1
        elif (( n == prev + 1 )); then
            len=$(( len + 1 ))
            prev=$n
        else
            if (( len > 1 )); then
                parts+=("$start-$prev")
            else
                parts+=("$prev")
            fi
            start=$n
            len=1
            prev=$n
        fi
    done

    if [[ -n $prev ]]; then
        if (( len > 1 )); then
            parts+=("$start-$prev")
        else
            parts+=("$prev")
        fi
    fi

    local IFS=,
    printf '%s\n' "${parts[*]}"
}
