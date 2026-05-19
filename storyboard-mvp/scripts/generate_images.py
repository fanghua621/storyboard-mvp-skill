"""Generate storyboard frames per manifest.json via the RunningHub image API.

Usage:
  python generate_images.py path/to/manifest.json [--env path/to/.env]

Reads RUNNINGHUB_API_KEY (and optional RUNNINGHUB_API_BASE) from the --env file,
falling back to real environment variables. Existing frame images are skipped,
so the run is resumable.

Swapping the image backend: reimplement generate_frame() -- it is the only
backend-specific unit. Given a frame's prompt, the spec, and local reference
image paths, it must return a downloadable result image URL. Everything else
(manifest parsing, download, resumability) is backend-agnostic.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import requests

API_BASE_DEFAULT = "https://www.runninghub.cn/openapi/v2"
POLL_INTERVAL = 5
POLL_TIMEOUT = 600
IMAGE_TYPES = ("png", "jpg", "jpeg", "webp")


def parse_env(path: Path) -> dict:
    env: dict[str, str] = {}
    if not path.exists():
        return env
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        env[key.strip()] = value.strip().strip('"').strip("'")
    return env


def api_base(env: dict) -> str:
    return (env.get("RUNNINGHUB_API_BASE")
            or os.environ.get("RUNNINGHUB_API_BASE")
            or API_BASE_DEFAULT)


def endpoints(base: str) -> dict:
    base = base.rstrip("/")
    return {
        "t2i": f"{base}/rhart-image-g-2-official/text-to-image",
        "i2i": f"{base}/rhart-image-g-2-official/image-to-image",
        "upload": f"{base}/media/upload/binary",
        "query": f"{base}/query",
    }


def endpoint_for(image_urls: list, eps: dict) -> str:
    return eps["i2i"] if image_urls else eps["t2i"]


def build_payload(frame: dict, spec: dict, image_urls: list) -> dict:
    payload = {
        "prompt": frame["prompt"],
        "aspectRatio": spec.get("aspectRatio", "9:16"),
        "resolution": spec.get("resolution", "2k"),
        "quality": spec.get("quality", "medium"),
    }
    if image_urls:
        payload["imageUrls"] = image_urls
    return payload


def extract_result_url(query_response: dict):
    if query_response.get("status") != "SUCCESS":
        return None
    results = query_response.get("results") or []
    for item in results:
        if item.get("outputType") in IMAGE_TYPES:
            return item.get("url")
    return results[0].get("url") if results else None


def _headers(api_key: str) -> dict:
    return {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}


def upload_image(api_key: str, eps: dict, path: Path) -> str:
    with path.open("rb") as handle:
        resp = requests.post(
            eps["upload"],
            headers={"Authorization": f"Bearer {api_key}"},
            files={"file": (path.name, handle)},
            timeout=120,
        )
    resp.raise_for_status()
    data = resp.json()
    if data.get("code") != 0:
        raise RuntimeError(f"Upload failed {path}: {data.get('message')}")
    download_url = (data.get("data") or {}).get("download_url")
    if not download_url:
        raise RuntimeError(f"Upload response missing download_url for {path}: {data}")
    return download_url


def submit(api_key: str, endpoint: str, payload: dict) -> str:
    resp = requests.post(endpoint, headers=_headers(api_key), json=payload, timeout=120)
    resp.raise_for_status()
    data = resp.json()
    task_id = data.get("taskId")
    if not task_id:
        raise RuntimeError(f"Submit failed: {data.get('errorMessage') or data}")
    return task_id


def poll(api_key: str, eps: dict, task_id: str) -> str:
    deadline = time.time() + POLL_TIMEOUT
    while time.time() < deadline:
        resp = requests.post(
            eps["query"], headers=_headers(api_key), json={"taskId": task_id}, timeout=120)
        resp.raise_for_status()
        data = resp.json()
        status = data.get("status")
        if status == "SUCCESS":
            url = extract_result_url(data)
            if not url:
                raise RuntimeError(f"Task succeeded but returned no result: {task_id}")
            return url
        if status == "FAILED":
            raise RuntimeError(f"Task failed {task_id}: {data.get('errorMessage')}")
        time.sleep(POLL_INTERVAL)
    raise TimeoutError(f"Task timed out: {task_id}")


def generate_frame(api_key: str, eps: dict, frame: dict, spec: dict,
                   ref_paths: list) -> str:
    """The single backend-specific unit. Returns a result image URL.

    To use a different image API, reimplement this function: take the frame
    prompt, spec, and local reference image paths; return a downloadable URL.
    """
    image_urls = [upload_image(api_key, eps, p) for p in ref_paths]
    payload = build_payload(frame, spec, image_urls)
    task_id = submit(api_key, endpoint_for(image_urls, eps), payload)
    return poll(api_key, eps, task_id)


def download(url: str, dest: Path) -> None:
    resp = requests.get(url, timeout=120)
    resp.raise_for_status()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(resp.content)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate storyboard frames per manifest.json")
    parser.add_argument("manifest", help="path to manifest.json")
    parser.add_argument("--env", default=".env", help=".env file holding RUNNINGHUB_API_KEY")
    args = parser.parse_args()

    manifest_path = Path(args.manifest).resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest_dir = manifest_path.parent
    # manifest lives at <project>/storyboard/<direction>/manifest.json -> root is two up
    project_root = manifest_dir.parent.parent

    env = parse_env(Path(args.env))
    api_key = env.get("RUNNINGHUB_API_KEY") or os.environ.get("RUNNINGHUB_API_KEY")
    if not api_key:
        sys.exit("Missing RUNNINGHUB_API_KEY: fill it into your .env and retry.")
    eps = endpoints(api_base(env))

    spec = manifest.get("spec", {})
    done = 0
    for frame in manifest["frames"]:
        dest = manifest_dir / frame["image"]
        if dest.exists():
            print(f"skip (exists): {frame['code']} -> {dest}")
            continue
        ref_paths = [project_root / r for r in (frame.get("reference_images") or [])]
        mode = "image-to-image" if ref_paths else "text-to-image"
        print(f"submit {frame['code']} ({mode}) ...")
        url = generate_frame(api_key, eps, frame, spec, ref_paths)
        download(url, dest)
        done += 1
        print(f"  downloaded: {dest}")

    print(f"done: {done} new frame(s); output under: {manifest_dir}")


if __name__ == "__main__":
    main()
