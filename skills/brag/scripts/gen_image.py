"""Generate one landscape still with OpenAI image generation.

  python3 gen_image.py <out.png> "<prompt>" [model] [--project .] [--dry-run]

Reads the key from the file named by BRAG_OPENAI_KEY_FILE (default ~/.config/brag/openai-key); never prints it.
THIS SPENDS MONEY. It runs only when BRIEF.md carries an approved line for OpenAI under "Spend approved"
(for example: "Spend approved: up to $5 for OpenAI images"). --dry-run makes no network call, spends nothing,
needs no key and prints the request shape, so it also runs without the approval and says what a live run would do.
Gemini was tried first and returned 402 (prepaid credits depleted), 2026-10-23.
"""
import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import spend_gate

ENDPOINT = "https://api.openai.com/v1/images/generations"
SERVICE = "OpenAI"


def approved(brief_text):
    """True if BRIEF.md has a clear approved line for OpenAI."""
    return spend_gate.approved(brief_text, SERVICE)


def build_request(prompt, model):
    body = {"model": model, "prompt": prompt, "size": "1536x1024", "quality": "high", "n": 1}
    return ENDPOINT, body


def post(url, body, key):
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
    )
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("prompt")
    ap.add_argument("model", nargs="?", default="gpt-image-2")
    ap.add_argument("--project", default=".")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    proj = Path(a.project)
    brief = (proj / "BRIEF.md").read_text() if (proj / "BRIEF.md").exists() else ""
    ok = approved(brief)
    url, body = build_request(a.prompt, a.model)
    key_path = Path(os.environ.get("BRAG_OPENAI_KEY_FILE", str(Path.home() / ".config/brag/openai-key")))
    if a.dry_run:
        print("DRY RUN: no network call, nothing spent.")
        print(f"POST {url}")
        print(f"header Authorization: Bearer <key from {key_path}, not shown>")
        print(json.dumps(body, indent=2))
        print(f"would write {a.out}")
        print(f"spend gate: {'approved line found' if ok else 'NO approved OpenAI line under Spend approved in BRIEF.md; a live run would be refused'}")
        return 0
    if not ok:
        print('REFUSED: BRIEF.md has no approved line for OpenAI under "Spend approved". Write the cost estimate, get the go-ahead, then record it (references/spend-gate.md).')
        return 2
    if not key_path.exists():
        print(f"REFUSED: key file {key_path} not found")
        return 2
    key = key_path.read_text().strip()
    t0 = time.time()
    try:
        d = post(url, body, key)
    except urllib.error.HTTPError as e:
        sys.exit(f"{a.out}: HTTP {e.code} {json.loads(e.read() or b'{}').get('error', {}).get('message', '')[:200]}")
    except (urllib.error.URLError, KeyError, ValueError) as e:
        sys.exit(f"{a.out}: {type(e).__name__}: {e}")
    Path(a.out).write_bytes(base64.b64decode(d["data"][0]["b64_json"]))
    print(f"{a.out} {time.time() - t0:.0f}s usage={d.get('usage')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())