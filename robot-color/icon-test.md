# Would you keep the leaves? · 这对叶子要留吗？

At normal zoom, start with the smallest row. Which robot would you recognize on a crowded inventory screen? All three rows use the same two square files. Only the display size changes.

先从最小的一行看起。在放满道具的背包里，你能认出哪一台？每行用的都是同一对原图，只改变显示尺寸。建议使用默认缩放比例。

| CSS px | A1 | B2 |
|:--|:--:|:--:|
| **24** | <img src="original1.webp" alt="A1, robot with a two-leaf sprout on its helmet" width="24" height="24"> | <img src="placed2.webp" alt="B2, robot with a rounded helmet and orange ear covers" width="24" height="24"> |
| **48** | <img src="original1.webp" alt="A1, robot with a two-leaf sprout on its helmet" width="48" height="48"> | <img src="placed2.webp" alt="B2, robot with a rounded helmet and orange ear covers" width="48" height="48"> |
| **96** | <img src="original1.webp" alt="A1, robot with a two-leaf sprout on its helmet" width="96" height="96"> | <img src="placed2.webp" alt="B2, robot with a rounded helmet and orange ear covers" width="96" height="96"> |

## What survives at 48? · 缩到 48 还剩什么？

- **A1.** The two leaves on the helmet span about 113 pixels across the 896-pixel square. At 48 pixels wide that gives the pair about **6 pixels**. The pattern on the near earpiece only has about **2 pixels** across. Click the [original](original1.webp) and look for the orange slice.
- **B2.** The forehead is clear and the sprout stays inside the glass. The boots also turned orange. [Open the original](placed2.webp).
- **Try it on your own image.** Measure the width of a detail on the source. Multiply by the displayed image width and divide by the source width. Include any padding in the source width. This estimates its size before resampling. The two pictures also differ in pose, scale and lighting.

A1 的头顶双叶宽约 113 像素，原图宽 896。缩成 48 像素时，双叶合起来只剩约 **6 像素**，耳罩上的橘子切面只剩约 **2 像素**。B2 的头盔轮廓更简洁，嫩芽留在了玻璃罐里，靴子也染上了橘色。两张图的姿势、构图和光线都有变化，适合用来选设计。

**自己算一下**　局部宽度 × 显示宽度 ÷ 原图宽度。留白也要算进原图宽度。结果是估算值，缩图算法和屏幕像素密度也会影响观感。

[See the three prompts and nine results](README.md) · [中文实验记录](README.zh-CN.md) · [Try your PNGs at 48 px](https://lightcanvasai.com/en/how-to-make-game-icons/?utm_source=gh_48_en#sprite-sheet) · [用自己的 PNG 试排](https://lightcanvasai.com/zh-hans/how-to-make-game-icons/?utm_source=gh_48_zh#sprite-sheet)

The LightCanvas AI team generated these examples with Ming. AI assisted with writing. 图片由轻画 AI 团队使用 Ming 生成，文字有 AI 辅助。
