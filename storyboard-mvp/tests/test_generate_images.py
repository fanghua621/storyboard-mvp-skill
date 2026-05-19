import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import generate_images as gi


def test_parse_env_reads_key_ignoring_comments(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text('# comment\nRUNNINGHUB_API_KEY="abc123"\nOTHER=ignored\n', encoding="utf-8")
    env = gi.parse_env(env_file)
    assert env["RUNNINGHUB_API_KEY"] == "abc123"
    assert env["OTHER"] == "ignored"


def test_parse_env_missing_file_returns_empty(tmp_path):
    assert gi.parse_env(tmp_path / "nope.env") == {}


def test_api_base_default_when_unset(monkeypatch):
    monkeypatch.delenv("RUNNINGHUB_API_BASE", raising=False)
    assert gi.api_base({}) == gi.API_BASE_DEFAULT


def test_api_base_override_from_env():
    assert gi.api_base({"RUNNINGHUB_API_BASE": "https://x/v2"}) == "https://x/v2"


def test_endpoints_derived_from_base():
    eps = gi.endpoints("https://example.com/v2/")
    assert eps["query"] == "https://example.com/v2/query"
    assert eps["t2i"].endswith("/text-to-image")
    assert eps["i2i"].endswith("/image-to-image")
    assert eps["upload"].endswith("/media/upload/binary")


def test_endpoint_for_selects_by_refs():
    eps = gi.endpoints("https://x/v2")
    assert gi.endpoint_for([], eps) == eps["t2i"]
    assert gi.endpoint_for(["https://x/a.png"], eps) == eps["i2i"]


def test_build_payload_text_to_image_when_no_refs():
    payload = gi.build_payload(
        {"prompt": "一只鸭子"},
        {"aspectRatio": "9:16", "resolution": "2k", "quality": "medium"}, [])
    assert payload["prompt"] == "一只鸭子"
    assert payload["aspectRatio"] == "9:16"
    assert "imageUrls" not in payload


def test_build_payload_image_to_image_when_refs_present():
    payload = gi.build_payload(
        {"prompt": "一只鸭子"},
        {"aspectRatio": "9:16", "resolution": "2k", "quality": "medium"},
        ["https://x/a.png"])
    assert payload["imageUrls"] == ["https://x/a.png"]


def test_extract_result_url_success_picks_image():
    resp = {"status": "SUCCESS", "results": [{"url": "https://x/out.png", "outputType": "png"}]}
    assert gi.extract_result_url(resp) == "https://x/out.png"


def test_extract_result_url_not_success_returns_none():
    assert gi.extract_result_url({"status": "RUNNING", "results": None}) is None
