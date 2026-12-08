# DeltaCat documentation

Start with the documents marked **read first**. The phase reports are kept as
measured build history; they are not user documentation.

## Read first

| Document | What it answers |
|----------|-----------------|
| [`../README.md`](../README.md) | What DeltaCat is, verified state, build entry points |
| [`architecture.md`](architecture.md) | How the Telegram UI and Delta Chat core are connected; guard policy; known startup gaps |
| [`features.md`](features.md) | Screen-by-screen feature map and acceptance criteria |
| [`../THIRD_PARTY.md`](../THIRD_PARTY.md) | Vendored Telegram code, licenses, distribution warning |

## Build

| Document | Scope |
|----------|-------|
| [`../BUILDING.md`](../BUILDING.md) | Upstream build instructions that still apply |
| [`phase2-native-windows.md`](phase2-native-windows.md) | Native Windows toolchain for the Rust core and NDK |
| [`phase2-build.md`](phase2-build.md) | Build notes from the vendoring phase |

## Vendor work (history)

| Document | Scope |
|----------|-------|
| [`phase2-closure.md`](phase2-closure.md) | Import-closure measurements for the Telegram tree |
| [`phase2-dependencies.md`](phase2-dependencies.md) | Dependency choices and `compileOnly` strategy |
| [`phase2-delete-cascade.md`](phase2-delete-cascade.md) | Why packages could not simply be deleted |
| [`phase2-green.md`](phase2-green.md) | Path to a green `:tgui` compile and the leakage audit |
| [`phase2-a3.md`](phase2-a3.md) | Narrow-seed alternative |
| [`recon.md`](recon.md) | Initial reconnaissance and scope estimates |

## Verification

```bash
python tools/dex_class_check.py <apk>
```

The script reports class counts per package prefix. A valid DeltaCat APK has
zero classes in the forbidden prefixes listed in the root README and no
`libtmessages` shared library.
