# 为什么 48 像素的背包格里，螃蟹图标只剩 16 像素宽？

[English](PNG-BOUNDS.md) · [批量生成游戏道具的例子](README.zh-CN.md#用一张清单批量生成游戏道具)

把螃蟹和药瓶拖进同样大的格子，螃蟹比预想的小了一圈。我们裁了一次透明边，几乎没用。检查原图才发现，靠近画布边缘还有几个很淡的点，Alpha 值只有 **4/255**。肉眼很难看见它们，程序却把它们一起框进去了。

## 在网页上复现，只需要把滑块挪一格

1. [打开轻画 AI 的螃蟹裁剪示例](https://lightcanvasai.com/zh-hans/free-transparent-png-generator/?utm_source=gh_bounds#png-bounds)。这是现成的样图，免登录，不提交生图任务。将四周留白保持在 0。
2. 把**透明度阈值（Alpha）**调到 4。用电脑时，选中滑块后可以用键盘左右键微调。此时裁剪框有 **895 × 895** 像素。
3. 把数值加到 5，裁剪框会缩到 **299 × 255**。再调到 12，只剩 **298 × 254**。留意钳子外沿有没有被切掉。
4. 换到灯笼样图，阈值为 5 时框还有 **548 × 895**，到 12 才收紧到 **200 × 424**。如果你想保留灯光，请先看清光晕有没有被裁掉。

这里用阈值找出矩形范围，框内像素保留原来的透明度。直接把所有较淡的像素擦掉，很容易连玻璃和阴影一起伤到。走路或攻击动画还有一个额外问题，逐帧单独裁剪可能改变支点，先检查每帧是否要共用同一画布。

## 4 张透明 PNG 放进同一个背包格

下表按 Alpha ≥ 12 实测。原图直接等比缩进 48 像素的方格时，四周的空白也跟着缩小。最后一列先按主体裁剪，再用最长边两端各留 3 像素的方式放进格子。尺寸均为宽 × 高，单位为像素。

| 可下载的原图 | 裁剪范围 | 整张缩放后主体 | 裁剪再缩放后主体 |
|---|---:|---:|---:|
| [螃蟹](https://lightcanvasai.com/assets/gallery/transparent-crab.png) | 298 × 254 | 16 × 14 | **42 × 36** |
| [药瓶](https://lightcanvasai.com/assets/gallery/transparent-potion.png) | 244 × 449 | 13 × 24 | **23 × 42** |
| [宝箱](https://lightcanvasai.com/assets/gallery/transparent-chest.png) | 348 × 357 | 19 × 19 | **41 × 42** |
| [灯笼](https://lightcanvasai.com/assets/gallery/transparent-lantern.png) | 200 × 424 | 11 × 23 | **20 × 42** |

以螃蟹为例，原来的主体宽度是 `298 × 48 ÷ 896 ≈ 16`。裁剪后最长边能用上 `48 − 2 × 3 = 42`，按比例算出高度是 `254 × 42 ÷ 298 ≈ 36`。这里算的是边界框，实际显示出来的边缘还会受到缩放算法影响。

[在 itch.io 打开免费的 PNG 图标检查器](https://ironforge-assets.itch.io/png-icon-inspector)，默认就是这组设置。可以直接预览游戏内大小，切换深浅底色，再把整组图标打包下载。它也提供离线版。注意，轻画网页裁剪器的留白以原图为单位，检查器的留白以最终格子的像素为单位。

## 在本地用 Python 批量测量

把上表的螃蟹原图另存为 `transparent-crab.png`，与 [inspect_icons.py](inspect_icons.py) 放在同一目录。在 Python 3.10 或以上版本运行以下命令。只有这个可选检查器依赖 Pillow，原有生图客户端和批量脚本仍然只用标准库。

```sh
python -m pip install Pillow
python inspect_icons.py transparent-crab.png
python inspect_icons.py --slot 48 --pad 3 --alpha 4 5 12 -- transparent-crab.png
python -m unittest test_inspect_icons
```

两条检查命令的结果相同。`--` 表示阈值已经列完，后面可以放多个文件名。如已下载螃蟹和灯笼两张原图，下面这条命令会为每个读取成功的文件输出一行 JSON。

```sh
python inspect_icons.py --json --alpha 12 -- transparent-crab.png transparent-lantern.png
```

`bounds` 依次为左上角的横坐标、纵坐标、宽、高。结果为空说明没有像素达到阈值。遇到坏文件时会单独提示，继续处理其他文件，最后返回状态码 1。仅支持 12 MiB 以内、最多 1600 万像素且单边不超过 8192 像素的静态 PNG，按 8 位 Alpha 测量。全程只读，不联网、不调用生图接口，也不修改原图。

上面的四张图均来自轻画 AI 自己的公开样例。[打开药瓶的提示词](https://lightcanvasai.com/zh-hans/free-transparent-png-generator/?utm_source=gh_bounds#demo-tide-potion)可以做一张自己的图标。新图的边界会有差异。
