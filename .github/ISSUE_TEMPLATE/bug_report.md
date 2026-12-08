---
name: Bug report
about: Report something that isn't working in DeltaCat.
title: ''
assignees: ''
labels: bug
---

<!--
DeltaCat is a Telegram-style UI on top of the Delta Chat core.

Please fill out as much of this form as you can (leaving out what is not
applicable is ok). Before posting, remove private data (email addresses,
message contents, keys) from logs.
-->

- DeltaCat version / commit:
- Android version:
- Device:
- Telegram UI or Delta Chat backend issue:
- Expected behavior:
- Actual behavior:
- Steps to reproduce:
- Screenshots:

## Logs

```
adb logcat -d -v time | findstr /i "TGDELTA DeltaChat AndroidRuntime"
```

<!--
Paste relevant log lines here. Startup crashes usually appear as
AndroidRuntime FATAL EXCEPTION with an org.telegram.* stack trace.
-->
