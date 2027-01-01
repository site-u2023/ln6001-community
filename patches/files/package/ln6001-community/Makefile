# SPDX-License-Identifier: GPL-2.0-only
include $(TOPDIR)/rules.mk

PKG_NAME:=ln6001-community
PKG_VERSION:=0.1.0
PKG_RELEASE:=39
PKG_LICENSE:=GPL-2.0-only
PKG_FILE_DEPENDS:=$(CURDIR)/files $(CURDIR)/src

include $(INCLUDE_DIR)/package.mk

define Package/ln6001-community
  SECTION:=base
  CATEGORY:=Base system
  TITLE:=LN6001 Community board services
  DEPENDS:=@TARGET_qualcommbe_ipq95xx_DEVICE_linksys_ln6001 +ip-full +jsonfilter +uci +ubus +iw +kmod-leds-pwm +kmod-gpio-button-hotplug +uboot-envtools +zoneinfo-asia +libopenssl +bluez-libs +bluetooth-uart +bluez-daemon +wpa-cli +hostapd-utils +wireguard-tools +kmod-vxlan +kmod-veth
endef

define Package/ln6001-community/config
	config LN6001_SURICATA_APKS
		bool "Include the pinned Suricata APKs"
		default n
endef

define Package/ln6001-community/conffiles
/etc/config/ln6001-offload
endef

define Build/Compile
	$(TARGET_CC) $(TARGET_CFLAGS) $(TARGET_CPPFLAGS) -o $(PKG_BUILD_DIR)/mesh-profile $(PKG_BUILD_DIR)/profile.c $(TARGET_LDFLAGS) -lssl -lcrypto
	$(TARGET_CC) $(TARGET_CFLAGS) $(TARGET_CPPFLAGS) -o $(PKG_BUILD_DIR)/mesh-ble $(PKG_BUILD_DIR)/ble.c $(TARGET_LDFLAGS) -lcrypto
endef

define Package/ln6001-community/install
	$(CP) ./files/. $(1)/
	# uhttpd requires public read permission on static assets, even with a private source umask.
	find $(1)/www -type d -exec chmod 0755 {} +
	find $(1)/www -type f -exec chmod 0644 {} +
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/mesh-profile $(1)/usr/libexec/ln6001-profile
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/mesh-ble $(1)/usr/libexec/ln6001-ble
endef

$(eval $(call BuildPackage,ln6001-community))
