#!/bin/bash
set -x
adb wait-for-device
until [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ]; do sleep 3; done
curl -sL -o /tmp/u.apk https://github.com/mohamedostafataher-spec/ustamatch-download/releases/download/latest/Ustamatch.apk
sha256sum /tmp/u.apk
adb install -r /tmp/u.apk
adb shell pm grant eg.basma.basma android.permission.POST_NOTIFICATIONS
mkdir -p /tmp/shots
python3 emu/drv.py emu/steps.txt > /tmp/shots/out.txt 2>&1
cat /tmp/shots/out.txt
