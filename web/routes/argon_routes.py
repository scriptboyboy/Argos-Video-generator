"""Argon local open-weight video generation routes."""
from __future__ import annotations

import asyncio
from typing import Any

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from core.api.argon_local import ArgonLocalError, job, output_response, status, submit

router = APIRouter(tags=["argon"])


class ArgonGenerateRequest(BaseModel):
    workflow: dict[str, Any]
    prompt: str = Field(min_length=1, max_length=6000)
    negative_prompt: str = Field(default="", max_length=2000)
    width: int = Field(default=1280, ge=256, le=2048)
    height: int = Field(default=720, ge=256, le=2048)
    duration: int = Field(default=5, ge=1, le=30)
    fps: int = Field(default=24, ge=8, le=60)
    seed: int = Field(default=-1, ge=-1, le=2**53 - 1)


@router.get("/api/argon/status")
async def argon_status():
    try:
        return await asyncio.to_thread(status)
    except ArgonLocalError as exc:
        return {"connected": False, "backend": "ComfyUI", "error": str(exc)}


@router.post("/api/argon/jobs")
async def create_argon_job(payload: ArgonGenerateRequest):
    prompt = payload.prompt.strip()
    if not prompt:
        raise HTTPException(status_code=422, detail="Prompt cannot be empty")
    try:
        return await asyncio.to_thread(
            submit, payload.workflow, prompt=prompt,
            negative_prompt=payload.negative_prompt.strip(),
            width=payload.width, height=payload.height,
            duration=payload.duration, fps=payload.fps, seed=payload.seed,
        )
    except ArgonLocalError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.get("/api/argon/jobs/{prompt_id}")
async def get_argon_job(prompt_id: str):
    try:
        return await asyncio.to_thread(job, prompt_id)
    except ArgonLocalError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.get("/api/argon/jobs/{prompt_id}/output/{index}")
async def get_argon_output(prompt_id: str, index: int):
    try:
        response = await asyncio.to_thread(output_response, prompt_id, index)
    except ArgonLocalError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    media_type = response.headers.get("content-type", "application/octet-stream")

    def stream():
        try:
            for chunk in response.iter_content(chunk_size=1024 * 256):
                if chunk:
                    yield chunk
        finally:
            response.close()

    return StreamingResponse(stream(), media_type=media_type)
