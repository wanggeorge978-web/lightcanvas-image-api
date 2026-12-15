# LightCanvas AI · Batch image generation

[简体中文](BATCH.zh-CN.md) · [Live examples and CSV builder](https://lightcanvasai.com/en/batch-ai-image-generation/?utm_source=github_starter) · [API reference](https://lightcanvasai.com/en/image-generation-api/?utm_source=github_starter#usage) · [Pricing](https://lightcanvasai.com/en/pricing/)

Turn a list of art tasks into named PNGs, one REST job at a time. This is a client-side queue. No installation or paid subscription is required. Use Python 3.10+ in the extracted folder. On macOS or Linux the command may be `python3`.

## 1. Check a list offline

```sh
python -m unittest -v
python batch.py game-items.csv
```

Try the other included lists too.

| List | Frame | Purpose | Review before delivery |
| --- | --- | --- | --- |
| game-items.csv | 1:1 | Inventory icons with shared materials | Check at 48 px and [remove the background](https://lightcanvasai.com/en/free-background-remover/?utm_source=github_starter) if needed |
| product-sets.csv | 4:3 | Empty studio sets for product photos | Place the real product, check perspective and shadows |
| episode-covers.csv | 16:9 | Series key art with headline space | Add final copy in a [thumbnail editor](https://lightcanvasai.com/en/free-youtube-thumbnail-maker/) and check on a phone |

A UTF-8 CSV has the four columns `id,prompt,aspect,style`. IDs should start with a lowercase ASCII letter or digit and contain up to 63 lowercase letters, digits, hyphens or underscores. Each ID must be unique. The CSV builder joins the subject and shared direction in the prompt column. Prompts have a 600 character limit. The client validates at most 1,000 rows per list. Use separate output directories for separate creative briefs.

## 2. Test one standard image

[Get a key](https://lightcanvasai.com/en/account/?intent=api#api) after Google sign-in or email verification. Enter it at the hidden terminal prompt or supply it through a protected LIGHTCANVAS_API_KEY environment variable. Keep it out of the CSV, browser, source code and repository.

```sh
python batch.py game-items.csv --run --limit 1
```

Look in `output/game-items/`. Keep the JSON receipt beside each PNG. Review the first image, adjust the other rows as needed and continue.

```sh
python batch.py game-items.csv --run
```

One successful standard image uses one of the 10 daily API images per verified account, shared by text and photo jobs. This batch script generates from text. It checks the remaining quota before each new request, then stops at zero until you run it again after 00:00 UTC. It never upgrades to HD automatically. A common prompt guides the style but does not guarantee identical proportions or matching characters. Result PNGs have backgrounds unless separately processed.

## Keep the original and export a transparent PNG

Start in an empty folder for a one-item trial. The first command checks the list offline. The second submits at most one new standard image.

```sh
python batch.py game-items.csv --transparent
python batch.py game-items.csv --run --limit 1 --transparent
```

Look for `output/game-items/tide-potion.png` and `output/game-items/transparent/tide-potion.png`. Review both on light and dark backgrounds. The export removes the background at the original resolution. Glass reflections, hair and fine details may need retouching. The foreground is extracted after generation.

Already have the original and its JSON receipt? Within one hour of completion, run the following in the same folder with the same account and list.

```sh
python batch.py game-items.csv --run --export-only
```

This command only exports missing cutouts of saved originals. It never submits a new image or uploads a local file. Keep the same `--out` if you chose one. Omit the HD and limit options. When a file has expired, use the [web editor](https://lightcanvasai.com/en/free-background-remover/?utm_source=github_starter) with your saved image. If you want to generate the rest of the list, use `--run --transparent` instead.

The [REST export](https://lightcanvasai.com/en/image-generation-api/?utm_source=github_starter#transparent) is `POST /v1/results/{id}/transparent` with the usual Bearer token and an empty request body. Each successful text or remix job costs its normal rate, even if no subject can be isolated. The export itself never deducts a second image or money. On 409 wait for the job, on 429 wait for Retry-After, and on 422 review the original. Do not retry the generation to retry an export.

## 3. Resume safely

- Use the same list, output directory, funding mode and account. The script checks PNG hashes and skips saved files. It retrieves known job IDs before submitting new rows.
- Download within one hour. After a network error or busy queue, run the same command again. If a submission timed out before a job ID arrived, the script deliberately leaves a receipt without a job ID. Check usage before deciding whether to retry that row with a new ID. No blind retry is sent.
- Keep receipts private. Each contains a job ID, a fingerprint of the settings and, after download, the file hash. No API key or prompt is written to a receipt. The CSV itself contains your prompts.
- If a file is damaged, move the bad PNG aside and rerun with its receipt. An expired or failed job cannot be recovered this way. Use a new ID to deliberately request a new image.
- Do not launch multiple clients against one output folder. A changed prompt, aspect ratio or billing source for a completed ID requires a different destination or ID.

## Optional paid HD

Preview these commands **without** `--run`. Add that flag only when you intend to spend existing credits or prepaid balance. The cap applies to new submissions **each time you run the command**.

```sh
python batch.py game-items.csv --out output/hd-pack --hd-pack 3
python batch.py game-items.csv --out output/hd-wallet --hd-wallet 3
```

The first command previews up to three HD pack credits. The second previews up to US$0.012 from your enabled wallet at US$0.004 per successful image. A pack of 1,000 credits costs US$3.49. Packs take priority. If a pack remains, wallet mode stops. When the selected funding source is unavailable, the script stops without switching sources. It cannot purchase or top up your balance. HD gets priority after the current job. Do not assume a fixed delivery time.

## What reaches the service

The client contacts https://lightcanvasai.com/v1/usage, /v1/jobs, /v1/jobs/{id} and /v1/results/{id}. Optional cutouts use /v1/results/{id}/transparent. Each request uses the normal API authorization header. The user agent LightCanvas-Batch/2 lets the site count successful batch-client images separately. The local file path and CSV IDs are not submitted. See the [privacy notice](https://lightcanvasai.com/en/privacy/) and [terms](https://lightcanvasai.com/en/terms/).
