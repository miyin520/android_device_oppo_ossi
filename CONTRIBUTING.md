# Contributing

Thanks for taking the time to improve this device tree. This project follows the conventions
of the Linux kernel and the LineageOS device-tree ecosystem where they overlap.

## Before you start

* Read [docs/STATUS.md](docs/STATUS.md). If a component is listed as *not working*, a patch
  that moves it forward is more valuable than another report that it is broken.
* Search existing issues. Duplicate reports are closed without discussion.
* For anything larger than a one-line fix, open an issue first so the approach can be agreed
  on before you spend time on it.

## Commit messages

Kernel style: a short imperative subject line, no trailing period, 72 columns maximum.

```
component: short description

Longer explanation of what changes and why. Wrap at 72 columns.
Reference the issue where relevant: "Fixes #12".

Signed-off-by: Your Name <you@example.com>
```

Common prefixes: `ossi:`, `sepolicy:`, `config:`, `tools:`, `docs:`.

## Sign-off (required)

Every commit must carry a `Signed-off-by` line certifying the
[Developer Certificate of Origin](https://developercertificate.org/). Add it with:

```bash
git commit -s
```

Commits without a sign-off are rejected.

## What we can merge

* Board configuration, partition and filesystem corrections backed by evidence from a stock
  dump (`getprop`, `fstab`, image headers).
* SELinux policy that removes a `permissive` domain or fixes an `avc: denied` that is
  reproducible on hardware.
* Extractor improvements that keep the output deterministic.
* Documentation fixes.

## What we cannot merge

* Proprietary binaries, firmware blobs, or dumps of any partition.
* Patches whose only justification is "it boots for me" without a log or a measurable effect.
* Changes that hard-code values for a different device or codename. Open a separate tree, or
  send a `mt6899-common` refactor first.

## Testing

State what you tested and how. A useful report contains:

* The ROM and its revision (`getprop ro.build.display.id`, `ro.build.version.incremental`).
* The kernel build (`uname -a`).
* `dmesg` and `logcat` excerpts around the failure.
* For policy changes: the `avc: denied` lines before and after.

## Code style

* Makefiles: tabs for recipes, two-space alignment for variable assignments, keep existing
  sections grouped.
* Python: PEP 8, no third-party dependencies, Python 3.8 compatible.
* Shell: `#!/bin/bash`, `set -e`, quote expansions.
