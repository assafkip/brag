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


@pytest.mark.parametrize("text,service", [
    ("- Spend approved: up to $5 for OpenAI images (pending founder approval)", "OpenAI"),
    ("- Spend approved: up to $5 for OpenAI images (awaiting founder approval)", "OpenAI"),
    ("- Spend approved: up to $5 for OpenAI images, not yet approved", "OpenAI"),
    ("- Spend approved: up to $5 for OpenAI images, not ElevenLabs narration", "ElevenLabs"),
    ("- Spend approved: up to $5 for OpenAI images; ElevenLabs denied", "ElevenLabs"),
    ("- Spend approved: up to $5 for OpenAI images, no ElevenLabs narration", "ElevenLabs"),
    ("- Spend approved: up to $5 for OpenAI images, excluding ElevenLabs narration", "ElevenLabs"),
    ("- Spend approved: up to $5 for OpenAI images (ElevenLabs denied)", "ElevenLabs"),
    ("- Spend approved: up to $5 for OpenAI images (denied)", "OpenAI"),
    ("- Spend approved: up to $5 for OpenAI images, denied", "OpenAI"),
    ("- Spend approved: up to $5 for OpenAI images; not approved", "OpenAI"),
    ("- Spend approved: up to $5 for OpenAI images but denied", "OpenAI"),
    ("- Spend approved: up to $5 for ElevenLabs narration, not approved", "ElevenLabs"),
    ("- Spend approved: up to $5 for ElevenLabs narration; denied", "ElevenLabs"),
    ("- Spend approved: up to $5 for ElevenLabs narration but not approved", "ElevenLabs"),
    ("- Spend approved: up to $5 for OpenAI images, explicitly denied", "OpenAI"),
    ("- Spend approved: up to $5 for OpenAI images (explicitly denied)", "OpenAI"),
    ("- Spend approved: up to $5 for OpenAI images, denied by the founder", "OpenAI"),
    ("- Spend approved: up to $5 for ElevenLabs narration, clearly not approved", "ElevenLabs"),
    ("- Spend approved: up to $5 for ElevenLabs narration, not actually approved", "ElevenLabs"),
    ("- Spend approved: up to $5 for ElevenLabs narration, definitely denied", "ElevenLabs"),
])
def test_pending_and_denied_suffixes_are_not_approval(text, service):
    assert not spend_gate.approved(text, service)


def test_denial_of_one_service_leaves_the_other_clear():
    text = "- Spend approved: up to $5 for OpenAI images, not ElevenLabs narration"
    assert spend_gate.approved(text, "OpenAI")
    assert not spend_gate.approved(text, "ElevenLabs")
    assert voice.approved("- Spend approved: up to $5 for ElevenLabs narration, not OpenAI images")
    assert not voice.approved(text)


def test_pending_line_under_heading_blocks_the_whole_approval():
    text = "## Spend approved\n\nup to $5 for OpenAI images\npending founder approval\n"
    assert not spend_gate.approved(text, "OpenAI")


@pytest.mark.parametrize("denial", [
    "denied",
    "explicitly denied",
    "not approved",
    "not actually approved",
    "clearly denied",
])
@pytest.mark.parametrize("service,approved_line", [
    ("OpenAI", "up to $5 for OpenAI images"),
    ("ElevenLabs", "up to $5 for ElevenLabs narration"),
])
def test_denial_line_under_heading_blocks_the_whole_approval(denial, service, approved_line):
    text = f"## Spend approved\n\n{approved_line}\n{denial}\n"
    assert not spend_gate.approved(text, service)


def test_service_denial_line_under_heading_leaves_other_service_clear():
    text = (
        "## Spend approved\n\n"
        "up to $5 for OpenAI images\n"
        "up to $5 for ElevenLabs narration\n"
        "ElevenLabs denied\n"
    )
    assert spend_gate.approved(text, "OpenAI")
    assert not spend_gate.approved(text, "ElevenLabs")


def test_bare_denial_line_under_heading_blocks_every_service():
    text = (
        "## Spend approved\n\n"
        "up to $5 for OpenAI images\n"
        "up to $5 for ElevenLabs narration\n"
        "denied\n"
    )
    assert not spend_gate.approved(text, "OpenAI")
    assert not spend_gate.approved(text, "ElevenLabs")


@pytest.mark.parametrize("brief", [
    "- Spend approved: not yet, OpenAI estimate is $5\n",
    "- Spend approved: up to $5 for OpenAI images (pending founder approval)\n",
    "- Spend approved: up to $5 for Kling clips, not OpenAI narration\n",
    "- Spend approved: up to $5 for OpenAI images, denied\n",
    "- Spend approved: up to $5 for OpenAI images, not approved\n",
])
def test_gen_image_refuses_without_approval(tmp_path, monkeypatch, capsys, brief):
    (tmp_path / "BRIEF.md").write_text(brief)
    key = tmp_path / "key"
    key.write_text("sk-image-sentinel\n")
    monkeypatch.setenv("BRAG_OPENAI_KEY_FILE", str(key))
    monkeypatch.setattr(gen_image, "post", lambda *a: pytest.fail("network call"))
    rc = gen_image.main([str(tmp_path / "out.png"), "a sock", "--project", str(tmp_path)])
    assert rc == 2
    assert "REFUSED" in capsys.readouterr().out
    assert not (tmp_path / "out.png").exists()


@pytest.mark.parametrize("brief", [
    "- Spend approved: up to $5 for OpenAI images (pending founder approval)\n",
    "- Spend approved: up to $5 for OpenAI images, not ElevenLabs narration\n",
])
def test_voice_refuses_pending_and_denied(tmp_path, monkeypatch, capsys, brief):
    (tmp_path / "narration.txt").write_text("Hello there\n")
    (tmp_path / "BRIEF.md").write_text(brief)
    monkeypatch.setenv("ELEVENLABS_API_KEY", "sk-voice-sentinel")
    monkeypatch.setattr(voice, "post", lambda *a: pytest.fail("network call"))
    rc = voice.main(["--voice-id", "v1", "--project", str(tmp_path)])
    assert rc == 2
    assert "REFUSED" in capsys.readouterr().out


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