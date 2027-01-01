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
| 2xxxx | Drivers and wireless stack | 20040 wireless packaging, 20327 Ethernet, 20400 ath12k, 20611 cfg80211, 20957 ath11k. This fork: 20363-20364, 20500-20551, 20767-20769 and 20901 PPE offload |
| 3xxxx | Packages and feeds | 30010 feeds, 30020 prplMesh, 30050 Wi-Fi and hostapd, 30060 MAP-E, 30070 DHCP probe recovery, 30080 delegated IPv6 on network creation, change and removal, end-relative /64 selection |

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

`files/version` reads `r0-396cb99-ppe-270102`. LuCI and the diagnostic report
treat it as a development build based on 270102, not as the official release.

20500-01 has adjusted context for the LN6001 change in 20327. 20901 is the
existing generic patch by Felix Fietkau with one context line changed by #24178.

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
