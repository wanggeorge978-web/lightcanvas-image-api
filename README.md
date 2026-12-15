# LightCanvas image API · Python quickstart

[简体中文](README.zh-CN.md) · [Try the prompt](https://lightcanvasai.com/en/image-generation-api/?preset=game&utm_source=github_starter) · [API reference](https://lightcanvasai.com/en/image-generation-api/?utm_source=github_starter#usage)

Generate a PNG from text, restyle a reference photo, or resume an interrupted download by job ID. One Python file, standard library only. The examples are maintained by the LightCanvas project.

[![Pixel-art greenhouse with golden windows, generated using LightCanvas](https://lightcanvasai.com/assets/gallery/sdk-python.png)](https://lightcanvasai.com/en/image-generation-api/?utm_source=github_starter#sdk)

_Example from our standard image endpoint. Try the same prompt with the command below. The composition varies between runs._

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

### Change the prompt

```sh
python lightcanvas.py text "A tiny robot in a hillside garden" --style watercolor --aspect 3:4 --out garden.png
```

Text prompts support `1:1`, `16:9`, `9:16`, `4:3` and `3:4`. Run `python lightcanvas.py text --help` to see the available styles.

### Restyle a photo

```sh
python lightcanvas.py remix greenhouse.png "Make it a winter scene at dawn" --strength medium --style watercolor --out winter.png
```

This uploads your image to LightCanvas. Only use images you have permission to process. Choose a static JPEG, PNG or WebP up to 8 MiB and 16 megapixels. The output is square. Use `--crop 0`, `50` or `100` to align the crop at the start, center or end of the long side. Intermediate values work too.

### Resume without submitting again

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

- Each eligible account currently gets 10 free standard API images per UTC day. Text and remix share this allowance. The client only requests `standard` quality. It cannot buy or spend HD credit.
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

[OpenAPI schema](https://lightcanvasai.com/assets/lightcanvas-openapi.json?v=2) · [Postman collection](https://lightcanvasai.com/assets/lightcanvas.postman_collection.json?v=2) · [Privacy](https://lightcanvasai.com/en/privacy/) · [Terms](https://lightcanvasai.com/en/terms/)
