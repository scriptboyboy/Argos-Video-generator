# Argon Local Engine — Incremental System Design

## Architecture

`ArgonStudio.vue` → `/api/argon/*` → `core/api/argon_local.py` → ComfyUI HTTP API.

The local lane is intentionally isolated from `AgnesVideoAPI` and the existing task pipeline. It uses ComfyUI's documented `/system_stats`, `/prompt`, `/history/{prompt_id}` and `/view` endpoints. A user exports an API-format workflow from ComfyUI and uploads it to Argon for each session.

## Workflow substitution

The backend recursively traverses JSON objects and arrays. String values exactly equal to a placeholder are replaced with the corresponding typed Python value; placeholders embedded in longer strings are replaced textually. The workflow must contain `{{PROMPT}}` so the prompt cannot silently be ignored.

`{{FRAMES}}` is `duration × fps`. This is a requested frame count, not a promise that every model workflow supports the requested length. Workflow node constraints remain authoritative.

## Job lifecycle

1. Validate request and serialized workflow size (2 MB maximum).
2. Replace placeholders and submit `{"prompt": workflow, "client_id": "argon-video-generator"}` to ComfyUI `/prompt`.
3. Poll `/history/{prompt_id}` from the frontend at a bounded interval.
4. Extract only `videos`, `gifs` and `images` metadata from the matching history record.
5. Proxy an output by index only after re-reading that job's history and confirming the selected output exists.

## Configuration

`ARGON_COMFYUI_URL` selects the ComfyUI base URL; default `http://127.0.0.1:8188`. The app does not download or install weights. Wan 2.2 TI2V-5B is a suitable Apache-2.0 starting model; its official repository documents 720p text/image-to-video at 24 fps and ComfyUI integration; other ComfyUI-supported models can be used by uploading their own API workflow. Model licence and hardware constraints remain those of the selected model.

## Compatibility

Product-facing name is Argon. Existing Agnes provider identifiers, `AGNES_*` environment variables, task JSON, API routes and deployment paths remain unchanged so current configurations and old tasks continue to work.
