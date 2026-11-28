# OPPO K13 Turbo (PLM110 / ossi) — Device Tree

An open device tree for the **OPPO K13 Turbo** (`PLM110`, codename **`ossi`**), a MediaTek
**MT6899** platform device shipped with ColorOS 15 (Android 15).

The tree is written for AOSP-derived distributions — LineageOS 23.x and Project Infinity X
are the primary targets — and is intended to be usable by anyone who owns the device and has
unlocked their bootloader. It ships **no proprietary binaries**: the closed-source vendor
components are reconstructed on the user's own machine from a stock firmware dump, using the
extraction tooling and file manifest included here.

> **Project state: bring-up (pre-alpha).** The board configuration, partition layout and
> vendor-blob pipeline are complete and validated against a stock firmware dump. A full ROM
> has not yet been verified to boot on hardware. See [docs/STATUS.md](docs/STATUS.md) for the
> component-by-component matrix before you invest time in a build.

---

## Device

| | |
|---|---|
| Marketing name | OPPO K13 Turbo |
| Model | `PLM110` |
| Codename | `ossi` |
| Internal project ID | `24069` |
| SoC | MediaTek MT6899 (arm64, 64-bit userspace) |
| Shipping software | ColorOS 15 / Android 15 (`AP3A.240617.008`) |
| Stock kernel | 6.6.118 (GKI, Kleaf/MGK build) |
| Partition scheme | A/B, dynamic partitions (`super`), EROFS on stock |
| Boot chain | `boot` + `init_boot` + `vendor_boot` (header v4) + `dtbo` |

## Status

| Component | State | Notes |
|---|---|---|
| Board configuration / partition layout | ✅ complete | Recovered from the stock `vendor_boot` fstab |
| Vendor blob extraction | ✅ complete | 8,629 files / 4.36 GiB from `vendor`, `odm`, `vendor_dlkm`, `odm_dlkm` |
| SELinux policy | ⚠️ skeleton | Permissive bring-up domain; per-daemon policy still to be written |
| Display / SurfaceFlinger | ⚠️ untested | Requires MTK `composer_ext` and PQ configuration |
| Audio | ⚠️ untested | AIDL `audio.core` v2 |
| Wi-Fi / Bluetooth | ⚠️ untested | Module versions must match the running kernel |
| Camera | ❌ not working | Depends on the proprietary MTK camera stack |
| Fingerprint / face unlock | ❌ not working | OPPO biometric HALs need dedicated policy |
| Fast charging / NFC / RIL | ⚠️ untested | |

## Repository layout

```
.
├── BoardConfig.mk          Board, partition, filesystem and policy configuration
├── device.mk               Product assembly: overlays, init, properties
├── lineage_ossi.mk         Launch target (rename per ROM, see docs/BUILDING.md)
├── AndroidProducts.mk      Product registration
├── fstab.mt6899            Mount table recovered from the stock vendor_boot image
├── config.fs               File mode/ownership/capability table
├── init/                   Device init scripts
├── sepolicy/vendor/        Vendor SELinux policy sources
├── prebuilt/               Kernel artefacts go here when building from source
├── extract-files.sh        Regenerate the vendor tree from firmware images
├── tools/extract_blobs.py  EROFS-aware blob extractor with ELF dependency analysis
├── proprietary-files.txt   Manifest of every extracted file (8,608 entries)
├── symlinks.txt            Symlink map (927 entries) preserved from the stock images
├── hal-inventory.txt       VINTF HAL inventory of the stock vendor image
└── docs/                   Build, blob and status documentation
```

## Quick start

```bash
# 1. Sync an AOSP-derived tree (≈300 GB)
repo init --no-repo-verify --git-lfs \
    -u https://github.com/ProjectInfinity-X/manifest -b 16 \
    -g default,-mips,-darwin,-notdefault
repo sync -j8 --force-sync --no-clone-bundle --no-tags

# 2. Place this tree
git clone https://github.com/miyin520/android_device_oppo_ossi.git device/oppo/ossi

# 3. Reconstruct the vendor tree from your own firmware dump
./device/oppo/ossi/extract-files.sh /path/to/firmware/images

# 4. Build
source build/envsetup.sh
lunch lineage_ossi-userdebug
mka bacon -j$(nproc)
```

Full instructions, including firmware acquisition and flashing, are in
[docs/BUILDING.md](docs/BUILDING.md).

## Vendor blobs

No proprietary files are distributed in this repository. The `vendor`, `odm`, `vendor_dlkm`
and `odm_dlkm` partitions are unpacked from images you extract from your own device or from a
firmware package, using `tools/extract_blobs.py`. The extractor

* reads EROFS images directly through `fsck.erofs` (no root, no loop devices, no mount),
* preserves the 927 symlinks present in the stock images,
* resolves `DT_NEEDED` across partitions to report which blobs are actually reachable
  (~1,721 of 2,561 ELF objects) and which can be pruned,
* emits `Android.mk`, `ossi-vendor.mk` and `proprietary-files.txt` for the build system.

See [docs/BLOBS.md](docs/BLOBS.md) for the design and the exclusion rules.

## Kernel

The device runs a GKI 6.6 kernel built with MediaTek's Kleaf/MGK tooling. OPPO publishes the
sources as two repositories (kernel plus device modules and devicetree); see
[docs/KERNEL.md](docs/KERNEL.md). Note that a kernel built from the published sources
(6.6.89) is **not** interchangeable with the stock `vendor_dlkm` modules (6.6.118): the two
must be rebuilt and flashed as a set.

## Contributing

Bug reports, bring-up patches and policy fixes are welcome. Please read
[CONTRIBUTING.md](CONTRIBUTING.md) first — commits require a `Signed-off-by` line, in the
style of the Linux kernel.

## License

* Configuration, scripts and documentation: **Apache License 2.0** (`SPDX-License-Identifier: Apache-2.0`).
* The referenced kernel sources are published by OPPO under **GPL-2.0**.
* Proprietary binaries extracted at build time remain the property of their respective
  owners and are not covered by this license.

## Disclaimer

This is an unofficial, community project. It is not affiliated with, endorsed by, or supported
by OPPO, OnePlus, or MediaTek. Flashing custom software voids your warranty, may render the
device unbootable, and can cause data loss. Proceed only if you understand the risk and have a
verified recovery path.

---

## 中文摘要

OPPO K13 Turbo（PLM110，代号 ossi，联发科 MT6899）的开放设备树，面向 LineageOS 23.x、
Project Infinity X 等 AOSP 衍生系统。

仓库**不含任何闭源二进制**：`vendor` / `odm` / `vendor_dlkm` / `odm_dlkm` 四个分区由使用者
从自己的固件镜像中重建，本仓库提供提取工具（`tools/extract_blobs.py`）与完整文件清单
（`proprietary-files.txt`）。

项目目前处于 **bring-up 阶段**：板级配置与 blob 流水线已完成并验证，整机尚未验证可启动，
相机与生物识别因依赖联发科私有栈而暂不可用。详见 [docs/STATUS.md](docs/STATUS.md)。

许可证为 Apache-2.0；引用的内核源码由 OPPO 以 GPL-2.0 发布。本项目与 OPPO、联发科无关，
刷机风险自负。
