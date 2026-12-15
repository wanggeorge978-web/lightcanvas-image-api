"""Generate standard images or resume a LightCanvas job. Requires Python 3.10+."""
import argparse
import base64
import getpass
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, HTTPRedirectHandler

API = "https://lightcanvasai.com/v1"
STYLES = "auto photo film anime watercolor paint oil pencil ink comic pixel vector render3d clay chibi".split()
ASPECTS = ("1:1", "16:9", "9:16", "4:3", "3:4")
REFERENCE_LIMIT = 8 * 1024 * 1024
PNG = b"\x89PNG\r\n\x1a\n"
SAMPLE = "A tiny teal greenhouse at midnight, golden windows, pixel art"
HINTS = {
    401: "Check your LightCanvas API key.",
    403: "Verify your email or sign in with Google on LightCanvas.",
    404: "Check the account and job ID. Results expire after one hour.",
    410: "The result expired.",
    413: "Use a smaller input image.",
    429: "Check usage. If quota remains, wait for the queue to clear.",
    503: "Service temporarily unavailable. Try again later.",
}


class ClientError(Exception):
    """Short messages that do not include the request, credentials or response body."""

    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def read_key():
    key = os.getenv("LIGHTCANVAS_API_KEY", "").strip()
    if not key and sys.stdin.isatty():
        key = getpass.getpass("LightCanvas API key (hidden): ").strip()
    if not re.fullmatch(r"lc_api_[A-Za-z0-9_-]{43}", key):
        raise ClientError("Set LIGHTCANVAS_API_KEY to your LightCanvas key, or run in a terminal.")
    return key


def validate_job(value):
    if not isinstance(value, str) or not re.fullmatch("[a-f0-9]{32}", value):
        raise ClientError("Expected a 32-character hexadecimal job ID.")
    return value


def reference(path):
    with path.open("rb") as stream:
        data = stream.read(REFERENCE_LIMIT + 1)
    if len(data) > REFERENCE_LIMIT:
        raise ClientError("Reference images must be 8 MiB or smaller.")
    if not (data.startswith((PNG, b"\xff\xd8\xff")) or
            (data.startswith(b"RIFF") and data[8:12] == b"WEBP")):
        raise ClientError("Use a JPEG, PNG or WebP reference image.")
    return base64.b64encode(data).decode("ascii")


