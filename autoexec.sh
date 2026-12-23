#!/bin/sh
D=/mnt/mmc/nx300m-port
R=/mnt/mmc/nx300m-mod
BASE=/tmp/nx300m-mfw
RT=$BASE/runtime
mkdir -p "$D" "$R/logs" "$RT/bin" "$RT/lib" "$BASE/state" "$R/.state" 2>/dev/null
exec >>"$D/boot_restore.log" 2>&1
echo "=== $(date -u '+%Y-%m-%dT%H:%M:%SZ') ==="
echo "autoexec ok" > /mnt/mmc/autoexec-ran.txt
echo "boot run (no boot-id guard)"
cp "$R/lut-load-marker.sh" "$RT/lut-load.sh" || exit 1
cp "$R/smartfilter-preview-s2.sh" "$RT/smartfilter-preview.sh" || exit 1
cp "$R/bin/lut_live_loader.arm" "$RT/bin/" || exit 1
cp "$R/lib/lut_ram_blob.bin" "$RT/lib/" || exit 1
cp "$R/bin/lut_engine_213.arm" "$RT/bin/lut_engine.arm" || exit 1
chmod 700 "$RT/lut-load.sh" "$RT/smartfilter-preview.sh" "$RT/bin/lut_live_loader.arm" "$RT/bin/lut_engine.arm"
for f in mfw-panel-actions.sh common.sh camera_control.sh hotspot.sh telnet_toggle.sh preview-softstop.sh logs-export.sh; do
    cp "$R/$f" "$RT/$f" || echo "stage missing $f"
done
chmod 700 "$RT/mfw-panel-actions.sh" "$RT/common.sh" "$RT/camera_control.sh" "$RT/hotspot.sh" "$RT/telnet_toggle.sh" "$RT/preview-softstop.sh" "$RT/logs-export.sh"
cp "$R/bin/busybox.arm" "$RT/bin/" 2>/dev/null || echo "no busybox"
cp "$R/bin/telnet_login.arm" "$RT/bin/" 2>/dev/null || echo "no telnet_login"
printf '1\n' > "$R/.state/lut-preview"
printf 'smartfilter\n' > /var/run/nx300m-preview-backend
export LD_LIBRARY_PATH=/usr/lib:/lib
ID=$(stat -c '%d:%i' "$R" 2>/dev/null)
export NX300M_MOD_ROOT="$R" NX300M_MOD_SOURCE_ROOT="$R" NX300M_MOD_SOURCE_ID="$ID"
export NX300M_MFW_RAM_BASE="$BASE" NX_STATE_DIR="$BASE/state"
export NX_FN_KEY_LOG="$R/logs/fn-key.log"
export NX_REMOTE_PANEL_SHORTCUT=1 NX_REMOTE_PANEL_KEY=custom
export DISPLAY=:0
pid=
for p in /proc/[0-9]*; do c=$(cat "$p/comm" 2>/dev/null) || continue; case "$c" in di-camera-app*) pid=${p#/proc/};; esac; done
i=0
while [ "$i" -lt 90 ]; do
    vs=0; ud=0
    for t in /proc/$pid/task/*/comm; do c=$(cat "$t" 2>/dev/null) || continue; case "$c" in videosrc) vs=$((vs+1));; udd_intr_handle) ud=$((ud+1));; esac; done
    [ "$vs" -ge 1 ] && [ "$ud" -ge 2 ] && break
    i=$((i+1)); sleep 1
done
echo "liveview_ready pid=$pid i=$i vs=$vs ud=$ud"
key=
choice=$("$RT/bin/lut_engine.arm" choice-status 2>&1)
echo "choice_status=$choice"
key=$(printf '%s' "$choice" | sed -n 's#.*looks/\([^/]*\)/table.*#\1#p' | head -n 1)
echo "restore_key=$key"
if [ -n "$key" ] && [ -r "$R/looks/$key/table.d4lut" ]; then
    "$RT/bin/lut_engine.arm" apply "$key" > "$D/boot_apply_out.txt" 2>&1 &
    ap=$!
    wi=0
    while kill -0 "$ap" 2>/dev/null && [ "$wi" -lt 60 ]; do wi=$((wi+1)); sleep 1; done
    kill -0 "$ap" 2>/dev/null && kill -9 "$ap" 2>/dev/null
    wait "$ap" 2>/dev/null
    echo "apply_wait_s=$wi"
    echo "boot_apply_rc=$?"
    cat "$D/boot_apply_out.txt" 2>/dev/null
else
    echo "no persisted look"
fi
echo "--- start daemon ---"
# kill old nx-remote-controller instances so exactly one owns the Fn input device
for p in /proc/[0-9]*; do c=$(cat "$p/comm" 2>/dev/null) || continue; case "$c" in nx-remote-controller*) echo "kill old daemon ${p#/proc/}"; kill -9 "${p#/proc/}" 2>/dev/null;; esac; done
sleep 1
"$R/bin/nx-remote-controller.arm" &
echo "daemon_pid=$!"
sleep 2
( "$R/bin/custom_tap.arm" ) >>"$D/custom_tap.log" 2>&1 &
echo "custom_tap_pid=$!"
sleep 2


sync
exit 0