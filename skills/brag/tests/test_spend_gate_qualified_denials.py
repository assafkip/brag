"""Live-path refusal for qualified and headed denials (ASK-8031 rework).

Run:  python3 -m pytest skills/brag/tests/test_spend_gate_qualified_denials.py -q
"""
import sys
from pathlib import Path

import pytest

SK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SK / "scripts"))
import gen_image  # noqa: E402
import voice  # noqa: E402


@pytest.mark.parametrize("brief", [
    "- Spend approved: up to $5 for OpenAI images, explicitly denied\n",
    "- Spend approved: up to $5 for OpenAI images, denied by the founder\n",
    "## Spend approved\n\nup to $5 for OpenAI images\ndenied\n",
    "## Spend approved\n\nup to $5 for OpenAI images\nexplicitly denied\n",
])
def test_gen_image_refuses_qualified_and_headed_denials(tmp_path, monkeypatch, capsys, brief):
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
    "- Spend approved: up to $5 for ElevenLabs narration, explicitly denied\n",
    "- Spend approved: up to $5 for ElevenLabs narration, clearly not approved\n",
    "## Spend approved\n\nup to $5 for ElevenLabs narration\ndenied\n",
    "## Spend approved\n\nup to $5 for ElevenLabs narration\nnot approved\n",
])
def test_voice_refuses_qualified_and_headed_denials(tmp_path, monkeypatch, capsys, brief):
    (tmp_path / "narration.txt").write_text("Hello there\n")
    (tmp_path / "BRIEF.md").write_text(brief)
    monkeypatch.setenv("ELEVENLABS_API_KEY", "sk-voice-sentinel")
    monkeypatch.setattr(voice, "post", lambda *a: pytest.fail("network call"))
    rc = voice.main(["--voice-id", "v1", "--project", str(tmp_path)])
    assert rc == 2
    assert "REFUSED" in capsys.readouterr().out