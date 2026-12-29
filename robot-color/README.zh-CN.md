# 我写的是橘色，为什么机器人的头顶长出了叶子？

[English](README.md)　·　[免费试做机器人](https://lightcanvasai.com/zh-hans/free-ai-image-generator/?preset=robot&utm_source=gh_robot_zh)　·　[九张图的提示词清单](prompts.csv)

[缩到 24、48、96 像素，看看哪台还认得出来](icon-test.md)

在轻画 AI 的一个角色草稿里，我们只想画一台奶白和橘色的陶瓷机器人，模型却给它做了顶橘子帽。为了看清哪些词值得改，我们写了三版英文提示词，各生成三次，下面保留全部九张。

**自己试一次**　打开[机器人示例](https://lightcanvasai.com/zh-hans/free-ai-image-generator/?preset=robot&utm_source=gh_robot_zh)，保留三维渲染风格和方形画幅。中文示例会预填。要复现实验，把输入框换成下面任意一段英文，点免费生成。标准网页文生图免注册。

## A · 给整个机器人配色

| A1 | A2 | A3 |
|:--:|:--:|:--:|
| [![头长两片叶子，耳罩上有橘子切面的机器人](original1.webp)](original1.webp) | [![橘皮花纹的头盔上长出两片叶子](original2.webp)](original2.webp) | [![奶白头盔顶有一小块橘色和一片叶子](original3.webp)](original3.webp) |

三张的头顶都有叶子。放大第一张，耳罩上还有一片橘子切面的花纹。

```text
A palm-sized cream and tangerine ceramic explorer robot tending to a small sprout inside a glass terrarium. Rounded forms, charming expressive eyes, mint studio background, miniature diorama, soft shadows.
```

## B · 把颜色写到具体部件上

| B1 | B2 | B3 |
|:--:|:--:|:--:|
| [![橘色耳罩的机器人，右侧有一株幼苗](placed1.webp)](placed1.webp) | [![微笑的机器人，左侧是圆形玻璃罐](placed2.webp)](placed2.webp) | [![橘色手套扶着玻璃罐的机器人](placed3.webp)](placed3.webp) |

这次保留了两处 tangerine，三张都有橘色耳罩和手，叶子只出现在玻璃罐里。没有指定颜色的靴子也染上了橘色。

```text
A palm-sized ceramic explorer robot with a cream body, tangerine ear covers and tangerine hands tending to a small sprout inside a glass terrarium. Rounded forms, charming expressive eyes, mint studio background, miniature diorama, soft shadows.
```

## C · 保留部件，换一个色名

| C1 | C2 | C3 |
|:--:|:--:|:--:|
| [![背着背包俯身照看幼苗的机器人](amber1.webp)](amber1.webp) | [![琥珀色双手放在玻璃罩上的陶瓷玩偶](amber2.webp)](amber2.webp) | [![头盔有凸起面板的琥珀色耳罩机器人](amber3.webp)](amber3.webp) |

把两处 tangerine 都换成 amber，釉色更偏金黄，三张头顶同样都没有叶子。

```text
A palm-sized ceramic explorer robot with a cream body, amber ear covers and amber hands tending to a small sprout inside a glass terrarium. Rounded forms, charming expressive eyes, mint studio background, miniature diorama, soft shadows.
```

## 下一张怎么改

做果园吉祥物，可以保留 A 的橘子帽。要做一套统一配色的图标，先用 B 的写法，把主体、耳罩和手分别指定颜色。想试青色，只改 B 里两处 `tangerine` 为 `teal`，观察靴子会不会一起变色。

**实验范围**　轻画 AI 网页，Ming-Image 0.2 Design，标准画质，3D 渲染，1∶1，独立随机种子。九张均保留原构图，PNG 无损转换为 WebP。只数机器人头顶有没有叶子，玻璃罐里的幼苗不算。每组仅三张，A 和 B 的句式也不同，无法由此推算通用成功率。

## 用现有批量脚本试验

在[项目根目录](../)运行第一行，只离线检查 [CSV](prompts.csv)。第二行是可选的单张实测，需自己的 API 密钥，会占用一张标准 API 免费额度。

```sh
python batch.py robot-color/prompts.csv
python batch.py robot-color/prompts.csv --run --limit 1
```

图片由轻画 AI 团队使用本站生成。本文写作使用了 AI 辅助。
