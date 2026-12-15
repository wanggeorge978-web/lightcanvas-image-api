# 轻画 AI 批量生图工具包

[在线清单与九张样图](https://lightcanvasai.com/zh-hans/batch-ai-image-generation/?utm_source=github_starter) · [API 文档](https://lightcanvasai.com/zh-hans/image-generation-api/?utm_source=github_starter#usage) · [查看价格](https://lightcanvasai.com/zh-hans/pricing/)

用 Python 3.10 或更高版本，在解压后的目录运行。只用标准库。程序逐个提交文生图任务，每张 PNG 保存好再提交下一张。macOS 或 Linux 有时需用 python3。

## 先离线检查

```sh
python -m unittest -v
python batch.py game-items.csv
```

| 清单文件 | 画幅 | 用途 | 交付前检查 |
| --- | --- | --- | --- |
| game-items.csv | 1:1 | 航海游戏道具 | 缩到 48 像素检查辨识度，需要透明 PNG 时再[去背景](https://lightcanvasai.com/zh-hans/free-background-remover/?utm_source=github_starter) |
| product-sets.csv | 4:3 | 电商活动空展台 | 放入商品实拍图，核对透视、接触阴影和包装 |
| episode-covers.csv | 16:9 | 系列视频主视觉 | 在[封面工具](https://lightcanvasai.com/zh-hans/free-youtube-thumbnail-maker/)排版，再检查手机小图 |

CSV 为 UTF-8，首行是 id,prompt,aspect,style。编号以小写英文字母或数字开头，最长 63 个字符，可使用小写英文字母、数字、短横线和下划线，不可重复。每行完整提示词最多 600 个字符。网页会先将主体描述和共用画风合并到 prompt 一列。工具每份清单最多检查 1,000 行。不同项目请分目录保存。

## 先免费试一张，确认后再跑剩下的

[用 Google 登录或验证邮箱后领取密钥](https://lightcanvasai.com/zh-hans/account/?intent=api#api)。收到终端提示后输入密钥，屏幕上不会显示，也可用受保护的 LIGHTCANVAS_API_KEY 环境变量。不要把密钥贴进网页、CSV、源码或公开仓库。

```sh
python batch.py game-items.csv --run --limit 1
```

在 output/game-items/ 查看结果。保留 PNG 旁的 JSON 回执，确认画风后继续执行。

```sh
python batch.py game-items.csv --run
```

每个已验证账号每天 10 张免费标准 API 图片，文生图与图生图共用。脚本每次提交前检查余额，用完自动停止。到 UTC 零点重置后，用原命令继续。不会自动切换高清。统一画风不能保证角色、尺寸或细节完全一致，仍需逐图验收。

## 原图和透明 PNG 一起保存

在新目录下先用一件游戏道具试试。第一行离线检查，第二行最多新生成一张标准图。

```sh
python batch.py game-items.csv --transparent
python batch.py game-items.csv --run --limit 1 --transparent
```

打开 `output/game-items/tide-potion.png` 看原图，再打开 `output/game-items/transparent/tide-potion.png` 看去背景结果。脚本在生成完成后提取主体，沿用原尺寸。试试深色和浅色背景，检查反光、毛发和细小边缘。

已有原图和 JSON 回执时，在生成完成后一小时内用同一账号、同一清单和同一目录执行下面的命令。

```sh
python batch.py game-items.csv --run --export-only
```

此命令只补导已有原图对应的透明 PNG，不提交生图，不回传本地图片。指定过 `--out` 就继续指定原目录，不用填写张数或高清参数。任务过期后可用已保存的图片在[网页工具](https://lightcanvasai.com/zh-hans/free-background-remover/?utm_source=github_starter)里抠图。确认想继续生成清单里的剩余图片时，改用 `--run --transparent`。

[透明 PNG 生图 API](https://lightcanvasai.com/zh-hans/image-generation-api/?utm_source=github_starter#transparent) 使用 `POST /v1/results/{id}/transparent`，沿用原账号的 Bearer 密钥，请求体留空。成功出图按原定方式扣额度或余额。即使主体不明确、抠图失败，原图订单依然有效。导出不另扣费。409 请等任务完成，429 请按 Retry-After 等待，422 请检查原图。要重试抠图时不要重复提交生图。

## 断点恢复和重复提交

- 使用原账号、原输出文件夹和相同的扣费方式。脚本核对已有 PNG 的摘要，跳过已完成项。有任务编号的先下载，之后再提交新行。
- 下载需在生成后 1 小时内完成。遇到排队或网络故障，尽快重跑原命令。若提交时中断且未取到任务编号，脚本保留无编号回执并暂停。先核对用量，确实要再出一张才换新编号。
- 回执含任务编号、设置摘要和下载后的文件摘要，不写提示词或密钥。清单本身含提示词，请和回执一起妥善保管。
- 文件损坏时移开原 PNG，保留回执再运行。任务失败或结果过期后无法续传，改用新编号才会重新出图。多份程序请勿同时写同一目录。改变已完成条目的画风、画幅或扣费方式时，请另选编号或目录。

## 可选的付费高清

以下两条只预览，确认愿意消耗已有图片包或预存余额后才另加 --run。每次执行的上限只计算本次新提交的图片。

```sh
python batch.py game-items.csv --out output/hd-pack --hd-pack 3
python batch.py game-items.csv --out output/hd-wallet --hd-wallet 3
```

第一条最多用 3 个高清图片包额度，1,000 张图片包售价 US$3.49。第二条从已启用的预付余额按每张成功图 US$0.004 计算，最多 US$0.012。图片包优先，有包时余额模式会停下。选定的扣费方式不再可用时也会停下，不会自动充值或改用另一种方式。高清在当前任务结束后优先，不承诺固定出图时间。

## 数据说明

脚本只连接 lightcanvasai.com 的用量、提交、状态查询、结果下载与透明图导出接口，使用标准 API 密钥鉴权。客户端标记 LightCanvas-Batch/2 用于单独统计批量脚本成功出图量。不会上传文件路径或本地清单编号。详见[隐私说明](https://lightcanvasai.com/zh-hans/privacy/)和[使用条款](https://lightcanvasai.com/zh-hans/terms/)。
