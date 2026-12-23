# Why does my 48 px PNG icon look only 16 px wide?

[简体中文](PNG-BOUNDS.zh-CN.md) · [Inventory example](README.md#from-a-csv-to-a-game-inventory)

Our crab and potion started on identical square canvases. In a 48 px inventory slot the crab looked tiny. A first pass at trimming transparent pixels barely changed it. A few pixels near the edges had an alpha of **4 out of 255**. That was enough to make the crop almost as wide as the file.

## See the jump from 4 to 5

1. [Open the crop preview with the crab selected](https://lightcanvasai.com/en/free-transparent-png-generator/?utm_source=gh_bounds#png-bounds). Leave padding at 0. This uses a published example, with no sign-in or generation request.
2. Move **Alpha threshold** to 4. On a desktop you can use the arrow keys for small steps. The crop measures **895 × 895**.
3. Move one step to 5. The crop drops to **299 × 255**. At 12 it measures **298 × 254**. Watch the outline around the claws.
4. Switch to the lantern. At 5 the box is still **548 × 895**. At 12 it measures **200 × 424**. Inspect the glow before deciding which crop to keep.

Use the threshold to find the rectangle. Keep the alpha values inside it. Erasing every low-alpha pixel would damage details such as translucent glass. For an animation, check the shared pivot across frames before trimming anything separately.

## From the source rectangle to a 48 px slot

Here are the measured bounding boxes at alpha **≥ 12**. In the middle column, the entire canvas fits the slot. The last column fits the trimmed rectangle with **3 px padding per side** on its longest axis. All dimensions below are width × height in pixels.

| Original sample | Measured box | On full canvas | After fitting |
|---|---:|---:|---:|
| [Crab](https://lightcanvasai.com/assets/gallery/transparent-crab.png) | 298 × 254 | 16 × 14 | **42 × 36** |
| [Potion](https://lightcanvasai.com/assets/gallery/transparent-potion.png) | 244 × 449 | 13 × 24 | **23 × 42** |
| [Chest](https://lightcanvasai.com/assets/gallery/transparent-chest.png) | 348 × 357 | 19 × 19 | **41 × 42** |
| [Lantern](https://lightcanvasai.com/assets/gallery/transparent-lantern.png) | 200 × 424 | 11 × 23 | **20 × 42** |

The crab starts at `298 × 48 ÷ 896 ≈ 16` px wide. After trimming, it gets `48 − 2 × 3 = 42` px. Its proportional height becomes `254 × 42 ÷ 298 ≈ 36` px. These are predicted box dimensions. Edge smoothing can affect how many pixels appear lit on a real display.

[Try the same four icons in PNG Icon Inspector on itch.io](https://ironforge-assets.itch.io/png-icon-inspector). The free tool uses 48 px, 3 px padding and alpha 12 by default. Compare at actual game size and switch between light and dark backgrounds before exporting. It also has an offline ZIP. The LightCanvas web crop above measures padding in source pixels, while the inspector measures padding in output pixels.

## Reproduce locally in Python

Save the original crab link above as `transparent-crab.png` next to [inspect_icons.py](inspect_icons.py). Use Python 3.10+ and Pillow. Only this optional example needs Pillow. The API client and batch runner still use the standard library.

```sh
python -m pip install Pillow
python inspect_icons.py transparent-crab.png
python inspect_icons.py --slot 48 --pad 3 --alpha 4 5 12 -- transparent-crab.png
python -m unittest test_inspect_icons
```

The first two inspector commands give the same output. The `--` ends the list of thresholds. Add more filenames after it to compare several images. To print one JSON line per readable file, pass `--json` before the filenames. For example, the following command inspects the two demo files if you saved both.

```sh
python inspect_icons.py --json --alpha 12 -- transparent-crab.png transparent-lantern.png
```

`bounds` is `[left, top, width, height]` from the upper-left pixel. An empty result means no pixel reached the threshold. Invalid files are reported separately on stderr and the script continues with exit status 1. It reads static PNGs up to 12 MiB, 16 million pixels and 8192 px on either side. Measurements use 8-bit alpha. It never writes to your PNGs, sends data or calls the image API.

These are our own public LightCanvas examples. [Start with the potion prompt](https://lightcanvasai.com/en/free-transparent-png-generator/?utm_source=gh_bounds#demo-tide-potion) to make another icon. New outputs will have different bounds.
