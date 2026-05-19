import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def test_build_report_cli_produces_both_variants(tmp_path):
    direction_dir = tmp_path / "storyboard" / "方向甲"
    frames_dir = direction_dir / "frames"
    frames_dir.mkdir(parents=True)
    Image.new("RGB", (90, 160), (10, 120, 200)).save(frames_dir / "A01.png")
    manifest = {
        "project": "冒烟测试", "subtitle": "副标题", "lang": "zh",
        "direction": {"key": "A", "name": "方向甲", "short": "短",
                       "strategy": "策略", "vibe": "调性"},
        "spec": {"aspectRatio": "9:16", "resolution": "2k", "quality": "medium"},
        "frames": [{"code": "A01", "title": "首帧", "visual": "画面", "line": "台词",
                    "prompt": "对内提示词", "reference_images": [], "image": "frames/A01.png"}],
    }
    manifest_path = direction_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")

    subprocess.run([sys.executable, str(SCRIPTS / "build_report.py"), str(manifest_path)],
                   check=True)
    subprocess.run([sys.executable, str(SCRIPTS / "build_report.py"), str(manifest_path),
                    "--demo"], check=True)

    self_html = (direction_dir / "report.html").read_text(encoding="utf-8")
    demo_html = (direction_dir / "report-demo.html").read_text(encoding="utf-8")
    assert "对内提示词" in self_html
    assert "对内提示词" not in demo_html
    assert "data:image/webp;base64," in demo_html
