# From cpu-profiling/submit_all_jobs.sh
compress_indices() {
    local spec="" start="" prev=""
    for i in "$@"; do
        if [ -n "$prev" ] && [ "$i" -eq $((prev + 1)) ]; then
            prev=$i
            continue
        fi
        [ -n "$start" ] && spec+="${spec:+,}$start$([ "$prev" -ne "$start" ] && echo "-$prev")"
        start=$i
        prev=$i
    done
    [ -n "$start" ] && spec+="${spec:+,}$start$([ "$prev" -ne "$start" ] && echo "-$prev")"
    echo "$spec"
}
