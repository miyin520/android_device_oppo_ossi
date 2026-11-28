# Changelog

All notable changes to this device tree are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

* `extract-files.sh` no longer defaults to a machine-specific firmware path; the image
  directory is now a required argument with a usage message.
* `tools/extract_blobs.py`: the unpack cache defaults to `$TMPDIR/extract-blobs-cache`
  instead of a hard-coded path, so a first run works on any host.

### Added

* `generated/`: reference copies of the build fragments produced by the extractor
  (`ossi-vendor.mk`, `Android.mk`, `proprietary-files.txt`).
* Project files: `AUTHORS`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `.gitattributes`,
  issue templates.

## [0.1.0] — 2026-11-28

Initial public snapshot. Bring-up state, not boot-verified on hardware.

### Added

* Board configuration for the OPPO K13 Turbo (`PLM110` / `ossi`, MediaTek MT6899):
  A/B slots, dynamic partitions, per-partition sizes measured from stock images.
* `fstab.mt6899` recovered from the stock `vendor_boot` image, with AVB descriptors removed
  for use with an unlocked bootloader.
* SELinux policy skeleton (`hal_ossi_default` permissive domain) plus file, property,
  service and hwservice context stubs.
* `tools/extract_blobs.py`: EROFS-aware extractor that unpacks `vendor`, `odm`,
  `vendor_dlkm` and `odm_dlkm`, preserves symlinks, performs ELF `DT_NEEDED` reachability
  analysis, and emits build-system fragments.
* `proprietary-files.txt` (8,608 entries) and `symlinks.txt` (927 entries) describing the
  stock vendor tree.
* `hal-inventory.txt`: VINTF HAL inventory of the stock vendor image.
* Documentation: build guide, blob pipeline, status matrix, kernel notes.

### Known limitations

* The ROM has not been verified to boot on hardware.
* Camera, fingerprint and face unlock are non-functional.
* Kernel sources published by OPPO (6.6.89) do not match the shipping `vendor_dlkm`
  modules (6.6.118); see [docs/KERNEL.md](docs/KERNEL.md).
