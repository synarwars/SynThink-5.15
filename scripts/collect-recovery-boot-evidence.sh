#!/system/bin/sh
# Read-only recovery boot evidence collector. Run in recovery shell; redirect
# stdout on the host. Does not mount partitions or write to block devices.
echo "=== SynThink recovery boot evidence ==="
echo "Recovery kernel (NOT the failed kernel):"
uname -a
echo "=== pstore ==="
found=0
for f in /sys/fs/pstore/*; do
    [ -f "$f" ] || continue
    found=1
    echo "=== $f ==="
    cat "$f"
    echo
done
[ "$found" = 1 ] || echo "No readable pstore files found."
echo "=== legacy last_kmsg (if available) ==="
if [ -r /proc/last_kmsg ]; then
    cat /proc/last_kmsg
else
    echo "Not available."
fi
echo "=== recovery mount table ==="
cat /proc/mounts
echo "=== end ==="
