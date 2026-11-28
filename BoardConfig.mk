# SPDX-License-Identifier: Apache-2.0
#
# OPPO K13 Turbo (PLM110 / ossi) — mt6899
# 由固件实测值生成；标 TODO 的项必须按实机核对后再刷
#
DEVICE_PATH := device/oppo/ossi

# ---------- 架构 ----------
TARGET_ARCH                 := arm64
TARGET_ARCH_VARIANT         := armv8-2a
TARGET_CPU_ABI              := arm64-v8a
TARGET_CPU_ABI2             :=
TARGET_CPU_VARIANT          := generic
TARGET_CPU_VARIANT_RUNTIME  := generic
TARGET_2ND_ARCH             := arm
TARGET_2ND_ARCH_VARIANT     := armv8-2a
TARGET_2ND_CPU_ABI          := armeabi-v7a
TARGET_2ND_CPU_ABI2         := armeabi
TARGET_2ND_CPU_VARIANT      := generic
TARGET_2ND_CPU_VARIANT_RUNTIME := generic
TARGET_USES_64_BIT_BINDER   := true
TARGET_SUPPORTS_64_BIT_APPS := true
TARGET_SUPPORTS_32_BIT_APPS := true      # vendor 里有 691 个 32 位库，别关

# ---------- 平台 ----------
TARGET_BOARD_PLATFORM       := mt6899
TARGET_BOOTLOADER_BOARD_NAME := mt6899
TARGET_NO_BOOTLOADER        := true
TARGET_NO_RADIOIMAGE        := true

# ---------- 内核 / boot ----------
# 第一阶段：boot / init_boot / vendor_boot / dtbo 全部沿用原厂（你已经验证 GSI 能开机）
# 想换成上一轮那两个仓库自编的内核时，取消下面三行注释并把产物丢进 prebuilt/
# TARGET_PREBUILT_KERNEL      := $(DEVICE_PATH)/prebuilt/Image
# BOARD_PREBUILT_DTBIMAGE_DIR := $(DEVICE_PATH)/prebuilt/dtb
# BOARD_PREBUILT_DTBOIMAGE    := $(DEVICE_PATH)/prebuilt/dtbo.img
BOARD_BOOT_HEADER_VERSION   := 4
BOARD_KERNEL_PAGESIZE       := 4096
BOARD_MKBOOTIMG_ARGS        += --header_version $(BOARD_BOOT_HEADER_VERSION)

# ---------- A/B + 动态分区（fstab 里全是 slotselect + logical） ----------
AB_OTA_UPDATER              := true
BOARD_USES_METADATA_PARTITION := true
BOARD_USES_VENDOR_DLKMIMAGE := true
BOARD_USES_ODM_DLKMIMAGE    := true

BOARD_SUPER_PARTITION_SIZE  := 8589934592          # TODO: adb shell ls -l /dev/block/by-name/super
BOARD_SUPER_PARTITION_GROUPS := oplus_dynamic_partitions
BOARD_OPLUS_DYNAMIC_PARTITIONS_SIZE := 8585740288  # SUPER - 4MiB
# my_* 那 10 个 OPPO 自有分区不进 ROM（fstab 里都带 nofail，缺了照常开机）
BOARD_OPLUS_DYNAMIC_PARTITIONS_PARTITION_LIST := \
    system system_ext product vendor odm vendor_dlkm odm_dlkm

# ---------- 分区大小（除 super 外都取自原厂镜像文件实际大小） ----------
BOARD_SYSTEMIMAGE_PARTITION_SIZE        := 4294967296   # TODO 没有 system.img，先给 4GiB
BOARD_SYSTEM_EXTIMAGE_PARTITION_SIZE    := 1073741824   # TODO
BOARD_PRODUCTIMAGE_PARTITION_SIZE       := 2147483648   # TODO
BOARD_VENDORIMAGE_PARTITION_SIZE        := 889192448    # 原厂 888848384
BOARD_ODMIMAGE_PARTITION_SIZE           := 1639710720   # 原厂 1639071744
BOARD_VENDOR_DLKMIMAGE_PARTITION_SIZE   := 30408704     # 原厂 26271744
BOARD_ODM_DLKMIMAGE_PARTITION_SIZE      := 1048576      # 原厂 348160

# ---------- 文件系统 ----------
TARGET_USERIMAGES_USE_EXT4      := true
TARGET_USERIMAGES_USE_F2FS      := true
TARGET_USES_MKE2FS              := true
BOARD_USERDATAIMAGE_FILE_SYSTEM_TYPE    := f2fs
BOARD_SYSTEMIMAGE_FILE_SYSTEM_TYPE      := ext4
BOARD_SYSTEM_EXTIMAGE_FILE_SYSTEM_TYPE  := ext4
BOARD_PRODUCTIMAGE_FILE_SYSTEM_TYPE     := ext4
BOARD_VENDORIMAGE_FILE_SYSTEM_TYPE      := ext4
BOARD_ODMIMAGE_FILE_SYSTEM_TYPE         := ext4
BOARD_VENDOR_DLKMIMAGE_FILE_SYSTEM_TYPE := ext4
BOARD_ODM_DLKMIMAGE_FILE_SYSTEM_TYPE    := ext4
# 原厂是 erofs，但 fstab 保留了 ext4 条目，出 ext4 镜像能直接挂

# ---------- AVB（解锁状态下关掉，刷机时用 --disable-verity --disable-verification） ----------
BOARD_AVB_ENABLE := false

# ---------- sepolicy / 权限 ----------
BOARD_VENDOR_SEPOLICY_DIRS += $(DEVICE_PATH)/sepolicy/vendor
TARGET_FS_CONFIG_GEN       := $(DEVICE_PATH)/config.fs

# ---------- 其他 ----------
TARGET_RECOVERY_PIXEL_FORMAT := RGBX_8888
BOARD_FLASH_BLOCK_SIZE       := 131072
