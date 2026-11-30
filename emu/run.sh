#!/bin/bash
set -x
adb wait-for-device
until [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ]; do sleep 3; done
mkdir -p /tmp/shots
U=$(grep -m1 '^#apk ' emu/steps.txt | cut -d' ' -f2)
case "$U" in
  *.apk|*.zip) D="$U" ;;
  *) D=$(curl -sL "$U" | grep -oE 'https://tmpfiles.org/dl/[^"]*\.(zip|apk)' | head -1) ;;
esac
[ -z "$D" ] && D="$U"
curl -sL -o /tmp/u.apk "$D"
sha256sum /tmp/u.apk
adb install -r /tmp/u.apk > /tmp/shots/pkg.txt 2>&1; adb shell pm list packages | grep basma >> /tmp/shots/pkg.txt; adb shell wm size >> /tmp/shots/pkg.txt
adb shell pm grant eg.basma.basma android.permission.POST_NOTIFICATIONS
adb shell cmd package resolve-activity --brief eg.basma.basma > /tmp/shots/act.txt 2>&1
adb logcat -c
python3 emu/drv.py emu/steps.txt > /tmp/shots/out.txt 2>&1
adb logcat -d -t 3000 | grep -iE 'basma|AndroidRuntime|FATAL|flutter|ActivityManager' | tail -60 | cut -c1-220 > /tmp/shots/logcat.txt
cat /tmp/shots/out.txt