class Client:
    user_agent = "LightCanvas-Example/1"

    def __init__(self, key):
        self.key = key
        self._open = build_opener(NoRedirect()).open

    def call(self, path, payload=None, *, image=False):
        # Submit at most once. Retrying POST /jobs could start a second image.
        data = json.dumps(payload).encode() if payload is not None else None
        req = Request(API + path, data, {
            "Authorization": "Bearer " + self.key, "User-Agent": self.user_agent,
            "Content-Type": "application/json", "Accept": "image/png" if image else "application/json",
        })
        limit = 16 * 1024 * 1024 if image else 65536
        try:
            with self._open(req, timeout=45) as res:
                body = res.read(limit + 1)
        except HTTPError as err:
            with err:
                try:
                    code = json.loads(err.read(4096)).get("error")
                except (ValueError, AttributeError):
                    code = None
            hint = HINTS.get(err.code, "Check the request and try again.")
            if code == "api_daily_limit":
                hint = "Free quota exhausted. It resets at 00:00 UTC."
            if code == "price_changed":
                hint = "Funding source changed. Check your pack or wallet before resuming."
            if code == "credits_required":
                hint = "No HD credits are available for this job."
            if code == "blocked":
                hint = "The content check declined this request."
            if code == "bad_photo":
                hint = "Use a static JPEG, PNG or WebP up to 8 MiB and 16 megapixels."
            raise ClientError(f"HTTP {err.code}. {hint}", status=err.code) from None
        except (OSError, URLError, HTTPException) as exc:
            note = " Check usage before resubmitting." if data else (
                " You can resume using the job ID." if path != "/usage" else " Retry the quota check."
            )
            raise ClientError("Connection interrupted." + note) from exc
        if len(body) > limit:
            raise ClientError("Response larger than expected.")
        if image:
            if not body.startswith(PNG) or not body.endswith(b"IEND\xaeB\x60\x82"):
                raise ClientError("The server did not return a complete PNG.")
            return body
        try:
            result = json.loads(body)
            if isinstance(result, dict):
                return result
        except ValueError:
            pass
        raise ClientError("Expected a JSON object.")

    def create(self, prompt, *, aspect="1:1", style="auto", photo=None, strength="medium", crop=50):
        prompt = prompt.strip()
        if not 1 <= len(prompt) <= 600:
            raise ClientError("Write a prompt of 1 to 600 characters.")
        if style not in STYLES or aspect not in ASPECTS:
            raise ClientError("Unknown style or aspect ratio.")
        body = dict(mode="text", prompt=prompt, style=style, quality="standard", aspect=aspect)
        if photo is not None:
            if aspect != "1:1" or strength not in ("light", "medium", "strong") or not 0 <= crop <= 100:
                raise ClientError("Remix uses 1:1, a supported strength and crop from 0 to 100.")
            body.update(mode="remix", image=reference(Path(photo)), strength=strength, crop=crop)
        return validate_job(self.call("/jobs", body).get("id"))

    def download(self, job_id, output=None, wait=900):
        job_id = validate_job(job_id)
        destination = Path(output or f"lightcanvas-{job_id}.png")
        if destination.exists():
            raise ClientError("Output already exists. Choose another --out path.")
        until = time.monotonic() + wait
        while time.monotonic() < until:
            info = self.call("/jobs/" + job_id)
            state = info.get("state")
            if state == "done":
                png = self.call("/results/" + job_id, image=True)
                with destination.open("xb") as file:
                    file.write(png)
                return destination
            if state == "failed":
                raise ClientError("Generation failed. Check usage before trying again.")
            if state not in ("queued", "running"):
                raise ClientError("Unknown job state.")
            time.sleep(2)
        raise ClientError("Stopped waiting. Resume this job instead of starting another one.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True, dest="command")
    commands.add_parser("usage", help="Show the free quota without submitting an image")
    for action, help_text in (
        ("text", "Create a standard PNG from a text prompt"),
        ("remix", "Upload and reimagine a photo you can use"),
        ("resume", "Check a job and save its output without resubmitting"),
    ):
        sub = commands.add_parser(action, help=help_text)
        sub.add_argument("--out", type=Path, help="Save to a new .png file")
        if action == "resume":
            sub.add_argument("job_id")
        else:
            if action == "remix":
                sub.add_argument("photo", type=Path, help="Reference image to upload to LightCanvas")
                sub.add_argument("--strength", choices=("light", "medium", "strong"), default="medium")
                sub.add_argument("--crop", type=int, default=50)
                sub.add_argument("prompt")
            else:
                sub.add_argument("prompt", nargs="?", default=SAMPLE)
                sub.add_argument("--aspect", choices=ASPECTS, default="1:1")
            sub.add_argument("--style", choices=STYLES, default="auto")
    args = parser.parse_args()
    if getattr(args, "out", None) and (args.out.suffix.lower() != ".png" or args.out.exists()
                                      or not args.out.parent.is_dir()):
        raise ClientError("Use an unused .png filename in an existing folder.")
    client = Client(read_key())
    if args.command == "usage":
        usage = client.call("/usage")
        print(f"UTC {usage['day_utc']} | {usage['remaining']}/{usage['limit']} standard images left")
        if not usage.get("eligible"):
            print("Verify your email or sign in with Google to activate the free quota.")
        return
    if args.command == "resume":
        job = validate_job(args.job_id)
    elif args.command == "remix":
        job = client.create(args.prompt, photo=args.photo, strength=args.strength, crop=args.crop,
                            style=args.style)
    else:
        job = client.create(args.prompt, style=args.style, aspect=args.aspect)
    print(f"Job ID: {job}\nResume: python lightcanvas.py resume {job}", flush=True)
    print("Saved", client.download(job, args.out).resolve())


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("Stopped locally. If a job ID was printed, you can still resume it.")
    except (OSError, ClientError, KeyError) as exc:
        sys.exit(str(exc) if isinstance(exc, ClientError) else "Could not complete the operation. Check the file and job ID.")
