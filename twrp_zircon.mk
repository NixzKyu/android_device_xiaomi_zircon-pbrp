#
# TWRP product makefile for Xiaomi zircon
# This project is maintained by GitHub user NixzKyu
#
# Copyright (C) 2026 NixzKyu
# SPDX-License-Identifier: Apache-2.0
#

PRODUCT_RELEASE_NAME := zircon

$(call inherit-product, $(SRC_TARGET_DIR)/product/base.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/virtual_ab_ota/launch_with_vendor_ramdisk.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/emulated_storage.mk)

# Inherit common TWRP product files.
$(call inherit-product, vendor/twrp/config/common.mk)

# Inherit device configuration
$(call inherit-product, device/xiaomi/zircon/device.mk)

## Device identifier. This must come after all inclusions
PRODUCT_DEVICE := zircon
PRODUCT_NAME := twrp_zircon
PRODUCT_BRAND := Redmi
PRODUCT_MODEL := 23090RA98G
PRODUCT_MANUFACTURER := Xiaomi
BOARD_VENDOR := xiaomi
TARGET_VENDOR := xiaomi

# Vendor boot recovery indicator
PRODUCT_PROPERTY_OVERRIDES += \
    ro.twrp.vendor_boot=true
