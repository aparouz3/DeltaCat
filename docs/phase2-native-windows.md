# Native core on Windows — the toolchain recipe

**Date**: 2026-12-04
**Branch**: feat/phase2-vendor-tgui

`build-core.ps1` builds `deltachat_ffi` (Rust, `aarch64-linux-android`) →
`libdeltachat.a` → `ndk-build` → `libnative-utils.so` → `assembleFossDebug`.
This doc records *why* each piece exists; every workaround below was hit as a
real failure, not anticipated.

## Prerequisites

| Component | Value |
|-----------|-------|
| Rust | `1.91.1-x86_64-pc-windows-gnu` + `aarch64-linux-android` target |
| GCC (host) | w64devkit at `%TEMP%\w64devkit\w64devkit` — links host build scripts (no MSVC; UAC blocked it) |
| Perl | `C:\perl-git` → junction to Git-for-Windows `usr\bin` (cygwin perl) |
| Perl gaps | `C:\perl-fixlib` on `PERL5LIB` — modules Git stripped, audited so no core XS shadows remain |
| NDK | `27.0.12077973` |
| Wrappers | `C:\ndkwrap\{sh,ar}.exe` (source `sh.c`, `ar.c`), `{clang,ranlib}.cmd` |
| Target dir | `C:\deltachat-build` — **no spaces**, openssl's make breaks on them |

## Failure chain (each one found by running it)

### 1. Native Win32 perl rejected by openssl's Configure

`unix-checker.pm` does `rel2abs('.')` and requires the result to contain `/`.
Strawberry perl produces `C:\...` → rejected. Fix: use Git's cygwin perl.

`PERL`/`OPENSSL_SRC_PERL` must be **forward-slash** (`C:/perl-git/perl.exe`):
make recipes pass `$(PERL)` through `sh`, which eats backslashes.

### 2. Git's perl is missing modules

`Pod::Usage`, `File::Temp` and ~130 others are stripped from Git-for-Windows'
perl. `PERL5LIB=/c/perl-fixlib` supplies them. fixlib was audited by an
automated load test: a module present in *both* fixlib and Git perl is a
shadow — deleted (an XS/PP mismatch there crashes `File::Temp`).

### 3. `sh -c` corrupts openssl's quoted recipes

GNU make builds `sh -c "<recipe>"` as a Windows command line. The
`CC="$(CC)" ... -DFOO="\"bar\""` quoting does not survive that round-trip
(`unexpected EOF while looking for matching '"'`). The raw recipe parses fine
file-mode, and both w64devkit dash and cygwin sh fail identically under make —
so the fault is make's argv layer, not the shell.

**Fix**: `C:\ndkwrap\sh.exe` (from `sh.c`), selected via `$env:SHELL`.
It writes the `-c` string to a PID-unique file and runs Git's cygwin sh on it.
Cygwin sh shares its layer with cygwin perl and execs the NDK `.cmd` wrappers
correctly. GNU make ignores `.cmd` values for `SHELL` — it needs a real exe.

Diagnosis aid: `drv.pl` (perl LIST-mode spawn, no shell) generated
`aesv8-armx.S` perfectly, which isolated the fault to the win32 fork/exec arg
rebuilding. Bisect: short-arg recipes pass, the full 43-arg recipe fails.

### 4. `PERL5LIB` mangled in the `$(MAKE)` sub-make

`build_libs` runs `$(MAKE) depend && $(MAKE) _build_libs`. The msys runtime
converts POSIX-style env values (`/c/perl-fixlib` → `C:/perl-fixlib`) when
spawning a *native* child, and perl then splits `PERL5LIB` on `:` →
`@INC` gets `C` and `/perl-fixlib` → `Can't locate Pod/Usage.pm`.

Direct `make depend` works (sh→perl is msys→msys, no conversion); only the
sub-make hop crosses to a native child.

**Fix**: `PERL5OPT=-I/c/perl-fixlib`. perl parses `-I` itself, the value
doesn't start with `/` so msys leaves it alone, and `-I` accepts both path
forms. `PERL5LIB` is kept for direct invocations.

### 5. `ar.cmd` hits cmd.exe's 8191-char limit

`providers/libdefault.a`'s recipe is **8,714 chars** (`libssl.a` at 2,926
passed, so this only bites on the big archives). `ar.cmd` is a batch file →
`cmd.exe` → "The command line is too long."

**Fix**: `C:\ndkwrap\ar.exe` (from `ar.c`), a native wrapper that writes all
args to a response file and runs `llvm-ar @<file>` — the only command line it
builds is `"llvm-ar.exe" "@rsp"`. Verified `llvm-ar` accepts `@file` and that
members are complete (not silently partial). Note `libcrypto.a`'s recipe is far
larger still, so a plain native passthrough (32,767 CreateProcess limit) would
also have failed eventually.

## Result

```
make build_libs -j4 AR=C:/ndkwrap/ar.exe   →  MAKE EXIT: 0
libcrypto.a 11.73 MB   libssl.a 2.17 MB   libdefault.a 2.09 MB
libcommon.a 0.13 MB    liblegacy.a 0.15 MB
```

## Build-only ABI

`jni/Application.mk` lists four ABIs; `build-core.ps1` passes
`APP_ABI=arm64-v8a` on the ndk-build command line, which overrides it — only
the attached device's ABI is built.
