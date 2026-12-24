"""The spend gate accepts only a clear yes: an amount and the service, for narration and images (ASK-8031).

Run:  python3 -m pytest skills/brag/tests/test_spend_gate.py -q
"""
import base64
import sys
from pathlib import Path

import pytest

SK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SK / "scripts"))
import gen_image  # noqa: E402
import spend_gate  # noqa: E402
import voice  # noqa: E402


@pytest.mark.parametrize("text", [
    "- Spend approved: not yet, ElevenLabs estimate is $5",
    "- Spend approved: pending for ElevenLabs",
    "- Spend approved: none",
    "- Spend approved: up to $5 for narration",
    "- Spend approved: ElevenLabs narration",
    "- Spend approved: for ElevenLabs narration",
    "- Spend approved: up to $5 for Kling clips",
])
def test_approval_needs_amount_and_service(text):
    assert not spend_gate.approved(text, "ElevenLabs")


def test_approval_form_and_heading():
    assert spend_gate.approved("- Spend approved: up to $5 for ElevenLabs narration", "ElevenLabs")
    assert spend_gate.approved("## Spend approved\n\nup to $3 for ElevenLabs narration\n", "ElevenLabs")
    assert not spend_gate.approved("ElevenLabs is nice", "ElevenLabs")


def test_voice_uses_the_same_gate():
    assert voice.approved("- Spend approved: up to $5 for ElevenLabs narration")
    assert not voice.approved("- Spend approved: not yet, ElevenLabs estimate is $5")
    assert not voice.approved("- Spend approved: $1 ElevenLabs")


def test_gen_image_refuses_without_approval(tmp_path, monkeypatch, capsys):
    (tmp_path / "BRIEF.md").write_text("- Spend approved: not yet, OpenAI estimate is $5\n")
    key = tmp_path / "key"
    key.write_text("sk-image-sentinel\n")
    monkeypatch.setenv("BRAG_OPENAI_KEY_FILE", str(key))
    monkeypatch.setattr(gen_image, "post", lambda *a: pytest.fail("network call"))
    rc = gen_image.main([str(tmp_path / "out.png"), "a sock", "--project", str(tmp_path)])
    assert rc == 2
    assert "REFUSED" in capsys.readouterr().out
    assert not (tmp_path / "out.png").exists()


def test_gen_image_dry_run_needs_no_key_and_no_network(tmp_path, monkeypatch, capsys):
    (tmp_path / "BRIEF.md").write_text("- Spend approved: none\n")
    monkeypatch.setenv("BRAG_OPENAI_KEY_FILE", str(tmp_path / "no-key"))
    monkeypatch.setattr(gen_image, "post", lambda *a: pytest.fail("network call"))
    rc = gen_image.main([str(tmp_path / "out.png"), "a sock", "--project", str(tmp_path), "--dry-run"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "DRY RUN" in out and "NO approved OpenAI line" in out
    assert not (tmp_path / "out.png").exists()


def test_gen_image_live_path_with_fake_post(tmp_path, monkeypatch):
    (tmp_path / "BRIEF.md").write_text("- Spend approved: up to $5 for OpenAI images\n")
    key = tmp_path / "key"
    key.write_text("sk-image-sentinel\n")
    monkeypatch.setenv("BRAG_OPENAI_KEY_FILE", str(key))
    seen = {}

    def fake_post(url, body, key_arg):
        seen["key"] = key_arg
        return {"data": [{"b64_json": base64.b64encode(b"PNG").decode()}], "usage": {"total_tokens": 1}}

    monkeypatch.setattr(gen_image, "post", fake_post)
    rc = gen_image.main([str(tmp_path / "out.png"), "a sock", "--project", str(tmp_path)])
    assert rc == 0
    assert (tmp_path / "out.png").read_bytes() == b"PNG"
    assert seen["key"] == "sk-image-sentinel"