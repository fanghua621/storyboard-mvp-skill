"""Assemble manifest.json + storyboard frames into a self-contained HTML report.

Usage:
  python build_report.py path/to/manifest.json            # self-use report.html
  python build_report.py path/to/manifest.json --demo     # external report-demo.html
"""
from __future__ import annotations

import argparse
import base64
import html
import json
from io import BytesIO
from pathlib import Path

from PIL import Image

MAX_WIDTH = 820
WEBP_QUALITY = 78
WEBP_METHOD = 6  # libwebp encode effort 0-6; 6 = slowest, best compression

LABELS = {
    "zh": {
        "visual": "画面脚本",
        "line": "字幕/口播",
        "prompt": "生图提示词",
        "direction": "方向",
        "internal_note": "本版含对内字段（生图提示词等），仅供自用，请勿直接外发。",
    },
    "en": {
        "visual": "Visual",
        "line": "Caption / VO",
        "prompt": "Image prompt",
        "direction": "Direction",
        "internal_note": "This version includes internal fields (image prompts). For your own use only.",
    },
}


def labels_for(lang: str) -> dict:
    return LABELS.get(lang, LABELS["zh"])


def css_aspect(aspect_ratio: str) -> str:
    parts = aspect_ratio.split(":")
    if len(parts) == 2 and all(p.strip().isdigit() for p in parts):
        return f"{parts[0].strip()} / {parts[1].strip()}"
    return "9 / 16"


def image_data_uri(path: Path, max_width: int = MAX_WIDTH) -> str:
    img = Image.open(path).convert("RGB")
    if img.width > max_width:
        ratio = max_width / img.width
        img = img.resize((max_width, round(img.height * ratio)), Image.Resampling.LANCZOS)
    buffer = BytesIO()
    img.save(buffer, "WEBP", quality=WEBP_QUALITY, method=WEBP_METHOD)
    return "data:image/webp;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def render_frame(frame: dict, base: Path, demo: bool, lab: dict) -> str:
    uri = image_data_uri(base / frame["image"])
    rows = [
        f'<p><strong>{esc(lab["visual"])}</strong>{esc(frame["visual"])}</p>',
        f'<p><strong>{esc(lab["line"])}</strong>{esc(frame["line"])}</p>',
    ]
    if not demo and frame.get("prompt"):
        rows.append(
            f'<p class="internal"><strong>{esc(lab["prompt"])}</strong>{esc(frame["prompt"])}</p>')
    body = "\n    ".join(rows)
    return (
        '<article class="frame-card">\n'
        f'  <img src="{uri}" alt="{esc(frame["code"])} {esc(frame["title"])}" loading="lazy">\n'
        '  <div class="frame-body">\n'
        f'    <div class="frame-topline"><span>{esc(frame["code"])}</span>'
        f'<b>{esc(frame["title"])}</b></div>\n'
        f'    {body}\n'
        '  </div>\n'
        '</article>'
    )


def build_html(manifest: dict, base: Path, demo: bool) -> str:
    lab = labels_for(manifest.get("lang", "zh"))
    d = manifest["direction"]
    aspect = css_aspect(manifest.get("spec", {}).get("aspectRatio", "9:16"))
    frames = "\n".join(render_frame(f, base, demo, lab) for f in manifest["frames"])
    note = "" if demo else f'<p class="internal-note">{esc(lab["internal_note"])}</p>'
    return f"""<!doctype html>
<html lang="{esc(manifest.get('lang', 'zh'))}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(manifest["project"])}</title>
<style>
 :root{{--ink:#1c1c22;--muted:#6b6b76;--line:#e4e4e9;--paper:#fff;--soft:#f4f4f6;--accent:#3a3a44}}
 *{{box-sizing:border-box}}
 body{{font-family:"Microsoft YaHei UI","PingFang SC","Segoe UI",sans-serif;margin:0;background:var(--paper);color:var(--ink);line-height:1.6}}
 header{{padding:36px 5vw;background:linear-gradient(135deg,#26262e,#14141a);color:#fff}}
 header h1{{margin:0;font-size:clamp(28px,5vw,52px)}}
 header p{{margin:10px 0 0;font-weight:600;opacity:.85}}
 main{{max-width:1280px;margin:0 auto;padding:28px 5vw 64px}}
 .panel-head h2{{font-size:clamp(24px,4vw,40px);margin:0}}
 .panel-head p{{color:var(--muted);font-weight:600}}
 .internal-note{{color:var(--accent);font-weight:700;background:var(--soft);padding:8px 12px;border-radius:6px;display:inline-block}}
 .frame-grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:18px}}
 .frame-card{{background:var(--paper);border:1px solid var(--line);border-radius:8px;overflow:hidden}}
 .frame-card img{{width:100%;aspect-ratio:{aspect};object-fit:cover;display:block;background:var(--soft)}}
 .frame-body{{padding:12px 14px;border-top:4px solid var(--accent)}}
 .frame-topline{{display:flex;gap:10px;align-items:center;margin-bottom:8px}}
 .frame-topline span{{background:var(--accent);color:#fff;border-radius:999px;padding:3px 9px;font-size:12px;font-weight:800}}
 .frame-topline b{{font-size:16px}}
 .frame-body p{{margin:6px 0 0;font-size:14px;color:var(--muted)}}
 .frame-body strong{{color:var(--ink);margin-right:6px;font-weight:800}}
 .internal{{background:var(--soft);padding:6px 8px;border-radius:6px}}
 @media(max-width:980px){{.frame-grid{{grid-template-columns:repeat(2,1fr)}}}}
 @media(max-width:640px){{.frame-grid{{grid-template-columns:1fr}}}}
</style>
</head>
<body>
<header><h1>{esc(manifest["project"])}</h1><p>{esc(manifest.get("subtitle", ""))}</p></header>
<main>
 <div class="panel-head">
  <h2>{esc(lab["direction"])} {esc(d["key"])} · {esc(d["name"])}</h2>
  <p>{esc(d["strategy"])}</p>
 </div>
 {note}
 <div class="frame-grid">
{frames}
 </div>
</main>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Assemble storyboard frames into an HTML report")
    parser.add_argument("manifest", help="path to manifest.json")
    parser.add_argument("--demo", action="store_true",
                        help="external demo version (strips internal fields)")
    parser.add_argument("-o", "--output", help="output html path (default: next to manifest)")
    args = parser.parse_args()

    manifest_path = Path(args.manifest).resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    base = manifest_path.parent

    for frame in manifest["frames"]:
        img = base / frame["image"]
        if not img.exists():
            raise FileNotFoundError(f"Missing frame image: {img}")

    html_text = build_html(manifest, base, args.demo)
    if args.output:
        out = Path(args.output)
    else:
        out = base / ("report-demo.html" if args.demo else "report.html")
    out.write_text(html_text, encoding="utf-8")
    print(f"Report written: {out.resolve()}")


if __name__ == "__main__":
    main()
