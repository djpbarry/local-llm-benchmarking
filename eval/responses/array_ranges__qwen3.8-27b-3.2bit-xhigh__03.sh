compress_indices() {
    local out='' sep='' start prev num first=1

    for num in "$@"; do
        if (( first )); then
            start=$num
            prev=$num
            first=0
            continue
        fi

        if (( num == prev + 1 )); then
            prev=$num
            continue
        fi

        if (( start < prev )); then
            out+="${sep}${start}-${prev}"
        else
            out+="${sep}${start}"
        fi
        sep=','

        start=$num
        prev=$num
    done

    if (( ! first )); then
        if (( start < prev )); then
            out+="${sep}${start}-${prev}"
        else
            out+="${sep}${start}"
        fi
    fi

    printf '%s\n' "$out"
}
