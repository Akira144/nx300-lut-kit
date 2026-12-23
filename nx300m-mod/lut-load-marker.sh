#!/bin/sh
# NX300 marker-contract wrapper for the NX300M engine.
# Engine calls: sh lut-load.sh apply
R=/mnt/mmc/nx300m-mod
D=/mnt/mmc/nx300m-port
BLOB=$R/lib/lut_ram_blob.bin
LOADER=$R/bin/lut_live_loader.arm
MARK=/var/run/nx300m-lut-ram-hook
OP=${1:-apply}

pid=
for p in /proc/[0-9]*; do
    c=$(cat "$p/comm" 2>/dev/null) || continue
    case "$c" in di-camera-app*) pid=${p#/proc/};; esac
done
[ -n "$pid" ] || exit 4

case "$OP" in
    apply)
        # If the resident hooks are already installed, changing the LUT only
        # needs a new /var/run/nx300m-lut-selection; the hook reloads the table
        # on the next frame. Re-running the loader here trips its existing-image
        # guard and leaves a half-installed slot.
        if [ -f "$MARK" ] && [ -f /var/run/nx300m-lut-selection ] &&
           "$LOADER" status --pid "$pid" 2>/dev/null | grep -q '"ram_hooks_installed":true'; then
            exit 0
        fi
        # Same committed selection + live marker: the hooks are already in
        # place. Re-running the loader on an identical image can trip the
        # "existing hooks" guard, so treat it as a no-op and let the engine
        # stage the selection again.
        if [ -f "$MARK" ] && [ -f /var/run/nx300m-lut-selection ] &&
           [ -f "$D/last-applied-selection" ] &&
           cmp -s /var/run/nx300m-lut-selection "$D/last-applied-selection"; then
            exit 0
        fi
        "$LOADER" apply --pid "$pid" --blob "$BLOB" --root "$R" > "$D/marker-loader.json" 2>&1
        rc=$?
        # A previous "off" can leave the Still hooks installed; the NX300
        # loader then refuses to reapply. Restore first, then retry once.
        if [ "$rc" != 0 ] && grep -Eq 'Existing hooks are not fully installed|refusing reapply|Existing RAM image' "$D/marker-loader.json" 2>/dev/null; then
            /bin/sh "$R/smartfilter-preview-s2.sh" restore >> "$D/marker-loader-restore.log" 2>&1 || :
            "$LOADER" restore --pid "$pid" >> "$D/marker-loader-restore.log" 2>&1 || :
            "$LOADER" restore-known --pid "$pid" --blob "$BLOB" --root "$R" >> "$D/marker-loader-restore.log" 2>&1 || :
            "$LOADER" apply --pid "$pid" --blob "$BLOB" --root "$R" > "$D/marker-loader-retry.log" 2>&1
            rc=$?
        fi
        [ "$rc" = 0 ] || exit "$rc"
        cp -f /var/run/nx300m-lut-selection "$D/last-applied-selection" 2>/dev/null || :
        base=$(sed -n 's/.*"region":\([0-9][0-9]*\).*/\1/p' "$D/marker-loader.json" | head -n 1)
        start=$(awk '{print $22}' "/proc/$pid/stat" 2>/dev/null)
        size=$(stat -c %s "$BLOB" 2>/dev/null)
        [ -n "$base" ] && [ -n "$start" ] && [ -n "$size" ] || exit 5
        printf '%s %s %s %s %s\n' "$pid" "$start" "$R" "$base" "$size" > "$MARK"
        sync
        exit 0
        ;;
    restore)
        # The engine writes an invalid/off selection before calling restore.
        # The resident hook treats that as active=0 (stock passthrough), so do
        # not unload the RAM image here: unloading trips the stock LUT-chain
        # validation and makes the next apply unrecoverable in the same boot.
        rm -f "$D/last-applied-selection"
        exit 0
        ;;
    status)
        "$LOADER" status --pid "$pid"
        exit $?
        ;;
    *)
        exit 2
        ;;
esac
