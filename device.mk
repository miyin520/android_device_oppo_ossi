# SPDX-License-Identifier: Apache-2.0
#
# OPPO K13 Turbo (PLM110 / ossi)
#
LOCAL_PATH := device/oppo/ossi

# 闭源 blob（上一轮提取出来的 vendor/oppo/ossi）
$(call inherit-product, vendor/oppo/ossi/ossi-vendor.mk)

# ---------- fstab / init ----------
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/fstab.mt6899:$(TARGET_COPY_OUT_VENDOR)/etc/fstab.mt6899 \
    $(LOCAL_PATH)/init/init.ossi.rc:$(TARGET_COPY_OUT_VENDOR)/etc/init/init.ossi.rc \
    $(LOCAL_PATH)/init/init.ossi.usb.rc:$(TARGET_COPY_OUT_VENDOR)/etc/init/init.ossi.usb.rc

# ---------- 属性 ----------
PRODUCT_SHIPPING_API_LEVEL := 35
PRODUCT_CHARACTERISTICS    := default

PRODUCT_PROPERTY_OVERRIDES += \
    ro.vendor.build.security_patch=2025-09-05 \
    ro.hardware.keystore=trustonic \
    ro.hardware.gatekeeper=trustonic \
    ro.hardware.gnss=mediatek \
    ro.hardware.vibrator=aw8697 \
    ro.hardware.touch=oplus \
    ro.hardware.sensors=mediatek \
    ro.opengles.version=196610 \
    debug.stagefright.omx_default_rank=0 \
    persist.sys.zram_enabled=1

# ---------- 机型 ----------
PRODUCT_DEVICE := ossi
PRODUCT_NAME   := lineage_ossi
PRODUCT_BRAND  := OPPO
PRODUCT_MODEL  := PLM110
PRODUCT_MANUFACTURER := OPPO
