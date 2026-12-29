# We asked for a color. Why did the robot grow leaves?

[简体中文](README.zh-CN.md) · [Try the robot prompt](https://lightcanvasai.com/en/free-ai-image-generator/?preset=robot&utm_source=gh_robot_en) · [Download the nine-row CSV](prompts.csv)

[Compare two robots at 24, 48 and 96 pixels](icon-test.md)

We wanted a cream ceramic robot with a bit of orange. One of our early LightCanvas images put a tangerine on its head. Would the fruit go away if we kept the color word but gave it a specific job? We ran three versions three times each. All nine fresh results are below.

**Try one.** Open the [free image generator with the robot preset](https://lightcanvasai.com/en/free-ai-image-generator/?preset=robot&utm_source=gh_robot_en). Leave 3D render and square selected. Generate the first version or paste any prompt below. Standard text to image works without signing in.

## A · Describe the whole robot

| A1 | A2 | A3 |
|:--:|:--:|:--:|
| [![Small robot with two leaves and a citrus slice on its earpiece](original1.webp)](original1.webp) | [![Glossy orange peel helmet with leaves](original2.webp)](original2.webp) | [![Cream helmet with a small orange patch and a leafy stem](original3.webp)](original3.webp) |

A leaf appeared on the head in all three tries. Look closely at the first ear cover. It even has a citrus slice.

```text
A palm-sized cream and tangerine ceramic explorer robot tending to a small sprout inside a glass terrarium. Rounded forms, charming expressive eyes, mint studio background, miniature diorama, soft shadows.
```

## B · Give each color a place

| B1 | B2 | B3 |
|:--:|:--:|:--:|
| [![Cream robot with orange ear covers and a small plant at the right](placed1.webp)](placed1.webp) | [![Smiling robot next to a round terrarium on the left](placed2.webp)](placed2.webp) | [![Robot holding a glass terrarium with orange hands](placed3.webp)](placed3.webp) |

We kept the word “tangerine” twice. All three robots kept the orange ear covers and hands. The leaves stayed in the terrarium. The boots also picked up the orange.

```text
A palm-sized ceramic explorer robot with a cream body, tangerine ear covers and tangerine hands tending to a small sprout inside a glass terrarium. Rounded forms, charming expressive eyes, mint studio background, miniature diorama, soft shadows.
```

## C · Keep the same parts and change the hue

| C1 | C2 | C3 |
|:--:|:--:|:--:|
| [![Robot wearing a backpack leaning over a sprout](amber1.webp)](amber1.webp) | [![Cream toy with amber hands on a glass dome](amber2.webp)](amber2.webp) | [![Round helmet with a raised panel and glossy amber earpieces](amber3.webp)](amber3.webp) |

Changing both instances of “tangerine” to “amber” produced a more golden glaze. The leaves stayed off the helmet in all three.

```text
A palm-sized ceramic explorer robot with a cream body, amber ear covers and amber hands tending to a small sprout inside a glass terrarium. Rounded forms, charming expressive eyes, mint studio background, miniature diorama, soft shadows.
```

## Which version would you ship?

For an orchard mascot, the leaves in A give the robot a silhouette of its own. For a set of icons with assigned colors, start with B. Try changing both copies of `tangerine` in B to `teal`. Check the boots as well as the hands.

**Scope.** LightCanvas web, Ming-Image 0.2 Design, standard quality, 3D render, square format and independent random seeds. All PNGs were converted losslessly to WebP. We counted leaves on the helmet only. Three attempts per version and the change of phrasing between A and B are too little evidence for a general success rate.

## Reuse the batch file

From the [repository root](../), the first line checks the [CSV](prompts.csv) offline. The optional second line uses your API key to request up to one new image from the standard free allowance.

```sh
python batch.py robot-color/prompts.csv
python batch.py robot-color/prompts.csv --run --limit 1
```

The LightCanvas team generated these examples on our own service. AI assisted with writing.
