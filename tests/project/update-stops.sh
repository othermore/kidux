#!/bin/sh
# kidux-update, stopped while a step runs, as a shutdown asked of systemd
# itself stops it (D130): SIGTERM to the script alone (KillMode=mixed); the
# step running ends, no further one starts, and the verdict says the job
# stopped before it was done. apt-get, dpkg and systemd-inhibit are stand-ins
# on the PATH, which write what ran and take their time.
#
#   tests/project/update-stops.sh

set -u

REPO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
SCRIPT="$REPO_ROOT/packages/kidux-daemon/bin/kidux-update"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
mkdir "$WORK/bin"
for program in apt-get dpkg; do
    printf '#!/bin/sh\necho "%s $* started" >> "%s/ran"\nsleep 2\necho "%s $* ended" >> "%s/ran"\n' \
        "$program" "$WORK" "$program" "$WORK" > "$WORK/bin/$program"
done
# systemd-inhibit runs what it is given, as the real one does.
printf '#!/bin/sh\nwhile [ "${1#--}" != "$1" ]; do shift; done\nexec "$@"\n' \
    > "$WORK/bin/systemd-inhibit"
chmod 755 "$WORK/bin/"*

PATH="$WORK/bin:$PATH" KIDUX_UPDATE_STATUS="$WORK/status" KIDUX_REBOOT_REQUIRED="$WORK/none" \
    sh "$SCRIPT" apply &
job=$!
# Into apt-get update, the second step, then the stop.
for _ in $(seq 1 50); do
    grep -q "apt-get .*update started" "$WORK/ran" 2>/dev/null && break
    sleep 0.1
done
kill -TERM "$job"
wait "$job"

failed=0
if ! grep -q "apt-get .*update ended" "$WORK/ran"; then
    echo "FAIL  the step running when the job was stopped did not end" >&2
    failed=1
fi
if grep -q "dist-upgrade" "$WORK/ran"; then
    echo "FAIL  a step started after the job was stopped" >&2
    failed=1
fi
if [ "$(tail -n 1 "$WORK/status")" != "kidux:failed:stopped before it was done" ]; then
    echo "FAIL  the verdict does not say the job stopped" >&2
    failed=1
fi
[ "$failed" -eq 0 ] || { sed 's/^/      /' "$WORK/ran" "$WORK/status" >&2; exit 1; }
echo "PASS  kidux-update, stopped, ends the step it is on, starts no other and says so"
