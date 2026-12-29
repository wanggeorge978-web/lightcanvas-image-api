# LightCanvas AI · Free image API and batch generation

[简体中文](README.zh-CN.md) · [Try the greenhouse in your browser, no sign-up](https://lightcanvasai.com/en/free-ai-image-generator/?preset=game&utm_source=github_starter) · [Get the matching API code](https://lightcanvasai.com/en/image-generation-api/?preset=game&utm_source=github_starter) · [API reference](https://lightcanvasai.com/en/image-generation-api/?utm_source=github_starter#usage)

Generate a PNG from text, restyle a reference photo, or export a transparent PNG from either result. Resume interrupted downloads by job ID. Use one Python file for single jobs or add the CSV runner for a series. Both use only the standard library. The examples are maintained by the LightCanvas project.

[![Pixel-art greenhouse with golden windows, generated using LightCanvas](https://lightcanvasai.com/assets/gallery/sdk-python.png)](https://lightcanvasai.com/en/free-ai-image-generator/?preset=game&utm_source=github_starter)

_The Python command below produced this example. Click the image to open a 16∶9 pixel-art variation with a palette and a path. Try replacing the greenhouse with a night train station._

## Try it locally

Use Python 3.10 or newer. Download the files with **Code → Download ZIP** and open a terminal in the extracted folder. On macOS or Linux, use `python3` if needed.

Run this first to test the client with simulated responses. No account or network is needed.

```sh
python -m unittest -v
```

For a real image, [create a LightCanvas key](https://lightcanvasai.com/en/account/?intent=api&utm_source=github_starter#api). Sign in with Google or verify your email first. The terminal will ask for your key without displaying it. For unattended use, inject `LIGHTCANVAS_API_KEY` from a secret store. Do not paste keys into your source, shell history, a browser bundle, or an issue.

```sh
python lightcanvas.py usage
python lightcanvas.py text --aspect 16:9 --out greenhouse.png
```

The second command sends “A tiny teal greenhouse at midnight, golden windows, pixel art” to LightCanvas. It prints the job ID before polling. The script saves the PNG without overwriting an existing file.

## From a CSV to a game inventory

<a href="https://lightcanvasai.com/en/batch-ai-image-generation/?utm_source=github_starter#game-items">
  <img src="https://lightcanvasai.com/assets/gallery/tide-potion-cut.png" width="150" alt="Potion bottle">
  <img src="https://lightcanvasai.com/assets/gallery/brass-compass-cut.png" width="150" alt="Brass compass">
  <img src="https://lightcanvasai.com/assets/gallery/treasure-chest-cut.png" width="150" alt="Treasure chest">
</a>

Each row supplies an asset ID and a prompt. The three example items above were generated with LightCanvas and processed with the [background remover](https://lightcanvasai.com/en/free-background-remover/?utm_source=github_starter#demo-brass-compass). The commands below save both versions. For backgrounds or full scenes, leave out `--transparent`.

```sh
python batch.py game-items.csv
python batch.py game-items.csv --run --limit 1 --transparent
python batch.py game-items.csv --run --transparent
```

The first command validates the entire CSV offline. The next two need a key. They generate one standard image, then complete the list while skipping finished files. Each verified account gets 10 standard API images per UTC day across text and image inputs. These commands stop at the daily cap. See [the batch guide](README.batch.md) for receipts, recovery and optional HD limits.

Look in `output/game-items/` for the originals and `output/game-items/transparent/` for the cutouts. Check reflections and fine details against light and dark surfaces before adding the icons to a game.

If export stalls after the original arrives, keep the image and its JSON receipt together. Within one hour of generation, run this in the same folder.

```sh
python batch.py game-items.csv --run --export-only
```

This retrieves only missing cutouts of saved originals. It submits no new image jobs. The [transparent PNG endpoint](https://lightcanvasai.com/en/image-generation-api/?utm_source=github_starter#transparent) uses the completed job from the same account. Background removal costs no extra image or balance. For a local file or a result past the download window, use the [web editor](https://lightcanvasai.com/en/free-background-remover/?utm_source=github_starter).

[Build a CSV for game items, product sets or episode covers](https://lightcanvasai.com/en/batch-ai-image-generation/?utm_source=github_starter#builder) · [Download the three transparent PNGs](https://lightcanvasai.com/assets/lightcanvas-game-icons.zip?v=1)

[Check the silhouette and padding of game icons at 48 px](https://lightcanvasai.com/en/how-to-make-game-icons/?utm_source=github_starter)

**Why does a 48 px icon look only 16 px wide?** [Measure four PNGs and fix the margins](PNG-BOUNDS.md). Reproduce the effect in your browser or inspect a local batch with an optional Python script. No generation jobs or API key needed.

## Change the prompt

[Why did our orange robot grow leaves?](robot-color/README.md) Compare nine outputs from three color prompts. [View the same icons at 24, 48 and 96 pixels](robot-color/icon-test.md) before trying a new prompt.

```sh
python lightcanvas.py text "A tiny robot in a hillside garden" --style watercolor --aspect 3:4 --out garden.png
```

Text prompts support `1:1`, `16:9`, `9:16`, `4:3` and `3:4`. Run `python lightcanvas.py text --help` to see the available styles.

## Restyle a photo

```sh
python lightcanvas.py remix greenhouse.png "Make it a winter scene at dawn" --strength medium --style watercolor --out winter.png
```

This uploads your image to LightCanvas. Only use images you have permission to process. Choose a static JPEG, PNG or WebP up to 8 MiB and 16 megapixels. The output is square. Use `--crop 0`, `50` or `100` to align the crop at the start, center or end of the long side. Intermediate values work too.

## Resume without submitting again

If you closed the terminal after receiving a job ID, substitute that ID for `JOB_ID` below. Use a key for the same LightCanvas account.

```sh
python lightcanvas.py resume JOB_ID --out recovered.png
```

| Operation | Endpoint | Free API quota |
| --- | --- | --- |
| Check remaining quota | `GET /v1/usage` | No image |
| Start text or remix | `POST /v1/jobs` | 1 slot reserved, released on failure |
| Check status | `GET /v1/jobs/{id}` | No additional image |
| Download a completed PNG | `GET /v1/results/{id}` | No additional image |

## Limits and errors

- Each eligible account currently gets 10 free standard API images per UTC day. Text and remix share this allowance. The single-image command and the examples on this page use `standard` quality. Only an explicit `--hd-pack N` or `--hd-wallet N` with `--run` in the batch client can spend existing HD credits or prepaid funds. Neither client can purchase credits.
- Download within one hour of completion. Keep a local copy. Job IDs alone do not grant access.
- A request timeout may mean the server accepted the job. Check your usage before resubmitting. The client never automatically retries a job submission.
- If the queue is full, wait and retry. If the daily allowance has run out, it resets at 00:00 UTC. Content rules apply.
- The script prints the job ID, not the key. Shells may retain command-line prompts in their history. Avoid confidential inputs.

## Integrate with another app

```python
from lightcanvas import Client, read_key

client = Client(read_key())
job = client.create("A red sailboat in sea mist", aspect="4:3", style="ink")
print(job, flush=True)
png_file = client.download(job)
```

For [OpenAI SDK examples in Python and Node.js](https://lightcanvasai.com/en/image-generation-api/?utm_source=github_starter#sdk), use a LightCanvas key and our base URL. The compatibility endpoint supports one standard text-to-image PNG per call. Use the jobs endpoint for reference images.

[OpenAPI schema](https://lightcanvasai.com/assets/lightcanvas-openapi.json?v=3) · [Postman collection](https://lightcanvasai.com/assets/lightcanvas.postman_collection.json?v=4) · [Privacy](https://lightcanvasai.com/en/privacy/) · [Terms](https://lightcanvasai.com/en/terms/)
