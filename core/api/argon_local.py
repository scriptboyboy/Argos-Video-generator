"""Local open-weight video generation through a ComfyUI-compatible server.

Argon deliberately accepts exported API workflows instead of baking node IDs
for one ComfyUI release into the application. Workflow values can contain
Argon placeholders such as ``{{PROMPT}}`` and ``{{FRAMES}}``.
"""
from __future__ import annotations

import json
import os
import secrets
from pathlib import PurePosixPath, PureWindowsPath
from typing import Any
from urllib.parse import urlparse

import requests


class ArgonLocalError(RuntimeError):
    """A local video backend request failed with a user-actionable message."""


def _base_url() -> str:
    raw = os.environ.get("ARGON_COMFYUI_URL", "http://127.0.0.1:8188").strip()
    parsed = urlparse(raw)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ArgonLocalError("ARGON_COMFYUI_URL must be an http(s) URL")
    return raw.rstrip("/")


def _request(method: str, path: str, *, timeout: float = 20, **kwargs):
    try:
        response = requests.request(method, f"{_base_url()}{path}", timeout=timeout, **kwargs)
        response.raise_for_status()
        return response
    except requests.Timeout as exc:
        raise ArgonLocalError("Local video backend timed out") from exc
    except requests.ConnectionError as exc:
        raise ArgonLocalError("Cannot reach ComfyUI. Start it and check ARGON_COMFYUI_URL.") from exc
    except requests.HTTPError as exc:
        detail = (exc.response.text or "").strip()[:500]
        raise ArgonLocalError(f"ComfyUI returned HTTP {exc.response.status_code}: {detail}") from exc
    except requests.RequestException as exc:
        raise ArgonLocalError(f"ComfyUI request failed: {exc}") from exc


def _json(response: requests.Response) -> dict[str, Any]:
    try:
        data = response.json()
    except ValueError as exc:
        raise ArgonLocalError("ComfyUI returned invalid JSON") from exc
    if not isinstance(data, dict):
        raise ArgonLocalError("ComfyUI returned an unexpected response shape")
    return data


def status() -> dict[str, Any]:
    data = _json(_request("GET", "/system_stats", timeout=4))
    devices = data.get("devices") or []
    if not isinstance(devices, list):
        devices = []
    return {
        "connected": True,
        "backend": "ComfyUI",
        "url": _base_url(),
        "device_count": len(devices),
        "devices": [
            {
                "name": str(item.get("name") or item.get("type") or "GPU"),
                "vram_total": int(item.get("vram_total") or 0),
                "vram_free": int(item.get("vram_free") or 0),
            }
            for item in devices[:8]
            if isinstance(item, dict)
        ],
    }


def _replace_placeholders(value: Any, values: dict[str, Any]) -> Any:
    if isinstance(value, dict):
        return {str(k): _replace_placeholders(v, values) for k, v in value.items()}
    if isinstance(value, list):
        return [_replace_placeholders(item, values) for item in value]
    if isinstance(value, str):
        if value in values:
            return values[value]
        result = value
        for key, replacement in values.items():
            result = result.replace(key, str(replacement))
        return result
    return value


def submit(workflow: dict[str, Any], *, prompt: str, negative_prompt: str,
           width: int, height: int, duration: int, fps: int, seed: int) -> dict[str, str]:
    if not isinstance(workflow, dict) or not workflow:
        raise ArgonLocalError("Upload a non-empty ComfyUI API workflow JSON file")
    if len(json.dumps(workflow, ensure_ascii=False).encode("utf-8")) > 2_000_000:
        raise ArgonLocalError("Workflow JSON exceeds the 2 MB limit")
    actual_seed = secrets.randbelow(2**32) if seed == -1 else seed
    values = {
        "{{PROMPT}}": prompt,
        "{{NEGATIVE_PROMPT}}": negative_prompt,
        "{{WIDTH}}": width,
        "{{HEIGHT}}": height,
        "{{FRAMES}}": duration * fps,
        "{{FPS}}": fps,
        "{{DURATION}}": duration,
        "{{SEED}}": actual_seed,
    }
    encoded_workflow = json.dumps(workflow, ensure_ascii=False)
    if "{{PROMPT}}" not in encoded_workflow:
        raise ArgonLocalError("Workflow must contain the {{PROMPT}} placeholder in a text-encoder input")
    resolved = _replace_placeholders(workflow, values)
    response = _request("POST", "/prompt", json={"prompt": resolved, "client_id": "argon-video-generator"}, timeout=30)
    data = _json(response)
    prompt_id = str(data.get("prompt_id") or "")
    if not prompt_id:
        errors = data.get("node_errors") or data.get("error") or data
        raise ArgonLocalError(f"ComfyUI rejected the workflow: {str(errors)[:800]}")
    return {"prompt_id": prompt_id, "queue_number": str(data.get("number", "")), "seed": str(actual_seed)}


def _history(prompt_id: str) -> dict[str, Any]:
    if not prompt_id or len(prompt_id) > 128 or any(ch not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for ch in prompt_id):
        raise ArgonLocalError("Invalid ComfyUI job identifier")
    response = _request("GET", f"/history/{prompt_id}", timeout=10)
    data = _json(response)
    item = data.get(prompt_id)
    if not isinstance(item, dict):
        return {"state": "queued", "outputs": []}
    status_data = item.get("status") or {}
    if not isinstance(status_data, dict):
        status_data = {}
    status_str = str(status_data.get("status_str") or "")
    if status_str in {"error", "failed"}:
        messages = status_data.get("messages") or []
        return {"state": "failed", "error": str(messages)[:1200], "outputs": []}
    outputs = []
    node_outputs = item.get("outputs") or {}
    if not isinstance(node_outputs, dict):
        node_outputs = {}
    for node_output in node_outputs.values():
        if not isinstance(node_output, dict):
            continue
        for kind in ("videos", "gifs", "images"):
            entries = node_output.get(kind) or []
            for entry in entries:
                if not isinstance(entry, dict) or not entry.get("filename"):
                    continue
                filename = str(entry["filename"])
                subfolder = str(entry.get("subfolder") or "")
                folder_path = PurePosixPath(subfolder)
                output_type = str(entry.get("type") or "output")
                if (filename in {".", ".."} or "/" in filename or "\\" in filename
                        or folder_path.is_absolute() or PureWindowsPath(subfolder).is_absolute()
                        or ".." in folder_path.parts or "\\" in subfolder
                        or output_type not in {"output", "temp"}):
                    continue
                outputs.append({
                    "filename": filename,
                    "subfolder": subfolder,
                    "type": output_type,
                    "media_type": "video" if kind in {"videos", "gifs"} else "image",
                })
    complete = bool(status_data.get("completed")) or status_str == "success"
    return {"state": "completed" if complete and outputs else "running" if not complete else "completed", "outputs": outputs}


def job(prompt_id: str) -> dict[str, Any]:
    return _history(prompt_id)


def output_response(prompt_id: str, index: int) -> requests.Response:
    data = _history(prompt_id)
    outputs = data.get("outputs") or []
    if index < 0 or index >= len(outputs):
        raise ArgonLocalError("Output does not exist for this job")
    item = outputs[index]
    return _request(
        "GET", "/view", timeout=60,
        params={"filename": item["filename"], "subfolder": item["subfolder"], "type": item["type"]},
        stream=True,
    )
