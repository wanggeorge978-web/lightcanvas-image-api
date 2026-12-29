# 轻画 AI · 免费生图 API 与批量工作流

[English](README.md) · [免登录试画像素温室](https://lightcanvasai.com/zh-hans/free-ai-image-generator/?preset=game&utm_source=github_starter) · [查看同款 API 代码](https://lightcanvasai.com/zh-hans/image-generation-api/?preset=game&utm_source=github_starter) · [接口说明](https://lightcanvasai.com/zh-hans/image-generation-api/?utm_source=github_starter#usage)

支持文生图、图生图、导出透明 PNG、查询额度和恢复下载。用单图客户端，或加上批量脚本按 CSV 清单生成整组图片。两者都只用 Python 标准库。这个项目由 LightCanvas 团队维护。

[![用 LightCanvas 生成的夜景像素温室](https://lightcanvasai.com/assets/gallery/sdk-python.png)](https://lightcanvasai.com/zh-hans/free-ai-image-generator/?preset=game&utm_source=github_starter)

图中是下方 Python 命令生成的示例。点图可打开 16∶9 像素画预设，其中多写了配色和小径的位置。试试把温室换成夜间车站，再对比构图。

## 从第一张图片开始

需要 Python 3.10 或更高版本。点击 **Code → Download ZIP**，解压后在目录里打开终端。部分 macOS 或 Linux 系统需要把 `python` 换成 `python3`。

想先确认脚本能用，可以运行离线测试。模拟响应无需联网，也不需要账号。

```sh
python -m unittest -v
```

要生成真实图片，请先用 Google 登录或完成邮箱验证，再[领取 LightCanvas API 密钥](https://lightcanvasai.com/zh-hans/account/?intent=api&utm_source=github_starter#api)。脚本会在终端提示输入，输入时不显示密钥。部署时可以通过密钥管理服务注入环境变量 `LIGHTCANVAS_API_KEY`。不要把密钥直接写进代码、终端命令、网页前端或公开的 Issue。

```sh
python lightcanvas.py usage
python lightcanvas.py text --aspect 16:9 --out greenhouse.png
```

第一行查询剩余额度。第二行用内置的像素温室提示词提交一个任务，先输出任务编号，再轮询并下载图片。文件同名时会停止，避免覆盖已有作品。

## 用一张清单批量生成游戏道具

<a href="https://lightcanvasai.com/zh-hans/batch-ai-image-generation/?utm_source=github_starter#game-items">
  <img src="https://lightcanvasai.com/assets/gallery/tide-potion-cut.png" width="150" alt="潮汐药水">
  <img src="https://lightcanvasai.com/assets/gallery/brass-compass-cut.png" width="150" alt="黄铜罗盘">
  <img src="https://lightcanvasai.com/assets/gallery/treasure-chest-cut.png" width="150" alt="航海宝箱">
</a>

一行对应一个素材编号和一条提示词。上面的三件道具由轻画 AI 生成，再用[免费抠图工具](https://lightcanvasai.com/zh-hans/free-background-remover/?utm_source=github_starter#demo-brass-compass)去背景。下面的命令会保留原图，另存一份透明 PNG。需要完整背景的场景图可以省略 `--transparent`。

```sh
python batch.py game-items.csv
python batch.py game-items.csv --run --limit 1 --transparent
python batch.py game-items.csv --run --transparent
```

第一条命令离线检查整张表。后两条需要密钥，先生成一张标准图，再跳过已保存的图片完成剩余任务。每个已验证账号每天有 10 张免费标准 API 图，文生图与图生图共用，UTC 零点重置。以上命令在当天额度用完后停止。断点续传、回执和可选的高清额度见[批量生图指南](BATCH.zh-CN.md)。

在 `output/game-items/` 下找原图，在 `output/game-items/transparent/` 下找透明图。放进游戏前，在深色和浅色背景上分别检查反光与细小边缘。

如果已经保存了原图，抠图时中断，请保留原图和对应的 JSON 回执。生成完成后一小时内，在同一个目录执行以下命令。

```sh
python batch.py game-items.csv --run --export-only
```

脚本只补取缺少的透明图，全程不提交新生图任务。[透明 PNG 接口](https://lightcanvasai.com/zh-hans/image-generation-api/?utm_source=github_starter#transparent)使用同一账号已完成的任务，去背景不另扣额度或余额。本地照片和已过下载时限的原图可用[网页版抠图](https://lightcanvasai.com/zh-hans/free-background-remover/?utm_source=github_starter)。

[在线制作游戏道具、商品背景或系列封面的 CSV](https://lightcanvasai.com/zh-hans/batch-ai-image-generation/?utm_source=github_starter#builder) · [下载三张透明 PNG 样图](https://lightcanvasai.com/assets/lightcanvas-game-icons.zip?v=1)

[在 48 像素下检查游戏图标的轮廓与留白](https://lightcanvasai.com/zh-hans/how-to-make-game-icons/?utm_source=github_starter)

**为什么 48 像素的格子里，螃蟹只有 16 像素宽？** [跟着 4 张样图检查 PNG 的透明边缘](PNG-BOUNDS.zh-CN.md)。用浏览器就能重现实验，也可以用可选的 Python 脚本批量检查本机文件。无需密钥，不占生图额度。

## 换成中文提示词

[同一只橘色机器人，为什么头顶长出了叶子？](robot-color/README.zh-CN.md) 看三组配色提示词生成的九张原图，再[对照 24、48、96 像素下的图标](robot-color/icon-test.md)，看看缩小后还能认出哪些细节。

```sh
python lightcanvas.py text "山坡花园里，一只琥珀色小机器人正给雏菊浇水" --style watercolor --aspect 3:4 --out garden.png
```

文生图支持 `1:1`、`16:9`、`9:16`、`4:3` 和 `3:4`。用 `python lightcanvas.py text --help` 查看风格列表。

## 用刚才的图做图生图

```sh
python lightcanvas.py remix greenhouse.png "改成冬日清晨，玻璃屋顶覆着薄雪" --strength medium --style watercolor --out winter.png
```

这条命令会把参考图上传到 LightCanvas，请使用有权处理的图片。支持静态 JPEG、PNG、WebP，文件最大 8 MiB，最多 1600 万像素。图生图会裁成正方形，`--crop` 取 0 到 100，分别从长边的起点到终点选取裁剪位置，默认 50 居中。

## 关闭终端后继续取图

把 `JOB_ID` 换成上次打印的任务编号，使用同一个会员账号的密钥。

```sh
python lightcanvas.py resume JOB_ID --out recovered.png
```

| 操作 | 接口 | API 额度变化 |
| --- | --- | --- |
| 查额度 | `GET /v1/usage` | 不扣 |
| 提交文生图或图生图 | `POST /v1/jobs` | 预留 1 张，失败退回 |
| 查任务状态 | `GET /v1/jobs/{id}` | 不额外扣 |
| 下载成功的 PNG | `GET /v1/results/{id}` | 不额外扣 |

## 使用限制和常见问题

- 每个已验证账号每天可免费生成 10 张标准 API 图片，文生图和图生图共用。本页命令都使用 `standard`。只有在批量脚本中明确指定 `--run` 和 `--hd-pack N` 或 `--hd-wallet N`，才会使用已有高清包或预付余额。两个脚本都不能购买或自动充值。
- 生成成功后一小时内请下载到本地。其他人仅凭任务编号无法下载。
- 请求超时时，服务器有可能已经接收任务。先用任务编号查询，未拿到编号时先查额度。脚本不会自动重提生图请求。
- 如果排队已满，稍后重试。当天用完免费额度后，等到 UTC 零点刷新。网站内容规则同样适用。
- 终端会显示任务编号，命令历史可能保留写在命令行的提示词。请勿提交机密信息。

## 在自己的 Python 项目里调用

```python
from lightcanvas import Client, read_key

client = Client(read_key())
job = client.create("海雾中一艘红色帆船", aspect="4:3", style="ink")
print(job, flush=True)
png_file = client.download(job)
```

已有 OpenAI SDK 的开发者可以看 [Python 和 Node.js 示例](https://lightcanvasai.com/zh-hans/image-generation-api/?utm_source=github_starter#sdk)。请使用 LightCanvas 的密钥和接口地址。兼容接口每次支持一张标准文生图，有参考图时请使用任务接口。

[OpenAPI 规范](https://lightcanvasai.com/assets/lightcanvas-openapi.zh-hans.json?v=2) · [Postman 集合](https://lightcanvasai.com/assets/lightcanvas.postman_collection.json?v=4) · [隐私说明](https://lightcanvasai.com/zh-hans/privacy/) · [使用条款](https://lightcanvasai.com/zh-hans/terms/)
