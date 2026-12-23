#!/bin/sh
# NX300 S2 preview adapter for the NX300M engine's smartfilter-preview.sh contract.
R=/mnt/mmc/nx300m-mod
S=$R/s2
D=/mnt/mmc/nx300m-port
OP=${1:-sync}

pid=
for p in /proc/[0-9]*; do c=$(cat "$p/comm" 2>/dev/null) || continue; case "$c" in di-camera-app*) pid=${p#/proc/};; esac; done
[ -n "$pid" ] || exit 4

case "$OP" in
    restore|stop)
        "$S/sf-loader.arm" restore --pid "$pid" --blob "$S/sf-ram.bin" >/dev/null 2>&1
        exit $?
        ;;
    status)
        "$S/sf-loader.arm" status --pid "$pid"
        exit $?
        ;;
    diag-export)
        {
            date -u '+%Y-%m-%dT%H:%M:%SZ'
            echo "pid=$pid"
            /mnt/mmc/nx300m-mod/bin/lut_live_loader.arm status --pid "$pid" 2>&1 || :
            "$S/sf-loader.arm" status --pid "$pid" 2>&1 || :
        } > /mnt/mmc/nx300m-port/preview-diag.txt
        echo '{"ok":true,"path":"/mnt/mmc/nx300m-port/preview-diag.txt"}'
        exit 0
        ;;
    sync|sync-ram|enable-s2)
        path=$(awk '{print $2}' /var/run/nx300m-lut-selection 2>/dev/null)
        key=$(printf '%s' "$path" | sed 's#.*/looks/##; s#/table.*##')
        if [ -z "$path" ] || [ "$key" = "__off" ]; then
            "$S/sf-loader.arm" restore --pid "$pid" --blob "$S/sf-ram.bin" >/dev/null 2>&1
            exit 0
        fi
        [ -r "$R/looks/$key/table.d4lut" ] || exit 5
        cp "$R/looks/$key/table.d4lut" "$S/sf-lut.bin" || exit 5
        i=0
        while [ "$i" -lt 60 ]; do
            vs=0; ud=0
            for t in /proc/$pid/task/*/comm; do c=$(cat "$t" 2>/dev/null) || continue; case "$c" in videosrc) vs=$((vs+1));; udd_intr_handle) ud=$((ud+1));; esac; done
            [ "$vs" -ge 1 ] && [ "$ud" -ge 2 ] && break
            i=$((i+1)); sleep 1
        done
        "$S/sf-loader.arm" apply --pid "$pid" --blob "$S/sf-ram.bin" --table "$S/sf-lut.bin" --look "$key" --strength 100 --timing 1 --session 1
        exit $?
        ;;
    *)
        exit 2
        ;;
esac
