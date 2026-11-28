# Building

## Host requirements

| | |
|---|---|
| OS | Ubuntu 22.04 or 24.04 (x86_64) |
| CPU | 8 cores minimum, 16 recommended |
| RAM | 32 GB minimum, 64 GB recommended; add 32 GB swap if below |
| Disk | 500 GB free (source ≈300 GB, output ≈100 GB, ccache ≈50 GB) |
| Java | OpenJDK 17 |

```bash
sudo apt install -y git-core gnupg flex bison build-essential zip curl \
    zlib1g-dev libc6-dev libncurses5-dev lib32z1 libxml2-utils xsltproc \
    unzip fontconfig python3 openjdk-17-jdk ccache rsync

sudo fallocate -l 32G /swapfile && sudo chmod 600 /swapfile
sudo mkswap /swapfile && sudo swapon /swapfile

export USE_CCACHE=1 CCACHE_DIR=$HOME/.ccache CCACHE_MAXSIZE=50G
```

## Sync the ROM

LineageOS 23.x:

```bash
repo init -u https://github.com/LineageOS/android.git -b lineage-23.2 --git-lfs
repo sync -j8 --force-sync --no-clone-bundle --no-tags
```

Project Infinity X (Android 16):

```bash
repo init --no-repo-verify --git-lfs \
    -u https://github.com/ProjectInfinity-X/manifest -b 16 \
    -g default,-mips,-darwin,-notdefault
repo sync -j8 --force-sync --no-clone-bundle --no-tags
```

## Place the device tree

```bash
git clone https://github.com/miyin520/android_device_oppo_ossi.git device/oppo/ossi
```

## Reconstruct the vendor tree

The repository ships no binaries. Point the extractor at a directory containing the stock
partition images:

```bash
cd device/oppo/ossi
./extract-files.sh /path/to/images
```

Expected images: `vendor.img`, `odm.img`, `vendor_dlkm.img`, `odm_dlkm.img` (EROFS or ext4,
sparse or raw). The result is written to `vendor/oppo/ossi/`.

If you do not have a dump, obtain one from a firmware package for `PLM110` and unpack it with
`payload_dumper` or `lpunpack` first. See [BLOBS.md](BLOBS.md).

## Configure

Before the first build, verify the super partition size on the device and update it in
`BoardConfig.mk`:

```bash
adb shell ls -l /dev/block/by-name/super
```

`BOARD_SUPER_PARTITION_SIZE` and `BOARD_OPLUS_DYNAMIC_PARTITIONS_SIZE` must not exceed the
physical partition, or flashing will fail.

## Build

```bash
source build/envsetup.sh
lunch lineage_ossi-userdebug
mka bacon -j$(nproc)
```

For a faster syntax check before a full run:

```bash
mka systemimage -j$(nproc)
```

For Project Infinity X, the product prefix is not `lineage_`. Copy the product makefile and
adjust the inherited common configuration:

```bash
cp lineage_ossi.mk infinity_ossi.mk
sed -i 's|vendor/lineage/config|vendor/infinity/config|' infinity_ossi.mk
# register it in AndroidProducts.mk, then: lunch infinity_ossi-userdebug
```

## Flash

Boot chain images (`boot`, `init_boot`, `vendor_boot`, `dtbo`) are kept from stock during
bring-up; only `super` is replaced.

```bash
fastboot set_active a
fastboot --disable-verity --disable-verification flash vbmeta vbmeta.img
fastboot flash super out/target/product/ossi/super.img
fastboot reboot
```

## Troubleshooting

| Symptom | First thing to check |
|---|---|
| Boot loop with no `adb` | `fastboot getvar all`, confirm the slot and that `vbmeta` was flashed with flags disabled |
| `SELinux: Failed to load policy` | Stale `precompiled_sepolicy` copied from the stock image — it must not be installed |
| Black screen, `adb` alive | `logcat -b all \| grep -i surfaceflinger`, check the composer service started |
| `super.img` rejected | `BOARD_SUPER_PARTITION_SIZE` larger than the physical partition |
| Missing Wi-Fi | `vendor_dlkm` module version differs from the running kernel |
