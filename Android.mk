#
# PBRP Android.mk for Xiaomi zircon
# This project is maintained by GitHub user NixzKyu
#
# Copyright (C) 2026 PitchBlack Recovery Project - zircon (NixzKyu)
# SPDX-License-Identifier: Apache-2.0
#

LOCAL_PATH := $(call my-dir)

ifeq ($(TARGET_DEVICE),zircon)
include $(call all-subdir-makefiles,$(LOCAL_PATH))
endif
