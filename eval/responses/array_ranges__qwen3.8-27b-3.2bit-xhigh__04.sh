compress_indices() {
    if (( $# == 0 )); then
        printf '\n'
        return 0
    fi

    local -a nums=("$@")
    local count=${#nums[@]}
    local prev=${nums[0]}
    local start=${nums[0]}
    local num
    local sep=0
    local i

    for (( i = 1; i < count; i++ )); do
        num=${nums[i]}

        if (( num != prev + 1 )); then
            if (( prev > start )); then
                if (( sep )); then
                    printf ','
                fi
                printf '%s-%s' "$start" "$prev"
            else
                if (( sep )); then
                    printf ','
                fi
                printf '%s' "$prev"
            fi
            sep=1
            start=$num
        fi

        prev=$num
    done

    if (( prev > start )); then
        if (( sep )); then
            printf ','
        fi
        printf '%s-%s' "$start" "$prev"
    else
        if (( sep )); then
            printf ','
        fi
        printf '%s' "$prev"
    fi

    printf '\n'
}
