# /// script
# dependencies = ["pillow"]
# ///
"""Minimal PixelLab MCP HTTP client for generating and downloading Party Street assets."""

import base64
import json
import re
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKEN = (ROOT / ".env.pixellab").read_text().strip().split("=", 1)[1]
MCP_URL = "https://api.pixellab.ai/mcp"

# Unified 32-color Party Street palette (cohesive indie 16-bit RPG: Cuenca + Airport + Outback + Dark Manor)
PALETTE = [
    "#17142e", "#1f1b3a", "#2e2850", "#4a436e", "#6e6896", "#9990c2",
    "#fff3d5", "#ffffff", "#ffe8a3", "#ffce5a", "#f09840", "#cf5d3c",
    "#ff657e", "#c93856", "#7a2442", "#bf9aff",
    "#63efd3", "#2bb39b", "#146e66", "#91bcff", "#4c8bd4", "#284d8c",
    "#a3cf62", "#5d9948", "#32613b", "#223d30",
    "#f7cfb0", "#d99b72", "#a36340", "#61392b",
    "#8e9ab0", "#525c75",
]


def call_tool(name: str, arguments: dict | None = None, timeout: int = 120) -> dict:
    payload = {
        "jsonrpc": "2.0",
        "id": int(time.time() * 1000) % 1000000,
        "method": "tools/call",
        "params": {"name": name, "arguments": arguments or {}},
    }
    req = urllib.request.Request(
        MCP_URL,
        data=json.dumps(payload).encode(),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "Authorization": f"Bearer {TOKEN}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode()
    lines = [l[5:].strip() for l in raw.splitlines() if l.startswith("data:")]
    obj = json.loads(lines[-1]) if lines else json.loads(raw)
    if "error" in obj:
        raise RuntimeError(f"MCP error in {name}: {obj['error']}")
    res = obj.get("result", {})
    texts = [c["text"] for c in res.get("content", []) if c.get("type") == "text"]
    images = [c for c in res.get("content", []) if c.get("type") == "image"]
    return {"text": "\n".join(texts), "images": images, "raw": res}


def extract_id(text: str) -> str:
    for pat in [
        r"(?:job_id|job id|Job ID|ui_asset_id|character_id|object_id|tile_id|asset_id)[\s:=`\"*]+([0-9a-f-]{36})",
        r"`([0-9a-f-]{36})`",
        r"\b([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\b",
    ]:
        m = re.search(pat, text, re.I)
        if m:
            return m.group(1)
    raise RuntimeError(f"Could not find UUID in response:\n{text}")


def extract_urls(text: str) -> list[str]:
    return re.findall(r"https://[^\s)\"'`<>]+", text)


def download(url: str, dst: Path) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "party-street/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        dst.write_bytes(resp.read())
    return dst


def wait_until_done(expected_jobs: int = 1, max_wait: int = 420):
    t0 = time.time()
    while time.time() - t0 < max_wait:
        r = call_tool("wait_for_jobs", {"timeout_seconds": 60, "min_finished": expected_jobs}, timeout=90)
        txt = r["text"]
        print(txt.strip())
        if "0 still running" in txt or "No active" in txt or "nothing else is running" in txt:
            return
        lj = call_tool("list_jobs", {"include_recent": False})["text"].lower()
        if ("no active" in lj or lj.strip() == "") and "processing" not in lj and "pending" not in lj and "running" not in lj:
            return
        time.sleep(2)


_UPLOAD_URL = None


def upload_image(path: Path) -> str:
    global _UPLOAD_URL
    if not _UPLOAD_URL:
        r = call_tool("get_upload_url", {})
        urls = extract_urls(r["text"])
        if not urls:
            raise RuntimeError(f"Unexpected get_upload_url response:\n{r['text']}")
        _UPLOAD_URL = urls[0]
    boundary = "----PartyStreetBoundary987654"
    data = path.read_bytes()
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{path.name}"\r\n'
        f"Content-Type: image/png\r\n\r\n"
    ).encode() + data + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        _UPLOAD_URL,
        data=body,
        headers={
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "User-Agent": "party-street/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        res = json.loads(resp.read().decode())
    if "ref" not in res:
        raise RuntimeError(f"Unexpected upload response: {res}")
    return res["ref"]
