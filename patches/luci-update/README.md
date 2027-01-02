# LuCI and libiwinfo update for 270102

`update` replaces nine files of an installed `r0-396cb99-*-270102` with the files
in [root/](root/). It does not flash, reboot or restart Wi-Fi. The commands are in
the [top-level README](../../README.md#updating-luci-without-flashing).

It stops without a change when the firmware is another one or a SHA256 differs.
The original files go to `/root/luci-update-old`. A firmware that was built with
the same changes is left alone.

| Files | Source | License |
| --- | --- | --- |
| `usr/lib/libiwinfo.so.20230701` (compiled for aarch64_cortex-a53) | [iwinfo fddb8642](https://git.openwrt.org/?p=project/iwinfo.git;a=commit;h=fddb86425d7ac61b7366a43236647ab7756768cc), [100-multi_radio.patch](../../package/network/utils/iwinfo/patches/100-multi_radio.patch), [30090](../30090-general-iwinfo-fix-the-average-bitrate.patch). The [package Makefile](../../package/network/utils/iwinfo/Makefile) builds it | GPL-2.0 |
| All others (LuCI, minified JavaScript, compiled Japanese translation) | [LuCI e323cbcf](https://github.com/openwrt/luci/tree/e323cbcfa54eee0b74501d0433ef12847cab7b29) with [30010-feeds.patch](../30010-feeds.patch). Authors in [luci-mlo/](../luci-mlo/) | Apache-2.0 |

The files come from the build that the series describes. Only the LuCI version
differs, so that browsers do not keep the old pages.
