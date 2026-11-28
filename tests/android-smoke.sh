#!/usr/bin/env bash
set -euo pipefail
adb install -r -g app/build/outputs/apk/debug/app-debug.apk
adb install -r app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk
adb shell am instrument -w -r com.radiscale.app.test/com.radiscale.app.EngineSmokeInstrumentation | tee /tmp/radiscale-smoke.log
grep -q RADISCALE_SMOKE_OK /tmp/radiscale-smoke.log
grep -q RADISCALE_CHOICES_OK /tmp/radiscale-smoke.log
grep -q 'INSTRUMENTATION_CODE: -1' /tmp/radiscale-smoke.log
