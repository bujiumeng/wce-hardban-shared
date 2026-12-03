# WCE.HardBan 共享黑名单板（公开仓库）

https://github.com/bujiumeng/wce-hardban-shared

本仓库是公开仓库，任何人都可以直接点开查看每一行板子内容。它只服务于一个用途：让装了模组 WCE.HardBan（创意工坊条目 3849568375）的房主互相告知「谁因为什么被拉黑」，房主端自动上报与读取，玩家与房主都不需要手动操作。

## 用途

- 房主把自己**本机已经判定要拉黑**的玩家写进当天板子，其他装了同一模组的房主读到后一起拉黑，避免同一个人在 A 房被封、换到 B 房继续搞。
- 只传「谁、什么原因、哪个房主判的」。不传聊天记录、不传坐标、不传存档、不传任何账号密码。
- 不是云控：模组不会执行仓库里的任何指令，只按固定格式读数据。

## 拉取与上报频率

| 情况 | 拉取间隔 | 上报 |
| --- | --- | --- |
| 未配置 token（默认） | 5 分钟一次 | 不上报（只读） |
| 配置了 `share-token.txt` | 30 秒一次 | 可以上报 |

未配置 token 时用 5 分钟，是因为 GitHub 未认证接口限额是 60 次/小时，30 秒一轮（每小时 240 次）会直接被限流。配置 fine-grained token（只给本仓库 Contents 读写）后限额 5000 次/小时，30 秒一轮完全够用。

## 目录

- `reports/YYYYMMDD.txt`：当天板子。北京时间 0 点由文件名自然切换到新文件，旧文件只读留存、不做删除。GitHub Actions 的 cron 最小 5 分钟且经常延迟，准点清理做不到，换新文件可以做到准点。
- 模组读取范围：当天 + 前一天两块板，合并去重。

## 行格式

```
WCEHB|v1|playerId|hostHash|unixTime|玩家名|违规原因|签名
```

- `playerId`：违规者的存档身份 ID（模组本地拉黑用的是同一个键）。
- `hostHash`：上报房主的匿名指纹（其身份 ID 的 SHA256 前 12 位）。
- `签名`：`HMAC-SHA256(内置密钥, "v1|playerId|hostHash|unixTime|玩家名|违规原因")` 的前 16 位十六进制。

读取端只有同时满足以下条件才采用一行：

1. 以 `WCEHB|v1|` 开头且字段数正确；
2. 签名校验通过（过滤掉非本模组写入、手改、伪造的行）；
3. 同一 `playerId` 被至少 2 个不同 `hostHash` 上报；
4. 上报时间在 3 天内（板子只保留当天与前一天）。

白名单优先：房主白名单里的玩家即使上了板也不处理。

## 为什么键不是 SteamID64

游戏服务端不保留可信 SteamID：登录时自报的 UOSUID 在 UOS 校验完成后就丢弃，服务端只留有存档身份 ID。所以共享板用身份 ID 作为键，和本地黑名单同级——删档/换档可以绕过，这一点不隐瞒。

## 读取通道

`raw.githubusercontent.com` 与 `cdn.jsdelivr.net` 在部分网络下不可达（实测连接被重置），模组统一走 GitHub API：

```
GET https://api.github.com/repos/bujiumeng/wce-hardban-shared/contents/reports/YYYYMMDD.txt
Accept: application/vnd.github.raw
```
