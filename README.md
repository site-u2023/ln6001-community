# Linksys Velop WRT Pro 7（LN6001）OpenWrt SNAPSHOT + NSS（PPE）HWオフロード

## 日本語（フォークの説明）

[ikm-san/ln6001-community](https://github.com/ikm-san/ln6001-community) 270102 に、Qualcomm PPE（Packet Processing Engine）によるハードウェアオフロードを統合したフォークです。ルーティングと NAT を CPU ではなく PPE で処理します。メンテナーは siteU です。不具合はこのフォークに報告してください。

### バージョン

`r0-396cb99-ppe-ds2-270102`

LuCI の「コミュニティファームウェア」は、公式リリース以外のバージョン文字列をすべて「テスト版」と表示します。本フォークもこの表示になります。

### 対応範囲

| 機能 | 状態 |
| --- | --- |
| L3 オフロード（ルーティング、NAT、PPPoE、IPv4 / IPv6） | 対応。既定は無効 |
| L2 オフロード（有線 LAN ポート間のブリッジ転送） | 実装済み、実機未検証。既定は無効（`qcom-ppe` の `l2_offload`） |
| Wi-Fi | 対応。Direct Switch の対象外の下りは、PPE で処理したパケットを CPU 経由で Wi-Fi に渡すため、CPU 負荷は残る |
| Direct Switch（PPE と Wi-Fi の間の直接転送） | 5 GHz / 6 GHz の上りと下りに対応。ハードウェアオフロードの有効化と連動 |
| WAN の上り速度の調整 | 対応。`ppe-limit` で設定する |
| LuCI の MLO 対応 | 表示と切り替えに対応 |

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

### Direct Switch（PPE と Wi-Fi の間の直接転送）

PPE と Wi-Fi チップ（QCN9274）の間で、CPU を経由せずにパケットを受け渡す機能です。LuCI で「ハードウェア フローオフロード」を有効にすると動作し、「なし」にすると停止します。

| 項目 | 内容 |
| --- | --- |
| 対象の周波数帯 | 5 GHz、6 GHz。2.4 GHz は対象外 |
| 対象の端末 | 5 GHz と 6 GHz の MLO 端末を含む。4 アドレス（WDS）端末は対象外 |
| 対象の方向 | 上り、下り。メッシュ、WDS、または `multicast_to_unicast` の無効化を設定した場合は下りのみ |

### 個別の切り替え（ln6001-offload）

オフロード全体の有効と無効は、LuCI の設定で切り替えます。`ln6001-offload` は、LuCI で有効にしている間の動作を項目ごとに切り替えるコマンドです。

```sh
ln6001-offload                # 状態の表示
ln6001-offload ipv6 off       # 項目をオフにする
ln6001-offload ipv6 on        # 項目をオンにする
ln6001-offload reset          # すべて初期値に戻す
```

| 項目 | 対象 | 初期値 | オフの時の経路 |
| --- | --- | --- | --- |
| `up`、`down` | インターネットへの上り、下り | オン | CPU |
| `ipv4`、`ipv6` | IPv4、IPv6 | オン | CPU |
| `wired`、`wifi` | 有線だけの通信、Wi-Fi 端末の通信 | オン | CPU |
| `ds-up` | Direct Switch の上り | オン | PPE と CPU |
| `ds-down` | Direct Switch の下り | オン | PPE と CPU |
| `ds-mlo` | MLO 端末の Direct Switch | オン | PPE と CPU |

変更は接続中の端末にも約 2 秒で適用されます。設定は再起動後と、設定を保持した `sysupgrade` 後も維持されます。

#### 動作確認

```sh
ln6001-offload    # 下りで down_desc、上りで up_desc が増加する。fault 0 が正常
```

`fault 1` になると Direct Switch は停止し、再起動まで使用できません。

#### 測定結果

LN6001 1 台、PPPoE、Wi-Fi の下り。ファームウェアは 270102 + PPE + Direct Switch の試験版です。CPU 使用率は 4 コアの平均です。

| 端末 | IP | Direct Switch | 速度 | CPU 使用率 |
| --- | --- | --- | --- | --- |
| PC（6 GHz、Wi-Fi 7、320 MHz） | IPv4 | 無効 | 775〜783 Mbps | 10〜19% |
| 同上 | IPv4 | 有効 | 837 Mbps | 約 3% |
| 同上 | IPv6 | 無効 | 760 Mbps | 10〜19% |
| 同上 | IPv6 | 有効 | 795 Mbps | 約 3% |
| iPhone（5 GHz、Wi-Fi 6、80 MHz） | 記録なし | 無効 | 記録なし | 約 8% |
| 同上 | 記録なし | 有効 | 記録なし | 約 1% |

未検証：長時間の負荷、5 GHz の上り、メッシュ、WDS、Wi-Fi チップの異常停止からの復旧。IPQ9574 への対応部分は、原作者が試験用（Experimental, for testing only）としています。

#### 無効時の動作の変更

Direct Switch のパッチにより、ハードウェアオフロードが無効の場合も次の動作が変わります。

- ath12k が AP インターフェースをフローオフロードの転送先として通知する
- 4 アドレス（WDS）端末をハードウェアオフロードの対象から除外し、認証後に WDS の設定を再適用する
- QCN9274 の受信バッファを双方向の DMA として割り当てる
- PPE が Wi-Fi 宛てパケットの VLAN タグを除去する
- 起動時に Direct Switch 用のリングと 2,048 個のバッファを確保する

### LuCI の MLO 対応

1 つの SSID を複数の無線で使う設定（`wireless` の `list device`）を、LuCI の無線ごとに表示します。MLO の有効と無効は編集画面で切り替えます。

| 画面 | 内容 |
| --- | --- |
| 「ネットワーク」→「無線」 | 無線ごとに行を表示し、リンクごとのチャンネル、周波数、BSSID と、MLO で使う周波数帯を表示する |
| 同「編集」の「動作周波数」の「MLO」 | 有効にすると、同じチップの Wi-Fi 7 の無線（LN6001 では 5 GHz と 6 GHz）を 1 つの SSID にまとめる。無効にすると、同じ SSID を無線ごとに個別に使う。MLO と 6 GHz の接続は WPA3 になる |
| 同「編集」の送信出力 | リンクごとの値を表示する |
| 同「無効」「有効」「削除」 | SSID を使うすべての無線に適用する |
| 「ステータス」→「概要」 | 無線ごとに SSID を表示し、端末は 1 回だけ表示する |

信号強度とビットレートは MLO 全体の値のため、各無線の行に同じ値が表示されます。

### r0-396cb99-ppe-ds-270102 からの修正

| 内容 | 修正 | 入れ方 |
| --- | --- | --- |
| Direct Switch の使用中に空きメモリーが減少する | 再利用する受信バッファをページフラグメントではなく slab から確保する | ビルドと書き込みが必要 |
| MLO 端末の信号強度が 0 dBm と表示される場合がある | 測定値のないリンクの信号強度を未設定として扱う | ビルドと書き込みが必要 |
| MLO の SSID が LuCI の 1 つの無線にしか正しく表示されない | 無線ごとに表示する | スクリプト、またはビルド |
| MLO の切り替えが LuCI でできない | 編集画面の「動作周波数」に「MLO」を追加する | スクリプト、またはビルド |
| 3.2 Gbps を超える端末がいると、平均ビットレートが 0 や小さい値になる | iwinfo の平均の計算を 32 ビットにする | スクリプト、またはビルド |

#### 書き込まずに LuCI を更新する

`r0-396cb99-*-270102` の動作中に、変更した 9 ファイルだけを置き換えます。再起動は不要で、Wi-Fi は切断されません。

```sh
wget -qO /tmp/update https://raw.githubusercontent.com/site-u2023/ln6001-community/main/patches/luci-update/update && sh /tmp/update
```

元のファイルに戻す場合：

```sh
wget -qO /tmp/update https://raw.githubusercontent.com/site-u2023/ln6001-community/main/patches/luci-update/update && sh /tmp/update restore
```

- 版または SHA256 が一致しない場合は、変更せずに停止します。
- 元のファイルは `/root/luci-update-old` に保存します。
- `sysupgrade` を行うと、書き込んだファームウェアのファイルに戻ります。
- 同じ変更を含むビルドでは、何も変更しません。
- ファイルの取得元とライセンスは [patches/luci-update/README.md](patches/luci-update/README.md) にあります。

### Wi-Fi の上り速度の改善（ppe-limit）

Wi-Fi から回線の速度を超えるデータが送られると、上りの速度が低下します。`ppe-limit` は、WAN への送信量を PPE のポートシェーパーで回線の実測値の 90% に調整し、低下を防ぎます。SQM と CAKE は CPU で処理しますが、`ppe-limit` は PPE で処理します。

ファームウェアには含まれません。使用する場合は、次の手順でインストールします。

<a id="ppe-limit-install"></a>
<details><summary><b>インストール / Installation</b></summary>

```sh
cat >/etc/init.d/ppe-limit <<'E'
#!/bin/sh /etc/rc.common
START=99
EXTRA_COMMANDS="auto rate on off status"
EXTRA_HELP="  auto [50-100]  Measure the upload and limit it to this percentage (default 90)
  rate <Mbps>  Limit the upload to this rate
  on / off  Turn the limit on or off, kept after a reboot
  status    Show the current limit"
D=wan; C=/etc/ppe-limit.conf; U=https://speed.cloudflare.com/__up; T=/tmp/ppe-limit

start() {
  r=$(cat $C 2>/dev/null); [ "${r:-0}" -ge 1 ] || { echo "no rate set"; return 1; }
  b=$((r * 125)); [ $b -ge 16384 ] || b=16384
  tc qdisc replace dev $D root handle 1: tbf rate ${r}mbit burst $b latency 300ms &&
  tc qdisc replace dev $D parent 1: handle 110: fq_codel
}
stop() { tc qdisc del dev $D root 2>/dev/null; return 0; }
on() { enable; start && status; }
off() { disable; stop; status; }
status() { tc qdisc show dev $D | grep tbf || echo "off"; }
rate() {
  [ "$1" -ge 1 ] 2>/dev/null || { echo "usage: rate <Mbps>"; return 1; }
  echo "$1" >$C; stop; on
}
tx() { cat /sys/class/net/$D/statistics/tx_bytes; }
fin() { trap - INT TERM HUP; kill $P 2>/dev/null; wait 2>/dev/null; rm -rf $T; }
auto() {
  p=${1:-90}; on=; tc qdisc show dev $D | grep -q tbf && on=1
  if ! [ "$p" -ge 50 ] 2>/dev/null || [ "$p" -gt 100 ]; then echo "usage: auto [50-100]"; return 1; fi
  P=; trap 'fin; [ -z "$on" ] || start; exit 1' INT TERM HUP
  stop; mkdir -p $T; head -c 20000000 /dev/zero >$T/f
  for i in 1 2 3 4 5 6 7 8; do
    ( trap 'kill $k 2>/dev/null; exit' TERM
    while :; do curl -s -m 20 --http1.1 -H 'Expect:' -X POST -T $T/f -o /dev/null -w '%{http_code}\n' $U >>$T/r & k=$!; wait $k || sleep 1; done ) & P="$P $!"
  done
  sleep 4; a=$(tx); sleep 8; z=$(tx)
  m=$(awk -v a=$a -v z=$z 'BEGIN{printf "%d",(z-a)/1e6}'); n=$(grep -c '^200' $T/r 2>/dev/null); fin
  if [ "${n:-0}" -lt 1 ] || [ "$m" -lt 2 ]; then echo "measurement failed"; [ -z "$on" ] || start; return 1; fi
  echo "measured ${m}Mbps, limit $((m * p / 100))Mbps (${p}%)"; rate $((m * p / 100))
}
E
chmod +x /etc/init.d/ppe-limit
for f in /etc/init.d/ppe-limit /etc/rc.d/S99ppe-limit /etc/ppe-limit.conf; do grep -qxF $f /etc/sysupgrade.conf || echo $f >>/etc/sysupgrade.conf; done
```

</details>

```sh
service ppe-limit auto 90    # 上りを測定し、指定した割合（50〜100%、省略時は 90%）に調整
service ppe-limit rate 600   # 手動で指定（Mbps）
service ppe-limit on         # 有効（再起動後も維持）
service ppe-limit off        # 無効（再起動後も維持）
service ppe-limit status     # qdisc tbf と offloaded が出力されれば動作中
```

`auto` は、測定時に `speed.cloudflare.com` へ最大 1 GB 程度を送信します。

### 検証結果

検証環境は LN6001 1 台、PPPoE 回線です。

| 項目 | ファームウェア | 結果 |
| --- | --- | --- |
| Wi-Fi の下り | 270101 + 本フォークの PPE パッチ | オフロード動作を確認 |
| ファイアウォールの再読み込み 12 回 | 同上 | オフロード継続 |
| 連続稼働 8 時間 44 分 | 同上 | カーネルエラー 0 件 |
| 有線 LAN | 261231 + PPE パッチ | オフロード動作を確認 |
| Direct Switch（5 GHz、6 GHz の下り） | 270102 + PPE + Direct Switch の試験版 | 動作を確認。[測定結果](#測定結果) |
| Direct Switch（6 GHz の上り） | 同上 | みんなのネット回線速度 5 回、Speedtest 6 回を完走 |
| 空きメモリー（Direct Switch 使用中、25 分） | 上記に受信バッファの修正を加えた試験版 | 444 MB から 429 MB。slab の使用量は 115 MB で一定。修正前は 5 分あたり約 6.5 MB 減少 |
| LuCI の「無線」と「概要」での MLO 表示 | 上記に信号強度と LuCI の修正を加えた試験版 | 5 GHz と 6 GHz の両方に SSID を表示。信号強度は -40 dBm 前後 |
| LuCI の MLO の切り替え、リンクごとの送信出力 | 同上に更新用スクリプトを適用 | 有効から無効、有効への切り替えを確認。送信出力は両リンクとも 18 dBm |

未検証：MAP-E、DS-Lite、メッシュ、L2 オフロード、受信バッファの修正後の長時間の空きメモリー、MLO の SSID の「無効」「有効」「削除」、平均ビットレートの修正、更新用スクリプトの GitHub からの取得。

### 排他利用

PPE で処理するパケットは CPU を通らないため、CPU で処理する次の機能とハードウェアオフロードは排他利用です。使用時はハードウェアオフロードを無効にしてください。

| 機能 | PPE での代替 |
| --- | --- |
| SQM（上りの速度制限） | `ppe-limit` |
| SQM（下りの速度制限） | なし |
| Suricata | なし |
| 信頼する端末 | なし |

### 出典

OpenWrt PR #24178 をベースに、公開済みの修正を統合しています。各パッチの作者名と署名は原典のとおりです。パッチ単位の一覧は [patches/README.md](patches/README.md#ppe-offload-this-fork) にあります。

| 内容 | 作者 | 取得元 |
| --- | --- | --- |
| PPE ハードウェアオフロード本体 | Kenneth Kasilag | [OpenWrt PR #24178](https://github.com/openwrt/openwrt/pull/24178) |
| NAPI 停止時のハング、ポート初期化失敗時の解放処理の修正 | Timofey Maykov | [OpenWrt PR #25569](https://github.com/openwrt/openwrt/pull/25569)（3 件のうち 2 件） |
| MTU、L3 テーブル、VLAN タグ、最大フレーム長の修正 | Robin L | [PR #24178 へのコメント](https://github.com/openwrt/openwrt/pull/24178#issuecomment-7966646183)、[コミット 19d7695](https://github.com/robinleblon/openwrt/commit/19d769597e54b2216a20c47e78260d21be68e076) |
| ファイアウォール再読み込み後に旧フローが残留する問題の修正 | Akshay Kakatkar、JiaY-shi | LS3434/openwrt-sbe1v1k の[コミット f9e3426](https://github.com/LS3434/openwrt-sbe1v1k/commit/f9e34269406a286597b9e453cf5eec53538d1201) と [e78a316](https://github.com/LS3434/openwrt-sbe1v1k/commit/e78a316fb3453a19034f810f7e162d570a1ab41f)。初出の報告は [looong-cat の issue #115](https://github.com/perceival/openwrt-flint3/issues/115) |
| Wi-Fi 宛てパケットの順序入れ替わりの修正 | Łukasz Szczur | LS3434/openwrt-sbe1v1k の[コミット 3cb578d](https://github.com/LS3434/openwrt-sbe1v1k/commit/3cb578d0fa1c0e5d5fa790563083c3b2d7d2fb48) の一部 |
| Direct Switch 本体 | JiaY-shi | LS3434/openwrt-sbe1v1k のコミット [93f9a01](https://github.com/LS3434/openwrt-sbe1v1k/commit/93f9a01aa6790144f8cfd323de7c0fbe74a11581)、[3f4c9f1](https://github.com/LS3434/openwrt-sbe1v1k/commit/3f4c9f1ac9da5e9419330f66438c613dfb29f84b)、[eece1d8](https://github.com/LS3434/openwrt-sbe1v1k/commit/eece1d868c0583dc3181a62683744ad606aa4563)、[26c5a80](https://github.com/LS3434/openwrt-sbe1v1k/commit/26c5a80957a4d2057038026411cd8bfed22a40dc)、[a0cee58](https://github.com/LS3434/openwrt-sbe1v1k/commit/a0cee58c5a68213cd79f13c8b9e4c7ae8bbab519)、[c344909](https://github.com/LS3434/openwrt-sbe1v1k/commit/c344909d0fd56d845d9d253b6857cf1dfb0f9b10)、[1a49197](https://github.com/LS3434/openwrt-sbe1v1k/commit/1a49197580d5551c56291010ec1c5070851d5025) |
| Direct Switch の IPQ9574 対応、周波数帯の選択、複数リンクの AP への対応 | Łukasz Szczur | LS3434/openwrt-sbe1v1k のコミット [e2b1e31](https://github.com/LS3434/openwrt-sbe1v1k/commit/e2b1e31b85e07f477e7726aa7ac6ceb513939aa2)、[f687d2c](https://github.com/LS3434/openwrt-sbe1v1k/commit/f687d2c2211c33d3cb7f1b206bc54b54ee65caec)、[bfb2941](https://github.com/LS3434/openwrt-sbe1v1k/commit/bfb2941d7c24eeda90263b170deccdd95b92b91e) |
| MLO 端末の Direct Switch 対応、切断した端末のフレームの扱い（方式を参考に書き直し） | ViKing | VIKINGYFY/immortalwrt の[コミット 7bc6567](https://github.com/VIKINGYFY/immortalwrt/commit/7bc656729fae85d3222559bb8602f0b912d58af8) |
| Direct Switch の上りに必要な受信形式 | Łukasz Szczur | LS3434/openwrt-sbe1v1k の[コミット 494fd54](https://github.com/LS3434/openwrt-sbe1v1k/commit/494fd548ccd20a50338458030e72aee78a42fb8c) |
| 受信ディスクリプターのサービスコード | JiaY-shi | LS3434/openwrt-sbe1v1k の[コミット 720f5ac](https://github.com/LS3434/openwrt-sbe1v1k/commit/720f5ac05e8bed52271e7cf79a81ad85729dfc9c) |
| 複数の無線で使う SSID の LuCI 表示 | Stepan Mazurov | [LuCI PR #8893](https://github.com/openwrt/luci/pull/8893) |
| 無線の配列形式（`list device`）への LuCI の対応 | Michael Pfeifroth | [LuCI PR #9040](https://github.com/openwrt/luci/pull/9040)（`wireless.js` の部分） |
| 270102 への適合、L2 オフロードの既定無効化、PPPoE MTU への追従、`ln6001-offload`、受信バッファ、信号強度、平均ビットレートの修正、LuCI のリンクごとの表示と MLO の切り替え | siteU | 本フォーク |

## English (about this fork)

A fork of [ikm-san/ln6001-community](https://github.com/ikm-san/ln6001-community) 270102 that integrates hardware offload with the Qualcomm PPE (Packet Processing Engine). The PPE, not the CPU, handles routing and NAT. Maintained by siteU. Please report problems to this fork.

### Version

`r0-396cb99-ppe-ds2-270102`

The Community Firmware page in LuCI labels every version string other than an official release as a test build. This fork is shown that way too.

### Scope

| Feature | Status |
| --- | --- |
| L3 offload (routing, NAT, PPPoE, IPv4 / IPv6) | Supported, disabled by default |
| L2 offload (bridging between wired LAN ports) | Implemented, not tested on hardware, disabled by default (`l2_offload` of `qcom-ppe`) |
| Wi-Fi | Supported. For downloads without Direct Switch, the CPU passes packets from the PPE to Wi-Fi, so some CPU load remains |
| Direct Switch (PPE and Wi-Fi without the CPU) | Supported for 5 GHz and 6 GHz uploads and downloads, follows hardware offloading |
| WAN upload rate limit | Supported, set with `ppe-limit` |
| MLO in LuCI | Shown and switched |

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

### Direct Switch (PPE and Wi-Fi without the CPU)

Passes packets between the PPE and the Wi-Fi chip (QCN9274) without the CPU. It runs while hardware flow offloading is selected in LuCI and stops when offloading is set to none.

| Item | Details |
| --- | --- |
| Bands | 5 GHz and 6 GHz. Not 2.4 GHz |
| Stations | Includes MLO stations on 5 GHz and 6 GHz. Not four-address (WDS) stations |
| Direction | Uploads and downloads. Downloads only when mesh, WDS or `multicast_to_unicast` off is configured |

### Individual settings (ln6001-offload)

LuCI turns offloading as a whole on and off. `ln6001-offload` changes single items while it is on.

```sh
ln6001-offload                # show the state
ln6001-offload ipv6 off       # turn an item off
ln6001-offload ipv6 on        # turn an item on
ln6001-offload reset          # restore the defaults
```

| Item | Traffic | Default | Path when off |
| --- | --- | --- | --- |
| `up`, `down` | To and from the internet | On | CPU |
| `ipv4`, `ipv6` | IPv4, IPv6 | On | CPU |
| `wired`, `wifi` | Without and with a Wi-Fi station | On | CPU |
| `ds-up` | Direct Switch uploads | On | PPE and CPU |
| `ds-down` | Direct Switch downloads | On | PPE and CPU |
| `ds-mlo` | Direct Switch for MLO stations | On | PPE and CPU |

A change applies to connected stations within about 2 seconds. The settings are kept after a reboot and after a `sysupgrade` that keeps settings.

#### Verification

```sh
ln6001-offload    # down_desc rises during downloads, up_desc during uploads, fault 0 is normal
```

With `fault 1`, Direct Switch has stopped and stays unavailable until a reboot.

#### Measurements

One LN6001, PPPoE, downloads over Wi-Fi. The firmware was a test build of 270102 + PPE + Direct Switch. CPU use is the average of four cores.

| Station | IP | Direct Switch | Throughput | CPU use |
| --- | --- | --- | --- | --- |
| PC (6 GHz, Wi-Fi 7, 320 MHz) | IPv4 | Off | 775-783 Mbps | 10-19% |
| Same | IPv4 | On | 837 Mbps | About 3% |
| Same | IPv6 | Off | 760 Mbps | 10-19% |
| Same | IPv6 | On | 795 Mbps | About 3% |
| iPhone (5 GHz, Wi-Fi 6, 80 MHz) | Not recorded | Off | Not recorded | About 8% |
| Same | Not recorded | On | Not recorded | About 1% |

Not tested: sustained load, 5 GHz uploads, mesh, WDS and recovery from a Wi-Fi firmware crash. The author of the IPQ9574 support marks it "Experimental, for testing only".

#### Changes while disabled

The Direct Switch patches also change the following while hardware offloading is off.

- ath12k reports its AP interfaces as destinations for flow offload
- Four-address (WDS) stations are excluded from hardware offload, and their WDS setup is applied again after authorization
- Receive buffers of the QCN9274 are mapped for DMA in both directions
- The PPE removes VLAN tags from packets to Wi-Fi
- The rings and 2,048 buffers of Direct Switch are allocated at boot

### MLO in LuCI

LuCI shows an SSID that uses several radios (`list device` in `wireless`) on each of them. The edit page turns MLO on and off.

| Page | Details |
| --- | --- |
| Network → Wireless | One row per radio, with the channel, frequency and BSSID of each link and the bands joined by MLO |
| MLO under Operating frequency on its edit page | On: joins the Wi-Fi 7 radios of the same chip (5 GHz and 6 GHz on the LN6001) in one SSID. Off: uses the same SSID on each radio separately. MLO and 6 GHz connections use WPA3 |
| Transmit power on its edit page | The value of each link |
| Disable, Enable and Remove on that page | Apply to all radios of the SSID |
| Status → Overview | The SSID on each radio, and each station once |

Signal and bitrate belong to the whole MLO connection, so every row shows the same values.

### Fixes since r0-396cb99-ppe-ds-270102

| Problem | Fix | Delivery |
| --- | --- | --- |
| Free memory falls while Direct Switch is in use | Reused receive buffers come from the slab instead of page fragments | Build and flash |
| The signal of MLO stations can read 0 dBm | The signal of a link without a measurement is left unset | Build and flash |
| LuCI shows an MLO SSID correctly on one radio only | It is shown on each radio | Script or build |
| LuCI cannot switch MLO | The operating frequency on the edit page has an MLO option | Script or build |
| The average bitrate is 0 or too low with a station above 3.2 Gbit/s | iwinfo calculates it in 32 bits | Script or build |

#### Updating LuCI without flashing

Replaces only the nine changed files of a running `r0-396cb99-*-270102`. It needs no reboot and does not disconnect Wi-Fi.

```sh
wget -qO /tmp/update https://raw.githubusercontent.com/site-u2023/ln6001-community/main/patches/luci-update/update && sh /tmp/update
```

To put the original files back:

```sh
wget -qO /tmp/update https://raw.githubusercontent.com/site-u2023/ln6001-community/main/patches/luci-update/update && sh /tmp/update restore
```

- It stops without a change when the version or a SHA256 does not match.
- The original files are kept in `/root/luci-update-old`.
- `sysupgrade` returns to the files of the flashed firmware.
- A build that contains the same changes is left alone.
- [patches/luci-update/README.md](patches/luci-update/README.md) lists the sources and licenses of the files.

### Faster Wi-Fi uploads (ppe-limit)

Uploads slow down when Wi-Fi clients send more than the line can carry. `ppe-limit` prevents this by limiting WAN transmission to 90% of the measured line rate with the port shaper of the PPE. SQM and CAKE run on the CPU. `ppe-limit` runs on the PPE.

The firmware does not include it. Use the [installation commands](#ppe-limit-install) above.

```sh
service ppe-limit auto 90    # measure the upload and limit it to this percentage (50-100, default 90)
service ppe-limit rate 600   # set the limit by hand (Mbps)
service ppe-limit on         # enable, kept after a reboot
service ppe-limit off        # disable, kept after a reboot
service ppe-limit status     # prints qdisc tbf and offloaded while active
```

`auto` sends up to about 1 GB to `speed.cloudflare.com` while measuring.

### Test results

One LN6001 on a PPPoE line.

| Item | Firmware | Result |
| --- | --- | --- |
| Downloads to Wi-Fi | 270101 + the PPE patches of this fork | Offloaded |
| 12 firewall reloads | Same | Offload continued |
| 8 hours 44 minutes of uptime | Same | No kernel errors |
| Wired LAN | 261231 + PPE patches | Offloaded |
| Direct Switch (5 GHz and 6 GHz downloads) | Test build of 270102 + PPE + Direct Switch | Working, see [Measurements](#measurements) |
| Direct Switch (6 GHz uploads) | Same | Completed 5 runs of minsoku.net and 6 runs of Speedtest |
| Free memory (25 minutes with Direct Switch) | The test build above + the receive buffer fix | From 444 MB to 429 MB, slab use constant at 115 MB. Before the fix, about 6.5 MB less every 5 minutes |
| MLO in Network → Wireless and Status → Overview | The test build above + the signal and LuCI fixes | SSID shown on 5 GHz and 6 GHz, signal around -40 dBm |
| MLO option and transmit power of each link in LuCI | Same, with the update script applied | Switched off and on again. 18 dBm on both links |

Not tested: MAP-E, DS-Lite, mesh, L2 offload, free memory over a long time with the receive buffer fix, Disable, Enable and Remove for an MLO SSID, the average bitrate fix and fetching the update script from GitHub.

### Mutually exclusive features

Packets handled by the PPE bypass the CPU, so these CPU features and hardware offload are mutually exclusive. Disable hardware offload to use any of them.

| Feature | PPE alternative |
| --- | --- |
| SQM (upload rate limit) | `ppe-limit` |
| SQM (download rate limit) | None |
| Suricata | None |
| Trusted Devices | None |

### Origin

Based on OpenWrt PR #24178 with published fixes. Each patch keeps its original author and sign-offs. See the [list of patches](patches/README.md#ppe-offload-this-fork).

| Change | Author | Source |
| --- | --- | --- |
| PPE hardware offload | Kenneth Kasilag | [OpenWrt PR #24178](https://github.com/openwrt/openwrt/pull/24178) |
| Hang on shutdown and cleanup after a failed setup | Timofey Maykov | [OpenWrt PR #25569](https://github.com/openwrt/openwrt/pull/25569), two of three patches |
| MTU, L3 tables, VLAN tag and frame limits | Robin L | [Comment on PR #24178](https://github.com/openwrt/openwrt/pull/24178#issuecomment-7966646183), [commit 19d7695](https://github.com/robinleblon/openwrt/commit/19d769597e54b2216a20c47e78260d21be68e076) |
| Stale hardware flows after a firewall reload | Akshay Kakatkar, JiaY-shi | LS3434/openwrt-sbe1v1k [commit f9e3426](https://github.com/LS3434/openwrt-sbe1v1k/commit/f9e34269406a286597b9e453cf5eec53538d1201) and [e78a316](https://github.com/LS3434/openwrt-sbe1v1k/commit/e78a316fb3453a19034f810f7e162d570a1ab41f), first reported by looong-cat in [issue #115](https://github.com/perceival/openwrt-flint3/issues/115) |
| Order of packets forwarded to Wi-Fi | Łukasz Szczur | Part of LS3434/openwrt-sbe1v1k [commit 3cb578d](https://github.com/LS3434/openwrt-sbe1v1k/commit/3cb578d0fa1c0e5d5fa790563083c3b2d7d2fb48) |
| Direct Switch | JiaY-shi | LS3434/openwrt-sbe1v1k commits [93f9a01](https://github.com/LS3434/openwrt-sbe1v1k/commit/93f9a01aa6790144f8cfd323de7c0fbe74a11581), [3f4c9f1](https://github.com/LS3434/openwrt-sbe1v1k/commit/3f4c9f1ac9da5e9419330f66438c613dfb29f84b), [eece1d8](https://github.com/LS3434/openwrt-sbe1v1k/commit/eece1d868c0583dc3181a62683744ad606aa4563), [26c5a80](https://github.com/LS3434/openwrt-sbe1v1k/commit/26c5a80957a4d2057038026411cd8bfed22a40dc), [a0cee58](https://github.com/LS3434/openwrt-sbe1v1k/commit/a0cee58c5a68213cd79f13c8b9e4c7ae8bbab519), [c344909](https://github.com/LS3434/openwrt-sbe1v1k/commit/c344909d0fd56d845d9d253b6857cf1dfb0f9b10) and [1a49197](https://github.com/LS3434/openwrt-sbe1v1k/commit/1a49197580d5551c56291010ec1c5070851d5025) |
| Direct Switch on IPQ9574, band selection and multi-link APs | Łukasz Szczur | LS3434/openwrt-sbe1v1k commits [e2b1e31](https://github.com/LS3434/openwrt-sbe1v1k/commit/e2b1e31b85e07f477e7726aa7ac6ceb513939aa2), [f687d2c](https://github.com/LS3434/openwrt-sbe1v1k/commit/f687d2c2211c33d3cb7f1b206bc54b54ee65caec) and [bfb2941](https://github.com/LS3434/openwrt-sbe1v1k/commit/bfb2941d7c24eeda90263b170deccdd95b92b91e) |
| Direct Switch for MLO stations and frames of departed stations (rewritten after this approach) | ViKing | VIKINGYFY/immortalwrt [commit 7bc6567](https://github.com/VIKINGYFY/immortalwrt/commit/7bc656729fae85d3222559bb8602f0b912d58af8) |
| Receive format needed for Direct Switch uploads | Łukasz Szczur | LS3434/openwrt-sbe1v1k [commit 494fd54](https://github.com/LS3434/openwrt-sbe1v1k/commit/494fd548ccd20a50338458030e72aee78a42fb8c) |
| Service code of the receive descriptor | JiaY-shi | LS3434/openwrt-sbe1v1k [commit 720f5ac](https://github.com/LS3434/openwrt-sbe1v1k/commit/720f5ac05e8bed52271e7cf79a81ad85729dfc9c) |
| SSIDs on several radios in LuCI | Stepan Mazurov | [LuCI PR #8893](https://github.com/openwrt/luci/pull/8893) |
| Lists of radios (`list device`) in LuCI | Michael Pfeifroth | [LuCI PR #9040](https://github.com/openwrt/luci/pull/9040), the `wireless.js` part |
| Adaptation to this tree, L2 off by default, negotiated PPPoE MTU, `ln6001-offload`, receive buffer, signal and average bitrate fixes, link details and the MLO option in LuCI | siteU | This fork |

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
