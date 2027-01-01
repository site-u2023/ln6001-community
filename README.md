# LN6001 OpenWrt Community Firmware + PPE ハードウェアオフロード（非公式フォーク）/ Unofficial fork with PPE hardware offload

## 日本語（フォークの説明）

[ikm-san/ln6001-community](https://github.com/ikm-san/ln6001-community) 270102 に、Qualcomm PPE（Packet Processing Engine）によるハードウェアオフロードを統合した非公式フォークです。メンテナーは siteU です。不具合はこのフォークに報告してください。

### バージョン

`r0-396cb99-ppe-270102`

LuCI の「コミュニティファームウェア」は、公式リリース以外のバージョン文字列をすべて「テスト版」と表示します。本フォークもこの表示になります。

### 対応範囲

| 機能 | 状態 |
| --- | --- |
| L3 オフロード（ルーティング、NAT、PPPoE、IPv4 / IPv6） | 対応。既定は無効 |
| L2 オフロード（有線 LAN ポート間のブリッジ転送） | 実装済み、実機未検証。既定は無効（`qcom-ppe` の `l2_offload`） |
| Wi-Fi の下り | 対応。PPE で処理したパケットを CPU 経由で Wi-Fi に渡すため、CPU 負荷は残る |

### 設定

LuCI の「ネットワーク」→「ファイアウォール」→「ルーティング/NAT オフロード」で、「フローオフロードの種類」を選択し、「保存して適用」を実行します。

- 有効：「ハードウェア フローオフロード」
- 無効：「なし」

### 動作確認

```sh
nft list flowtables                              # flags offload が出力される
head -1 /sys/kernel/debug/ppe/flows              # bound:1、failed:0 が出力される
grep -c 'packets:' /sys/kernel/debug/ppe/flows   # 登録中のフロー数。通信中は 1 以上
```

### 検証結果

検証環境は LN6001 1 台、PPPoE 回線です。

| 項目 | ファームウェア | 結果 |
| --- | --- | --- |
| Wi-Fi の下り | 270101 + 本フォークの PPE パッチ | オフロード動作を確認 |
| ファイアウォールの再読み込み 12 回 | 同上 | オフロード継続 |
| 連続稼働 8 時間 44 分 | 同上 | カーネルエラー 0 件 |
| 有線 LAN | 261231 + PPE パッチ | オフロード動作を確認 |

未検証：270102 ベースの本ビルド、MAP-E、DS-Lite、メッシュ、L2 オフロード。

### 排他利用

次の機能とハードウェアオフロードは排他利用です。オフロードされたパケットは CPU 上の処理を通らないため、使用時はハードウェアオフロードを無効にしてください。

- SQM
- Suricata
- 信頼する端末

### 出典

OpenWrt PR #24178 をベースに、公開済みの修正を統合しています。各パッチの作者名と署名は原典のとおりです。パッチ単位の一覧は [patches/README.md](patches/README.md#ppe-offload-this-fork) にあります。

| 内容 | 作者 | 取得元 |
| --- | --- | --- |
| PPE ハードウェアオフロード本体 | Kenneth Kasilag | [OpenWrt PR #24178](https://github.com/openwrt/openwrt/pull/24178) |
| NAPI 停止時のハング、ポート初期化失敗時の解放処理の修正 | Timofey Maykov | [OpenWrt PR #25569](https://github.com/openwrt/openwrt/pull/25569)（3 件のうち 2 件） |
| MTU、L3 テーブル、VLAN タグ、最大フレーム長の修正 | Robin L | [PR #24178 へのコメント](https://github.com/openwrt/openwrt/pull/24178#issuecomment-7966646183)、[コミット 19d7695](https://github.com/robinleblon/openwrt/commit/19d769597e54b2216a20c47e78260d21be68e076) |
| ファイアウォール再読み込み後に旧フローが残留する問題の修正 | Akshay Kakatkar、JiaY-shi | LS3434/openwrt-sbe1v1k の[コミット f9e3426](https://github.com/LS3434/openwrt-sbe1v1k/commit/f9e34269406a286597b9e453cf5eec53538d1201) と [e78a316](https://github.com/LS3434/openwrt-sbe1v1k/commit/e78a316fb3453a19034f810f7e162d570a1ab41f)。初出の報告は [looong-cat の issue #115](https://github.com/perceival/openwrt-flint3/issues/115) |
| Wi-Fi 宛てパケットの順序入れ替わりの修正 | Łukasz Szczur | LS3434/openwrt-sbe1v1k の[コミット 3cb578d](https://github.com/LS3434/openwrt-sbe1v1k/commit/3cb578d0fa1c0e5d5fa790563083c3b2d7d2fb48) の一部 |
| 270102 への適合、L2 オフロードの既定無効化、PPPoE MTU への追従 | siteU | 本フォーク |

## English (about this fork)

An unofficial fork of [ikm-san/ln6001-community](https://github.com/ikm-san/ln6001-community) 270102 that integrates hardware offload with the Qualcomm PPE (Packet Processing Engine). Maintained by siteU. Please report problems to this fork.

### Version

`r0-396cb99-ppe-270102`

The Community Firmware page in LuCI labels every version string other than an official release as a test build. This fork is shown that way too.

### Scope

| Feature | Status |
| --- | --- |
| L3 offload (routing, NAT, PPPoE, IPv4 / IPv6) | Supported, disabled by default |
| L2 offload (bridging between wired LAN ports) | Implemented, not tested on hardware, disabled by default (`l2_offload` of `qcom-ppe`) |
| Downloads to Wi-Fi | Supported. The CPU passes packets from the PPE to Wi-Fi, so some CPU load remains |

### Configuration

In LuCI, open Network → Firewall → Routing/NAT Offloading, select the flow offloading type, then Save & Apply.

- Enable: Hardware flow offloading
- Disable: None

### Verification

```sh
nft list flowtables                              # prints flags offload
head -1 /sys/kernel/debug/ppe/flows              # prints bound:1 and failed:0
grep -c 'packets:' /sys/kernel/debug/ppe/flows   # installed flows, 1 or more while traffic flows
```

### Test results

One LN6001 on a PPPoE line.

| Item | Firmware | Result |
| --- | --- | --- |
| Downloads to Wi-Fi | 270101 + the PPE patches of this fork | Offloaded |
| 12 firewall reloads | Same | Offload continued |
| 8 hours 44 minutes of uptime | Same | No kernel errors |
| Wired LAN | 261231 + PPE patches | Offloaded |

Not tested: this 270102 build, MAP-E, DS-Lite, mesh and L2 offload.

### Mutually exclusive features

Offloaded packets bypass processing on the CPU. Disable hardware offload to use any of these.

- SQM
- Suricata
- Trusted Devices

### Origin

Based on OpenWrt PR #24178 with published fixes. Each patch keeps its original author and sign-offs. See the [list of patches](patches/README.md#ppe-offload-this-fork).

| Change | Author | Source |
| --- | --- | --- |
| PPE hardware offload | Kenneth Kasilag | [OpenWrt PR #24178](https://github.com/openwrt/openwrt/pull/24178) |
| Hang on shutdown and cleanup after a failed setup | Timofey Maykov | [OpenWrt PR #25569](https://github.com/openwrt/openwrt/pull/25569), two of three patches |
| MTU, L3 tables, VLAN tag and frame limits | Robin L | [Comment on PR #24178](https://github.com/openwrt/openwrt/pull/24178#issuecomment-7966646183), [commit 19d7695](https://github.com/robinleblon/openwrt/commit/19d769597e54b2216a20c47e78260d21be68e076) |
| Stale hardware flows after a firewall reload | Akshay Kakatkar, JiaY-shi | LS3434/openwrt-sbe1v1k [commit f9e3426](https://github.com/LS3434/openwrt-sbe1v1k/commit/f9e34269406a286597b9e453cf5eec53538d1201) and [e78a316](https://github.com/LS3434/openwrt-sbe1v1k/commit/e78a316fb3453a19034f810f7e162d570a1ab41f), first reported by looong-cat in [issue #115](https://github.com/perceival/openwrt-flint3/issues/115) |
| Order of packets forwarded to Wi-Fi | Łukasz Szczur | Part of LS3434/openwrt-sbe1v1k [commit 3cb578d](https://github.com/LS3434/openwrt-sbe1v1k/commit/3cb578d0fa1c0e5d5fa790563083c3b2d7d2fb48) |
| Adaptation to this tree, L2 off by default, negotiated PPPoE MTU | siteU | This fork |

---

# LN6001 OpenWrt Community Firmware 270102

## 日本語

Linksys Velop WRT Pro 7（LN6001 / MBE70WRT）向けの OpenWrt SNAPSHOT（`396cb9911d`、Linux 6.18.71）ベースのファームウェアです。

- **ネットワークの分離**　AI 機器用と IoT 機器用のネットワークを Wi-Fi と有線 LAN の両方で使えます。親機と子機で、それぞれ LAN1 と LAN3 の接続先を選べます。プロバイダーから /56 などのプレフィックスが割り当てられれば、どちらのネットワークでも IPv6 を使えます。/64 が 1 つだけの場合、メイン LAN で IPv6 を使い、AI と IoT は IPv4 でインターネットに接続します。
- **信頼する端末**　親機の「ネットワーク」→「信頼する端末」で、メイン LAN のスマートフォンやパソコンと、操作したい IoT 機器を組み合わせます。通信を開始できるのはメイン LAN 側だけです。AirPlay や HomeKit の対応機器を探すには「スマートホーム機器の検出」も有効にします。「通信を許可する」と「スマートホーム機器の検出」は初期設定ではどちらも無効です。AI 機器は対象外です。
- **メッシュ**　LN6001-JP では 5 GHz 帯の 160 MHz と 6 GHz 帯の 320 MHz を同時に使えます。チャンネル幅の自動調整は初期設定では無効です。
- **Suricata IPS 0.2.5**　検査する LAN ゾーンを選んだ場合、回線の接続後に WAN ゾーンに加わるトンネルも検査対象に含めます。
- **LuCI**　「ネットワーク」に IPoE 向け SQM プリセットを追加しました。「システム」→「コミュニティファームウェア」で更新の確認と診断レポートの保存ができます。

Linksys のストックファームウェアからは `factory.bin` を使い、設定を引き継がずにインストールします。Community Firmware からは `sysupgrade.bin` を使い、設定を保持して更新します。メッシュでは子機を先に更新し、再接続を確認してから親機を更新してください。

## English

Built for the Linksys Velop WRT Pro 7 (LN6001 / MBE70WRT) on OpenWrt SNAPSHOT `396cb9911d` with Linux 6.18.71.

- **Network → Network segments** now covers Wi-Fi and Ethernet. Assign LAN1 and LAN3 on each node to the AI or IoT network. Both networks can use IPv6 when the provider delegates enough space. With a single /64, the main LAN keeps IPv6 and AI and IoT use IPv4 for internet access.
- **Network → Trusted Devices** lets a selected main LAN phone or computer start TCP and UDP connections to a paired IoT device. The device can reply. Smart Home Discovery forwards selected AirPlay and HomeKit queries for these pairs. Both controls default to off. AI stays isolated.
- **Mesh** on LN6001-JP can use 160 MHz on 5 GHz and 320 MHz on 6 GHz simultaneously. Automatic width adjustment is off by default.
- **Suricata IPS 0.2.5** includes active tunnels that join the WAN zone after startup when you select LAN zones for inspection.
- **LuCI** adds Network → IPoE SQM presets and System → Community Firmware for checking releases and saving a diagnostic report.

## Installation and updates

Use **System → Backup / Flash Firmware** in LuCI.

| Starting point | Image | Keep settings |
| --- | --- | --- |
| First installation from stock Linksys firmware | `-factory.bin` | Off |
| Community Firmware 261228, 261230, 261231 or 270101 | The new release’s `-sysupgrade.bin` | On |

To return to stock on LN6001-JP, use the [original Linksys 1.2.0.15 image](https://support.linksys.com/kb/article/6274-jp/)
in LuCI on 261230 or later. This clears Community settings.

For a paired system, unplug LAN1 and LAN3 on the satellite before updating.
Use LAN2 to update the satellite first, then update the main router once the
satellite reconnects. Keep settings on both routers.

See [ln6001-lab](https://github.com/ikm-san/ln6001-lab) for downloads and
instructions in Japanese and English.

Read the [installation guide](patches/files/community/release/INSTALL.md) and
[recovery guide](patches/files/community/release/ROLLBACK.md) first.
See the [release notes](patches/files/community/release/RELEASE-NOTES.md) for features and limitations.

## Build

All LN6001 changes live in [patches/](patches/README.md). Start from a
clean Linux checkout with Git, Python 3.11 or newer and the usual
[OpenWrt prerequisites](https://openwrt.org/docs/guide-developer/toolchain/install-buildsystem).
Prepare the source once, then run the normal OpenWrt build in the generated
directory. Running make in the repository root builds the unmodified base.

```sh
./patches/prepare
cd .local/openwrt
./community/download-apks
./community/configure
make -j4 world
python3 -B community/verify.py
python3 -B community/verify-images.py
```

The download step uses the two package releases linked in the build guide. To use verified local inputs instead, substitute
`./community/download-apks --from-dir /path/to/packages`. Keep APKs and
credentials outside the tracked source. The [build guide](patches/files/community/README.md)
describes the two profiles. Its commands run inside the generated tree.

[Patch series](patches/series) · [Test results](patches/files/community/QUALIFICATION.md)
· [OpenWrt documentation](https://openwrt.org/docs/start) · [OpenWrt license](COPYING)
