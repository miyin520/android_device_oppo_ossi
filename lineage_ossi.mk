# SPDX-License-Identifier: Apache-2.0
$(call inherit-product, device/oppo/ossi/device.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base_telephony.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/emulated_storage.mk)

PRODUCT_NAME   := lineage_ossi
PRODUCT_DEVICE := ossi
PRODUCT_BRAND  := OPPO
PRODUCT_MODEL  := PLM110
PRODUCT_MANUFACTURER := OPPO

$(call inherit-product-if-exists, vendor/lineage/config/common_full_phone.mk)

# 换 Project Infinity X 时把这行换成他们的 common
# $(call inherit-product-if-exists, vendor/infinity/config/common_full_phone.mk)
