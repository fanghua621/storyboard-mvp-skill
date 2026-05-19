import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_report


def make_manifest(tmp_path, lang="zh", aspect="9:16"):
    frames_dir = tmp_path / "frames"
    frames_dir.mkdir(exist_ok=True)
    Image.new("RGB", (90, 160), (200, 100, 50)).save(frames_dir / "A01.png")
    manifest = {
        "project": "测试项目",
        "subtitle": "副标题",
        "lang": lang,
        "direction": {"key": "A", "name": "方向甲", "short": "短",
                       "strategy": "策略说明", "vibe": "调性"},
        "spec": {"aspectRatio": aspect, "resolution": "2k", "quality": "medium"},
        "frames": [{
            "code": "A01", "title": "首帧", "visual": "画面描述", "line": "台词",
            "prompt": "秘密提示词", "reference_images": ["inputs/x.png"],
            "image": "frames/A01.png",
        }],
    }
    return manifest


def test_build_html_embeds_image_and_leaks_no_path(tmp_path):
    manifest = make_manifest(tmp_path)
    out = build_report.build_html(manifest, tmp_path, demo=False)
    assert "data:image/webp;base64," in out
    assert "frames/A01.png" not in out
    assert "测试项目" in out


def test_self_version_includes_prompt(tmp_path):
    manifest = make_manifest(tmp_path)
    out = build_report.build_html(manifest, tmp_path, demo=False)
    assert "秘密提示词" in out


def test_demo_version_strips_internal_keeps_visible(tmp_path):
    manifest = make_manifest(tmp_path)
    out = build_report.build_html(manifest, tmp_path, demo=True)
    assert "秘密提示词" not in out
    assert "画面描述" in out
    assert "台词" in out


def test_aspect_ratio_derived_from_spec(tmp_path):
    manifest = make_manifest(tmp_path, aspect="16:9")
    out = build_report.build_html(manifest, tmp_path, demo=False)
    assert "aspect-ratio:16 / 9" in out


def test_english_lang_uses_english_labels(tmp_path):
    manifest = make_manifest(tmp_path, lang="en")
    out = build_report.build_html(manifest, tmp_path, demo=False)
    assert "Visual" in out
    assert "画面脚本" not in out


def test_css_aspect_falls_back_on_bad_input():
    assert build_report.css_aspect("not-a-ratio") == "9 / 16"
    assert build_report.css_aspect("16:9") == "16 / 9"


def test_labels_for_falls_back_to_zh_for_unknown_lang():
    assert build_report.labels_for("fr") == build_report.LABELS["zh"]
    assert build_report.labels_for("en") == build_report.LABELS["en"]
