# Kernel

## Published sources

OPPO publishes the kernel for this platform as two repositories, both under the branch
`oppo/mt6899_b_16.0.0_k13_turbo`:

| Repository | Contents |
|---|---|
| [`oppo-source/android_kernel_oppo_mt6899`](https://github.com/oppo-source/android_kernel_oppo_mt6899) | Android Common Kernel 6.6 (GKI) tree |
| [`oppo-source/android_kernel_modules_and_devicetree_oppo_mt6899`](https://github.com/oppo-source/android_kernel_modules_and_devicetree_oppo_mt6899) | Device modules, DTS, vendor kernel modules, Kleaf/MGK build glue |

The device tree for `PLM110` is `oplus6899_24069.dts` (the `24069` project ID matches
`ro.separate.soft` in the shipping firmware).

## Layout expected by the MGK build

The modules repository relies on a fixed relative layout:

```
<workspace>/
├── kernel-6.6/     clone of android_kernel_oppo_mt6899
├── kernel/         the `kernel/` directory of the modules repository
└── vendor/         the `vendor/` directory of the modules repository
```

`kernel/kernel-6.6` is a symlink to `../kernel-6.6`, and `kernel/WORKSPACE` references
`../vendor/mediatek`, so the layout above is mandatory.

## Building

```bash
cd kernel
export PROJECT=mgk_64_k66 MODE=user OUT_DIR=$PWD/out
./kernel_device_modules-6.6/build.sh
```

Products land in `out/dist`: `Image`, `vmlinux`, per-device `dtb`, and the module set for
`vendor_dlkm`. The build requires a JDK, roughly 60–80 GB of disk and 16 GB of RAM; Bazel
fetches the Clang prebuilt on first run.

## Version mismatch — read this

| | Version |
|---|---|
| Shipping kernel (`ro.build.kernel.id`) | **6.6.118** |
| Published source (`Makefile`) | **6.6.89** |

The 368 modules in the stock `vendor_dlkm` are built against 6.6.118. A kernel built from the
published sources has a different KMI, so mixing the two produces `Unknown symbol` failures at
boot. Either rebuild `vendor_dlkm` together with the kernel and flash both, or keep the stock
boot chain until OPPO publishes a matching revision.

## Integration with the ROM build

The MTK build system is Kleaf/Bazel, which does not plug into the legacy
`TARGET_KERNEL_SOURCE` flow. Build the kernel separately and consume the artefacts as
prebuilts:

```make
# BoardConfig.mk
TARGET_PREBUILT_KERNEL      := $(DEVICE_PATH)/prebuilt/Image
BOARD_PREBUILT_DTBIMAGE_DIR := $(DEVICE_PATH)/prebuilt/dtb
BOARD_PREBUILT_DTBOIMAGE    := $(DEVICE_PATH)/prebuilt/dtbo.img
```
