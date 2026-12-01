#!/bin/bash
set -x
adb wait-for-device
until [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ]; do sleep 3; done
adb shell wm size 1080x2400
adb emu geo fix 31.2569 29.9602 || true
mkdir -p /tmp/shots
grep '^#apk ' emu/steps.txt | cut -d' ' -f2 > /tmp/urls.txt
i=0; while read -r u; do i=$((i+1)); curl -sL -o /tmp/part$i "$u"; done < /tmp/urls.txt
cat /tmp/part* > /tmp/u.apk
A=/tmp/u.apk
sha256sum $A
adb install -r $A > /tmp/shots/pkg.txt 2>&1; adb shell pm list packages | grep basma >> /tmp/shots/pkg.txt; adb shell wm size >> /tmp/shots/pkg.txt
adb shell pm grant eg.basma.basma android.permission.POST_NOTIFICATIONS
adb shell cmd package resolve-activity --brief eg.basma.basma > /tmp/shots/act.txt 2>&1
adb logcat -c
python3 emu/drv.py emu/steps.txt > /tmp/shots/out.txt 2>&1
adb logcat -d -t 3000 | grep -iE 'basma|AndroidRuntime|FATAL|flutter|ActivityManager' | tail -60 | cut -c1-220 > /tmp/shots/logcat.txt
cat /tmp/shots/out.txt
