"""Focused contracts for Argon's ComfyUI workflow adapter."""
from __future__ import annotations

from unittest.mock import Mock

import pytest

from core.api import argon_local
from core.api.argon_local import ArgonLocalError


def test_replace_placeholders_preserves_typed_values():
    workflow = {
        "1": {"inputs": {"text": "{{PROMPT}}", "width": "{{WIDTH}}", "frames": "frames={{FRAMES}}"}},
        "2": ["{{SEED}}", "negative={{NEGATIVE_PROMPT}}"],
    }
    result = argon_local._replace_placeholders(workflow, {
        "{{PROMPT}}": "A lighthouse at dusk",
        "{{WIDTH}}": 1280,
        "{{FRAMES}}": 120,
        "{{SEED}}": 42,
        "{{NEGATIVE_PROMPT}}": "blur",
    })
    assert result["1"]["inputs"] == {"text": "A lighthouse at dusk", "width": 1280, "frames": "frames=120"}
    assert result["2"] == [42, "negative=blur"]


def test_submit_requires_prompt_placeholder(monkeypatch):
    monkeypatch.setattr(argon_local, "_request", Mock())
    with pytest.raises(ArgonLocalError, match="must contain the.*PROMPT"):
        argon_local.submit({"1": {"inputs": {"text": "static"}}}, prompt="x", negative_prompt="", width=1280, height=720, duration=5, fps=24, seed=-1)


def test_submit_sends_resolved_workflow(monkeypatch):
    response = Mock()
    response.json.return_value = {"prompt_id": "job_123", "number": 4}
    request = Mock(return_value=response)
    monkeypatch.setattr(argon_local, "_request", request)
    result = argon_local.submit(
        {"1": {"inputs": {"text": "{{PROMPT}}", "width": "{{WIDTH}}", "frames": "{{FRAMES}}"}}},
        prompt="Ocean at night", negative_prompt="noise", width=1280, height=720,
        duration=5, fps=24, seed=7,
    )
    assert result == {"prompt_id": "job_123", "queue_number": "4", "seed": "7"}
    payload = request.call_args.kwargs["json"]["prompt"]
    assert payload["1"]["inputs"] == {"text": "Ocean at night", "width": 1280, "frames": 120}


def test_submit_rejects_oversized_workflow():
    workflow = {"1": {"inputs": {"text": "{{PROMPT}}", "padding": "x" * 2_000_001}}}
    with pytest.raises(ArgonLocalError, match="2 MB"):
        argon_local.submit(workflow, prompt="x", negative_prompt="", width=1280, height=720, duration=5, fps=24, seed=-1)


def test_job_extracts_video_and_image_outputs(monkeypatch):
    response = Mock()
    response.json.return_value = {
        "job_123": {
            "status": {"status_str": "success", "completed": True},
            "outputs": {
                "8": {"videos": [{"filename": "clip.mp4", "subfolder": "", "type": "output"}]},
                "9": {"images": [{"filename": "frame.png", "subfolder": "previews", "type": "output"}]},
            },
        }
    }
    monkeypatch.setattr(argon_local, "_request", Mock(return_value=response))
    result = argon_local.job("job_123")
    assert result["state"] == "completed"
    assert [item["media_type"] for item in result["outputs"]] == ["video", "image"]


def test_history_rejects_invalid_job_id():
    with pytest.raises(ArgonLocalError, match="Invalid ComfyUI job identifier"):
        argon_local.job("../secrets")


def test_job_discards_unsafe_output_paths(monkeypatch):
    response = Mock()
    response.json.return_value = {
        "job_123": {
            "status": {"status_str": "success", "completed": True},
            "outputs": {"8": {"videos": [
                {"filename": "../outside.mp4", "subfolder": "", "type": "output"},
                {"filename": "clip.mp4", "subfolder": "../outside", "type": "output"},
                {"filename": "clip.mp4", "subfolder": "", "type": "output"},
            ]}},
        }
    }
    monkeypatch.setattr(argon_local, "_request", Mock(return_value=response))
    result = argon_local.job("job_123")
    assert [item["filename"] for item in result["outputs"]] == ["clip.mp4"]
