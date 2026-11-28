# Security policy

## Scope

This repository contains board configuration, scripts and documentation. It ships no binaries
and no executable code that runs on the device beyond shell and Python helpers invoked by the
maintainer.

## Reporting

For issues that could put a device at risk — for example a mount table entry that would write
to a protected partition, or an extraction step that could silently corrupt a firmware image —
report them privately rather than in a public issue:

* Open a [security advisory](https://github.com/miyin520/android_device_oppo_ossi/security/advisories/new), or
* Contact the maintainer through the address in the commit history.

Please include the affected file, the impact, and a minimal reproduction if one exists.
Ordinary build failures and bring-up problems belong in the issue tracker, not here.

## Out of scope

* Bootloader unlocking, rooting, or any procedure that defeats a device's verified boot.
* Bugs in OPPO, MediaTek or ROM code that this repository merely references.
* Requests for proprietary binaries.
