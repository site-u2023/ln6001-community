# LN6001 patch series

The base is [OpenWrt 396cb9911d](https://github.com/openwrt/openwrt/commit/396cb9911d3bb5602696c0963861c1ebc3672c72).
The repository retains the existing omission of upstream GitHub automation
and editor settings. Its top-level README describes this workflow and
`.gitignore` excludes the local build directory.

[series](series) lists every Community patch, in order. Each patch file
lives directly in this directory. OpenWrt's pre-existing patches stay in
the upstream tree.

| Operation | Purpose |
| --- | --- |
| `apply` | Edit the pinned source once per file. The groups cover build rules, board setup, upgrades, drivers, Wi-Fi services, MAP-E and DHCP. |
| `copy` | Place an intact patch where the kernel, wireless or feed build expects it. |
| `replace` | Supply the complete replacement for one upstream PPE patch and, in this fork, one generic patch. |

[files/](files/) mirrors new paths, including [Community scripts](files/community/),
[board services](files/package/ln6001-community/) and [network segments and Trusted Devices](files/package/luci-app-ln6001-segments/).
These files are copied without replacing existing source. The generated
README and version files belong to the firmware source distribution.

## Patch numbering

Use five digits followed by a descriptive name. Keep filenames and
[series](series) in ascending order. Leave gaps for new entries.

| Range | Layer | Current patches |
| --- | --- | --- |
| 1xxxx | SDK and device support | 10010 build, 10020 board, 10030 images, 10040 Community A/B and stock recovery |
| 2xxxx | Drivers and wireless stack | 20040 wireless packaging, 20327 Ethernet, 20400 ath12k, 20611 cfg80211, 20957 ath11k. This fork: 20363-20364, 20500-20530, 20551, 20767-20769 and 20901 PPE offload, 20050, 20542-20545, 20556-20559, 20609, 20905-20913 and 20916-20918 Direct Switch, 20612 mac80211 signal |
| 3xxxx | Packages and feeds | 30010 feeds (this fork adds [luci-mlo](#luci-with-mlo-networks-this-fork)), 30020 prplMesh, 30050 Wi-Fi and hostapd, 30060 MAP-E, 30070 DHCP probe recovery, 30080 delegated IPv6 on network creation, change and removal, end-relative /64 selection. This fork: 30090 iwinfo bitrate |

For native patches, use the original number in the last four digits
when available. Keep the exact destination filename in the series even
if a number collides. For open PRs use `NNNNN-scope-name-PRnumber.patch`.

- `ln6001` identifies changes specific to this device.
- `general` identifies fixes applicable to other devices too.
- `mixed` keeps overlapping changes in one patch. Record each PR's scope
  and original patch number separately in the index and series comments.

For new upstream imports, retain the repository, PR number, exact title
and URL. When multiple projects use the same PR number, include the
repository name in the filename. Keep the native destination and upstream
authorship intact. Recheck each change when updating the OpenWrt base.

| Community file number | Upstream patch number | PR scope |
| --- | --- | --- |
| 10020, 10030, 20040 | Direct edits | LN6001 #25449 and factory support #28008 (10030 only) |
| 20400 | 400 | LN6001 #25449, platform MAC support |
| 20400 | 111 | General #27875, 6 GHz TX power |
| 20611 | 611 | General #27943, DFS state |

## Open pull requests for OpenWrt

Checked 2026-12-28. The PR numbers in the filenames identify matching changes. Each reference covers only the scope shown. Review the remaining changes before removing any patch.

| Patch | Pull request | Scope |
| --- | --- | --- |
| [`10020-ln6001-board-PR25449.patch`](10020-ln6001-board-PR25449.patch) | [LN6001 #25449 qualcommbe: add Wi-Fi support for Linksys Velop WRT Pro 7 (LN6001/MBE70)](https://github.com/openwrt/openwrt/pull/25449) | Device tree, network setup and calibration |
| [`10030-ln6001-images-PR25449-PR28008.patch`](10030-ln6001-images-PR25449-PR28008.patch) | [LN6001 #25449 qualcommbe: add Wi-Fi support for Linksys Velop WRT Pro 7 (LN6001/MBE70)](https://github.com/openwrt/openwrt/pull/25449) | Radio package selection |
| [`10030-ln6001-images-PR25449-PR28008.patch`](10030-ln6001-images-PR25449-PR28008.patch) | [LN6001 #28008 qualcommbe: add factory image support for Linksys LN6001](https://github.com/openwrt/openwrt/pull/28008) | Factory image recipe only. Community A/B recovery is separate |
| [`20040-ln6001-wireless-drivers-PR25449.patch`](20040-ln6001-wireless-drivers-PR25449.patch) | [LN6001 #25449 qualcommbe: add Wi-Fi support for Linksys Velop WRT Pro 7 (LN6001/MBE70)](https://github.com/openwrt/openwrt/pull/25449) | LN6001 Wi-Fi package registration |
| [`20400-mixed-ath12k-PR25449-PR27875.patch`](20400-mixed-ath12k-PR25449-PR27875.patch) | [LN6001 #25449 qualcommbe: add Wi-Fi support for Linksys Velop WRT Pro 7 (LN6001/MBE70)](https://github.com/openwrt/openwrt/pull/25449) | Platform MAC addresses for multiple radios |
| [`20400-mixed-ath12k-PR25449-PR27875.patch`](20400-mixed-ath12k-PR25449-PR27875.patch) | [General #27875 mac80211: ath12k: fix 6 GHz TX power on vdev restart](https://github.com/openwrt/openwrt/pull/27875) | 6 GHz transmit power on restart |
| [`20611-general-cfg80211-dfs-PR27943.patch`](20611-general-cfg80211-dfs-PR27943.patch) | [General #27943 mac80211: preserve DFS state on regulatory domain reapplication](https://github.com/openwrt/openwrt/pull/27943) | DFS state on domain reapplication. Community radar handling is separate |

The ath12k MAC changes also build on [General #23786 wifi: set per-radio MAC address from DT](https://github.com/openwrt/openwrt/pull/23786). That earlier work is credited separately from the LN6001 submission.

## PPE offload (this fork)

These patches are not part of the official 270102 release. They add hardware
L2 and L3 forwarding for the Qualcomm PPE. L3 stays off until hardware flow
offloading is selected in the firewall settings. L2 stays off unless the
`l2_offload` parameter of `qcom-ppe` is set. The driver stays in the
`kmod-qcom-ppe` package and loads at the same early stage as before.

Every file keeps its native name at the destination, its author and its
sign-offs. Names ending in a PR number belong to that pull request.

| Patches | Author | Source |
| --- | --- | --- |
| 20500-01 to 20521, 20767 to 20769, 20901 | Kenneth Kasilag | [General #24178 [RFC] qualcommbe: add PPE offload support](https://github.com/openwrt/openwrt/pull/24178) |
| 20363, 20364 | Timofey Maykov | [General #25569 qualcommbe: fix three bugs in the PPE EDMA driver](https://github.com/openwrt/openwrt/pull/25569), the first two |
| 20523 to 20527 | Robin L | [Discussion of #24178](https://github.com/openwrt/openwrt/pull/24178#issuecomment-7966646183), [commit 19d7695](https://github.com/robinleblon/openwrt/commit/19d769597e54b2216a20c47e78260d21be68e076) |
| 20529 | Akshay Kakatkar, JiaY-shi | LS3434/openwrt-sbe1v1k commits [f9e3426](https://github.com/LS3434/openwrt-sbe1v1k/commit/f9e34269406a286597b9e453cf5eec53538d1201) and [e78a316](https://github.com/LS3434/openwrt-sbe1v1k/commit/e78a316fb3453a19034f810f7e162d570a1ab41f), after [issue #115](https://github.com/perceival/openwrt-flint3/issues/115) |
| 20551 | Łukasz Szczur | Part of LS3434/openwrt-sbe1v1k [commit 3cb578d](https://github.com/LS3434/openwrt-sbe1v1k/commit/3cb578d0fa1c0e5d5fa790563083c3b2d7d2fb48) |
| 20522, 20528, 20530 | siteU | This fork |

`files/version` reads `r0-396cb99-ppe-ds2-270102`. LuCI and the diagnostic report
treat it as a development build based on 270102, not as the official release.

20500-01 has adjusted context for the LN6001 change in 20327. 20901 is the
existing generic patch by Felix Fietkau with one context line changed by #24178.

## Direct Switch (this fork)

These patches pass packets between the PPE and the QCN9274 without the CPU while
hardware flow offloading is on. The top-level README
describes the settings, the measurements and what changes while it is off.
`ln6001-offload` in `files/package/ln6001-community` sets the parameters of
20609 and 20916.

| Patches | Author | Source in LS3434/openwrt-sbe1v1k |
| --- | --- | --- |
| 20542 to 20545 | JiaY-shi | [93f9a01](https://github.com/LS3434/openwrt-sbe1v1k/commit/93f9a01aa6790144f8cfd323de7c0fbe74a11581) |
| 20905-01 | JiaY-shi | [1a49197](https://github.com/LS3434/openwrt-sbe1v1k/commit/1a49197580d5551c56291010ec1c5070851d5025) |
| 20906-01 | JiaY-shi | [3f4c9f1](https://github.com/LS3434/openwrt-sbe1v1k/commit/3f4c9f1ac9da5e9419330f66438c613dfb29f84b) |
| 20906-02 | JiaY-shi | [eece1d8](https://github.com/LS3434/openwrt-sbe1v1k/commit/eece1d868c0583dc3181a62683744ad606aa4563) |
| 20906-03 to 20906-05 | JiaY-shi | [26c5a80](https://github.com/LS3434/openwrt-sbe1v1k/commit/26c5a80957a4d2057038026411cd8bfed22a40dc) |
| 20906-06 | JiaY-shi | [a0cee58](https://github.com/LS3434/openwrt-sbe1v1k/commit/a0cee58c5a68213cd79f13c8b9e4c7ae8bbab519) |
| 20906-07 to 20906-09 | JiaY-shi | [c344909](https://github.com/LS3434/openwrt-sbe1v1k/commit/c344909d0fd56d845d9d253b6857cf1dfb0f9b10) |
| 20556, 20911 | Łukasz Szczur | [e2b1e31](https://github.com/LS3434/openwrt-sbe1v1k/commit/e2b1e31b85e07f477e7726aa7ac6ceb513939aa2) |
| 20912 | Łukasz Szczur | [f687d2c](https://github.com/LS3434/openwrt-sbe1v1k/commit/f687d2c2211c33d3cb7f1b206bc54b54ee65caec) |
| 20558, 20559, 20913 | Łukasz Szczur | [bfb2941](https://github.com/LS3434/openwrt-sbe1v1k/commit/bfb2941d7c24eeda90263b170deccdd95b92b91e) |
| 20050 | siteU | Build option after [3f4c9f1](https://github.com/LS3434/openwrt-sbe1v1k/commit/3f4c9f1ac9da5e9419330f66438c613dfb29f84b) by JiaY-shi, dependency after [f7c6590](https://github.com/LS3434/openwrt-sbe1v1k/commit/f7c65906f4f8edc1774ab4b11447b95fc5d64d6e) by Łukasz Szczur |

20609 and 20916 to 20918 are by siteU. 20917 gives the receive ring to the PPE
16384 entries instead of 1024. 20916 follows the approach of ViKing in
VIKINGYFY/immortalwrt [7bc6567](https://github.com/VIKINGYFY/immortalwrt/commit/7bc656729fae85d3222559bb8602f0b912d58af8)
for multi-link stations and frames of departed stations, and of Łukasz Szczur in
[494fd54](https://github.com/LS3434/openwrt-sbe1v1k/commit/494fd548ccd20a50338458030e72aee78a42fb8c)
for the receive format. 20609 takes the service code from JiaY-shi in
[720f5ac](https://github.com/LS3434/openwrt-sbe1v1k/commit/720f5ac05e8bed52271e7cf79a81ad85729dfc9c).

Context and line offsets follow this tree. A `[siteU: ...]` note in each patch
names its source and every further change:

| Patch | Place | Change |
| --- | --- | --- |
| 20559 | `ppe_ft_flow_replace()` in `ppe_flowtable.c` | Rejected hunk placed by hand, without its `reject_reason` line, which this tree does not have |
| 20559 | `ppe_flowtable_peer_flush()` in `ppe_flowtable.c` | Rejected hunk placed by hand, lines unchanged |
| 20906-01 | `ath12k_mac_vdev_delete()` in `mac.c` | Rejected hunk placed by hand, lines unchanged |
| 20913 | `ath12k_wifi7_ds_sta_state()` in `ppe_ds.c` | `primary_link_id` replaced by `assoc_link_id`, as this tree has no such field |
| 20542 | `ipq5332.dtsi` | Left out, not used by the IPQ9574 family |

20918 allocates the receive buffers that Direct Switch reuses from the slab
instead of page fragments. A reused buffer kept a whole 32 KiB fragment block
allocated, so free memory fell while Direct Switch was in use.

Patch 914 of the source, which enables Direct Switch by default, is not included.
20916 sets the default bands instead.

## Signal of MLO stations (this fork)

20612 is by siteU. mac80211 reported 0 dBm for a link without a measurement, and
cfg80211 preferred it to the measured signal of the other links. The signal of
such a link is now left unset.

## LuCI with MLO networks (this fork)

`30010-feeds.patch` contains these changes merged with the existing edits, because
every feed file has one owner. [luci-mlo/](luci-mlo/) keeps each change with its
author and sign-off. They apply in order on LuCI e323cbcf with the original
`30010-feeds.patch` of 270102. The build does not read that directory.

| Patch | Author and source | Title |
| --- | --- | --- |
| [0001](luci-mlo/0001-luci-base-resolve-shared-wifi-ifaces-by-radio.patch) | Stepan Mazurov, [LuCI #8893](https://github.com/openwrt/luci/pull/8893) | luci-base: resolve shared wifi-ifaces by radio |
| [0002](luci-mlo/0002-luci-mod-network-show-shared-BSSes-per-radio.patch) | Stepan Mazurov, [LuCI #8893](https://github.com/openwrt/luci/pull/8893) | luci-mod-network: show shared BSSes per radio |
| [0003](luci-mlo/0003-luci-mod-network-wireless-handle-MLO-wifi-iface-device-lists.patch) | Michael Pfeifroth, [LuCI #9040](https://github.com/openwrt/luci/pull/9040), the `wireless.js` part | luci-mod-network: wireless: handle MLO wifi-iface device lists |
| [0004](luci-mlo/0004-luci-base-take-the-links-of-an-AP-MLD-from-hostapd.patch) | siteU | luci-base: take the links of an AP MLD from hostapd |
| [0005](luci-mlo/0005-luci-mod-network-switch-and-remove-networks-on-several-radios.patch) | siteU | luci-mod-network: switch and remove networks on several radios |
| [0006](luci-mlo/0006-luci-mod-status-show-a-network-on-all-of-its-radios.patch) | siteU | luci-mod-status: show a network on all of its radios |
| [0007](luci-mlo/0007-luci-mod-dashboard-show-no-band-for-clients-of-a-multi-band-network.patch) | siteU | luci-mod-dashboard: show no band for clients of a multi-band network |
| [0008](luci-mlo/0008-luci-mod-network-luci-mod-status-label-MLO-networks.patch) | siteU | luci-mod-network, luci-mod-status: label MLO networks |
| [0009](luci-mlo/0009-luci-mod-network-add-a-switch-for-MLO.patch) | siteU | luci-mod-network: add a switch for MLO |
| [0010](luci-mlo/0010-luci-base-show-the-transmit-power-of-each-MLO-link.patch) | siteU | luci-base: show the transmit power of each MLO link |

A `[siteU: ...]` note marks every adaptation to this tree. 0007 changes the
dashboard, which the image does not include.

30090 is by siteU. iwinfo kept the average bitrate in 16 bits, so that a station at
3276.8 Mbit/s or more turned it negative and LuCI showed 0.

[luci-update/](luci-update/) holds the built files of these changes and a script
that installs them on a running 270102. The build does not read that directory.

## Working with the tree

Run `./patches/prepare` at the repository root. It checks the base,
assembles a temporary tree and places the verified result
at `.local/openwrt`. The generated tree has an empty local Git directory
so feed checks resolve paths relative to OpenWrt. It has no remotes or
commits. Existing build directories are preserved. Reuse
that directory for repeated make commands. To regenerate, move the
old generated directory aside first and preserve any local work.

Run `./patches/prepare --check` to compare a temporary reconstruction
with the reference of this fork, `270102-ppe.sha256`, even when a build already
exists. `270102.sha256` remains the reference of the official release. The fingerprints
cover relative paths, file contents, executable flags and symlink targets.
The check does not download packages, compile or change an existing build.

## Maintenance

Edit the owning patch against the original upstream file. Keep one owner
per path. Add new files under `files/` and keep every native patch intact.
Make persistent changes here, since edits inside the generated tree will
not carry into a new build. Review the base fingerprint on an upstream
rebase and record a new candidate fingerprint only after qualification.

## Stock recovery since 261230

[`10040-ln6001-community-ab-stock-recovery.patch`](10040-ln6001-community-ab-stock-recovery.patch) owns the boot and upgrade handlers and firmware validation. The image recipe in 10030 stays independent of Community recovery.

On LN6001-JP, upload the original [Linksys 1.2.0.15 download](https://support.linksys.com/kb/article/6274-jp/)
in LuCI under **System → Backup / Flash Firmware → Flash image**.
Only a Community installation containing this change can accept the stock file.
Save a backup first. **Restore stock** starts a clean installation on the
inactive slot. Never restore a Community settings archive into stock.

The image handler requires the exact download and matching radio partitions.
The UI and translations use [30010-feeds.patch](30010-feeds.patch). These recovery
changes are local to Community. To test from the prepared tree with a local
official download, run `python3 -B community/test-upgrade.py --stock /path/to/FW_MBE70WRT_v1.2.0.15.img`.
