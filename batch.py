"""Turn a LightCanvas CSV into named PNGs. Preview is offline. Python 3.10+."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

from lightcanvas import ASPECTS, Client, ClientError, PNG, STYLES, read_key, validate_job


FIELDS = ["id", "prompt", "aspect", "style"]
SAFE_NAME = re.compile("[a-z0-9][a-z0-9_-]{0,62}")
RESERVED = re.compile("con|prn|aux|nul|com[0-9]|lpt[0-9]")
COST_MILLS = 4
MAX_ROWS = 1000


def parse(path):
    """Validate the entire list before contacting the API."""
    if path.stat().st_size > 4 * 1024 * 1024:
        raise ClientError("CSV is too large. Split into smaller lists.")
    items = {}
    with path.open(encoding="utf-8-sig", newline="") as csvfile:
        rows = csv.reader(csvfile, strict=True)
        if next(rows, []) != FIELDS:
            raise ClientError("Expected a UTF-8 CSV with columns id,prompt,aspect,style.")
        for row in rows:
            if not row:
                continue
            label = f"CSV line {rows.line_num}"
            if len(row) != 4:
                raise ClientError(f"{label} needs four fields.")
            name, prompt, aspect, style = (cell.strip() for cell in row)
            if not SAFE_NAME.fullmatch(name) or RESERVED.fullmatch(name) or name in items:
                raise ClientError(f"{label} needs a unique lowercase filename ID (a-z, 0-9, _, -).")
            if not 1 <= len(prompt) <= 600 or "\x00" in prompt:
                raise ClientError(f"{label} needs a prompt of 1 to 600 characters.")
            if aspect not in ASPECTS or style not in STYLES:
                raise ClientError(f"{label} has an unknown aspect ratio or style.")
            items[name] = dict(mode="text", prompt=prompt, aspect=aspect, style=style)
            if len(items) > MAX_ROWS:
                raise ClientError(f"Split the list into files with at most {MAX_ROWS} rows.")
    if not items:
        raise ClientError("No data rows in CSV.")
    return items


def checksum(data):
    return hashlib.sha256(data).hexdigest()


def durable_write(handle, data):
    handle.write(data)
    handle.flush()
    os.fsync(handle.fileno())


def save(path, state, *, initial=False):
    data = json.dumps(state, sort_keys=True).encode()
    if initial:
        # Only one process can first claim this ID. An interrupted POST stays locked.
        with path.open("xb") as handle:
            durable_write(handle, data)
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        durable_write(tmp, data)
    os.replace(tmp.name, path)


def inspect(out, name, spec):
    image = out / (name + ".png")
    record = out / (name + ".json")
    signature = checksum(json.dumps(spec, sort_keys=True).encode())
    if image.is_symlink() or record.is_symlink():
        raise ClientError(f"{name}: refusing a symbolic link.")
    if not record.exists():
        if image.exists():
            raise ClientError(f"{name}: untracked PNG. Choose a different output folder.")
        return image, record, {"signature": signature}
    state = json.loads(record.read_text(encoding="utf8"))
    if not isinstance(state, dict) or state.get("signature") != signature:
        raise ClientError(f"{name}: input or quality changed. Use a new ID or output folder.")
    if "job" not in state:
        raise ClientError(f"{name}: interrupted submission. Check usage before any manual retry.")
    validate_job(state["job"])
    if image.exists():
        if not 0 < image.stat().st_size <= 16 * 1024 * 1024 or checksum(image.read_bytes()) != state.get("sha256"):
            raise ClientError(f"{name}: PNG differs from receipt. Move it aside to resume.")
        state["local"] = True
    return image, record, state


def check_allowance(client, source):
    usage = client.call("/usage")
    if source == "free":
        if usage.get("eligible") is not True:
            raise ClientError("Verify your email or sign in with Google before using the free API.")
        if not usage.get("remaining", 0):
            raise ClientError("Paused at the daily limit. Resume after 00:00 UTC. No switch to HD.")
    else:
        if usage.get("hd_source") != source:
            raise ClientError("Requested HD source unavailable. No switch to another source.")
        if source == "wallet" and usage.get("hd_unit_mills") != COST_MILLS:
            raise ClientError("Wallet price changed. Review current pricing before continuing.")


def execute(items, out, client, *, source="free", cap=None):
    if source not in ("free", "pack", "wallet") or (source != "free" and not cap):
        raise ClientError("HD requires an explicit image cap and a funding source.")
    if cap is not None and not 1 <= cap <= MAX_ROWS:
        raise ClientError("Enter a positive cap up to 1,000.")
    jobs = {}
    for name, fields in items.items():
        spec = dict(fields, quality="standard" if source == "free" else "hd", expected_source=source)
        image, record, state = inspect(out, name, spec)
        jobs[name] = spec, image, record, state
    pending = sum("job" in row[3] and not row[3].get("local") for row in jobs.values())
    saved = sum(bool(row[3].get("local")) for row in jobs.values())
    new = len(items) - pending - saved
    planned = new if cap is None else min(new, cap)
    print(f"{len(items)} rows | {saved} saved | {pending} to resume | up to {planned} new | {source}")
    if source == "wallet":
        print(f"Maximum new spend: US$ {planned * COST_MILLS / 1000:.3f} from enabled prepaid wallet.")
    if source == "pack":
        print(f"Maximum new spend: {planned} HD pack credits.")
    if client is None:
        print("Offline preview. No submissions. Add --run to start.")
        return
    out.mkdir(parents=True, exist_ok=True)
    submitted = 0
    # Finish existing downloads first to reduce the chance of expiration.
    for name in sorted(jobs, key=lambda k: "job" not in jobs[k][3]):
        spec, image, record, state = jobs[name]
        if state.get("local"):
            continue
        if "job" not in state:
            if submitted >= planned:
                print("Reached this run's cap. Reuse the same output folder to continue.")
                break
            check_allowance(client, source)
            save(record, state, initial=True)
            try:
                payload = dict(spec)
                if source == "free":
                    payload.pop("expected_source")
                receipt = client.call("/jobs", payload)
                state["job"] = validate_job(receipt.get("id"))
            except ClientError as error:
                # Only clear a definite rejection. A lost response may mean work started.
                if error.status in (400, 401, 402, 403, 409, 413, 429):
                    record.unlink()
                raise
            save(record, state)
            submitted += 1
        print(f"Downloading {name}.png", flush=True)
        with tempfile.TemporaryDirectory(dir=out) as temp:
            path = client.download(state["job"], Path(temp) / "result.png")
            data = path.read_bytes()
            if not data.startswith(PNG) or not data.endswith(b"IEND\xaeB\x60\x82"):
                raise ClientError("Incomplete PNG. Resume the existing job.")
            state["sha256"] = checksum(data)
            save(record, state)
            with image.open("xb") as handle:
                durable_write(handle, data)
    print(f"{pending + submitted} PNGs downloaded this run.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--out", type=Path, help="default: output/<list name>")
    parser.add_argument("--run", action="store_true", help="submit jobs and resume downloads")
    limits = parser.add_mutually_exclusive_group()
    limits.add_argument("--limit", type=int, help="standard only, at most N new images")
    limits.add_argument("--hd-pack", type=int, metavar="N", help="spend up to N prepaid HD pack credits")
    limits.add_argument("--hd-wallet", type=int, metavar="N", help="up to N HD images, US$0.004 each from enabled wallet")
    args = parser.parse_args()
    source = "pack" if args.hd_pack is not None else "wallet" if args.hd_wallet is not None else "free"
    cap = {"pack": args.hd_pack, "wallet": args.hd_wallet, "free": args.limit}[source]
    items = parse(args.csv)
    out = args.out or Path("output") / args.csv.stem
    if out.is_symlink():
        raise ClientError("Choose a local output directory, not a symbolic link.")
    client = Client(read_key()) if args.run else None
    if client:
        client.user_agent = "LightCanvas-Batch/1"
    execute(items, out, client, source=source, cap=cap)


if __name__ == "__main__":
    try:
        main()
    except ClientError as exc:
        sys.exit(str(exc))
    except (OSError, ValueError, csv.Error):
        sys.exit("Check the CSV, output permissions and saved receipts. No automatic retry.")
    except KeyboardInterrupt:
        sys.exit("Stopped. Keep the output directory to resume safely.")
