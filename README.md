# WCE.HardBan 共享黑名单板

仅供模组 WCE.HardBan（创意工坊 3849568375）房主端自动上报与读取，用户无需手动操作。

## 目录

- `reports/YYYYMMDD.txt`：当天上报板。北京时间 0 点由文件名自然切换到新文件，旧文件只读留存，不做删除（GitHub Actions 的 cron 最小 5 分钟且经常延迟，准点清理做不到，换新文件可以做到准点）。
- 模组读取范围：当天 + 前一天，两天的板子合并去重。

## 行格式

```
WCEHB|v1|steamId|hostHash|unixTime|玩家名|违规原因|签名
```

- `steamId`：违规者 SteamID64。
- `hostHash`：上报房主的匿名指纹（SteamID64 的 SHA256 前 12 位），不含明文。
- `签名`：`HMAC-SHA256(内置密钥, "v1|steamId|hostHash|unixTime|玩家名|违规原因")` 的前 16 位十六进制。

读取端只有同时满足以下条件才采用一行：

1. 以 `WCEHB|v1|` 开头且字段数正确；
2. 签名校验通过（过滤掉非本模组写入、手改、伪造的行）；
3. 同一 SteamID 被至少 2 个不同 `hostHash` 上报；
4. 上报时间在 7 天内。

## 读取通道

`raw.githubusercontent.com` 与 `cdn.jsdelivr.net` 在部分网络下不可达，模组统一走 GitHub API：

```
GET https://api.github.com/repos/bujiumeng/wce-hardban-shared/contents/reports/YYYYMMDD.txt
Accept: application/vnd.github.raw
```
